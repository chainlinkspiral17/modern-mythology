# _props/deep_gallatin.py
# ════════════════════════════════════════════════════════════════
# GALLATIN AVENUE (draft 1, 2026-12-25): what only the south end of the
# avenue has. The water tower, the small old houses, the avenue itself
# with its kerbs and slabs, the poles and their wires, the raw ground of
# the NexCorp lot. Machines, van and fences come from deep_works.py,
# trees, windows, walls and roofs from deep_out.py.
# ════════════════════════════════════════════════════════════════
import math
import random
from . import deep_out as O
from .deep_works import (Shape, shade, lerp, fillet, dense, _run, mesh_wires, STEEL, GREY, DARK, BLACK, WHITE, CREAM, WOOD, RUST, CHROME,
                         YELLOW, RED, BLUE, AMBER, ORANGE, LENS, PLY, EARTH, RUBBER)

CONCRETE = (0.66, 0.65, 0.62, 1.0)
ASPHALT = (0.33, 0.33, 0.34, 1.0)
TAR = (0.17, 0.17, 0.18, 1.0)
GRASS = (0.36, 0.45, 0.26, 1.0)
TANK = (0.88, 0.89, 0.88, 1.0)
PAINT_BLUE = (0.10, 0.24, 0.62, 1.0)
CREEK = (0.30, 0.56, 0.84, 1.0)
HILLS = (0.20, 0.42, 0.32, 1.0)
POLE = (0.40, 0.31, 0.23, 1.0)
CLAY = (0.56, 0.37, 0.25, 1.0)

# ════════════════════════════════════════════════════════════════
# THE WATER TOWER
# ════════════════════════════════════════════════════════════════
def _letter(ch, w=.70, s=.20):
    """a block letter one unit high: (outline, holes)"""
    q = .14                                                           # the cut corners of the round ones
    R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    if ch == 'H': return [(0, 0), (s, 0), (s, .40), (w - s, .40), (w - s, 0), (w, 0), (w, 1), (w - s, 1), (w - s, .60), (s, .60), (s, 1), (0, 1)], []
    if ch == 'E': return [(0, 0), (w, 0), (w, s * .95), (s, s * .95), (s, .41), (w * .86, .41), (w * .86, .59), (s, .59), (s, 1 - s * .95), (w, 1 - s * .95), (w, 1), (0, 1)], []
    if ch == 'A': return [(0, 0), (s, 0), (s, .26), (w - s, .26), (w - s, 0), (w, 0), (w, 1 - q * 1.6), (w - q, 1), (q, 1), (0, 1 - q * 1.6)], [R(s, .44, w - s, 1 - s * .95)]
    if ch == 'O': return [(q, 0), (w - q, 0), (w, q), (w, 1 - q), (w - q, 1), (q, 1), (0, 1 - q), (0, q)], [R(s, s * .95, w - s, 1 - s * .95)]
    if ch == 'C': return [(q, 0), (w - q, 0), (w, q), (w, .34), (w - s, .34), (w - s, s * .95), (s, s * .95), (s, 1 - s * .95), (w - s, 1 - s * .95), (w - s, .66), (w, .66), (w, 1 - q), (w - q, 1), (q, 1), (0, 1 - q), (0, q)], []
    if ch == 'R': return [(0, 0), (s, 0), (s, .38), (w * .44, .38), (w - s * 1.1, 0), (w + .02, 0), (w * .70, .41), (w, .53), (w, 1 - q), (w - q, 1), (0, 1)], [R(s, .56, w - s, 1 - s * .95)]
    if ch == 'N': return [(0, 0), (s, 0), (s, .62), (w - s, 0), (w, 0), (w, 1), (w - s, 1), (w - s, .38), (s, 1), (0, 1)], []
    if ch == 'Y': return [((w - s) / 2, 0), ((w + s) / 2, 0), ((w + s) / 2, .42), (w, 1), (w - s * 1.08, 1), (w / 2, .60), (s * 1.08, 1), (0, 1), ((w - s) / 2, .42)], []
    if ch == 'K': return [(0, 0), (s, 0), (s, .34), (s * 1.45, .44), (w - s * 1.12, 0), (w + .02, 0), (w * .56, .59), (w, 1), (w - s * 1.15, 1), (s, .60), (s, 1), (0, 1)], []
    if ch == 'M': w = .88; return [(0, 0), (s, 0), (s, .58), (w / 2, .22), (w - s, .58), (w - s, 0), (w, 0), (w, 1), (w - s, 1), (w / 2, .52), (s, 1), (0, 1)], []
    return None


def words(s, text, F, u, v, h, gap=.18, col=PAINT_BLUE, t=.05, lift=.035, out=None):
    """block letters on a bent surface F(u, v), centred on u, their feet at v"""
    W = [(.88 if c == 'M' else .70 if c != ' ' else .34) for c in text]; x = u - h * (sum(W) + gap * (len(text) - 1)) / 2
    for c, w in zip(text, W):
        q = _letter(c)
        if q: s.panel([(x + a * h, v + b * h) for a, b in q[0]], F, t, col, holes=[[(x + a * h, v + b * h) for a, b in r] for r in q[1]], lift=lift, out=out, step=.30)
        x += h * (w + gap)


def water_tower(name, x, y, z0=0., R=4.2, legs=6):
    """sixty-two feet (18.9 m) of municipal steel: a welded tank with domed top and bowl on battered tube legs, struts, crossed rods with their
    ring plates, a riser, a caged ladder up one leg, a railed catwalk, a hatch, vent and lamp on the crown. Its words face +y"""
    s = Shape(name, angle=40); T = Shape(name + "_Tank", angle=40); L = Shape(name + "_Letters"); z1, z2, top = 13.70, 17.15, 18.62          # catwalk, shoulder, crown
    leg = lambda a, z, o=0.: (x + (lerp(5.25, R - .10, (z - .3) / (z1 - .3)) + o) * math.cos(a), y + (lerp(5.25, R - .10, (z - .3) / (z1 - .3)) + o) * math.sin(a), z0 + z)
    A = [2 * math.pi * (i + .5) / legs for i in range(legs)]
    bowl = [((R) * math.sin(math.pi / 2 * i / 7) if i else 0., z1 - 2.25 * math.cos(math.pi / 2 * i / 7)) for i in range(8)]; dome = [(R * math.cos(math.pi / 2 * i / 9), z2 + (top - z2) * math.sin(math.pi / 2 * i / 9)) for i in range(1, 9)] + [(0, top)]
    T.lathe(bowl + [(R, lerp(z1, z2, i / 4)) for i in range(1, 5)] + dome, TANK, 48, 'z', (x, y, z0))
    ring = lambda r, z, w=.05, t=.022: T.lathe([(r - .02, z - w), (r + t, z - w * .6), (r + t, z + w * .6), (r - .02, z + w)], shade(TANK, .86), 48, 'z', (x, y, z0), loop=True)
    for z in (z1 + .05, lerp(z1, z2, .34), lerp(z1, z2, .67), z2): ring(R, z)
    for i in (3, 6): ring(bowl[i][0], bowl[i][1], .04)
    for i in (2, 5): ring(dome[i][0], dome[i][1], .04)
    for k in range(3):                                                 # the plates' upright seams, staggered; none behind the words
        for i in range(10):
            a = 2 * math.pi * (i + .5 * k) / 10
            if math.sin(a) > .62: continue
            c, d = math.cos(a), math.sin(a); T.bar((x + (R + .004) * c, y + (R + .004) * d, z0 + lerp(z1, z2, k / 3 + .01)), (x + (R + .004) * c, y + (R + .004) * d, z0 + lerp(z1, z2, (k + 1) / 3 - .01)), .045, .035, shade(TANK, .86), up=(c, d, 0))
    for i in range(12):
        a = 2 * math.pi * i / 12; P = [(x + (r + .008) * math.cos(a), y + (r + .008) * math.sin(a), z0 + z) for r, z in dome[1:8]]; T.tube(P, .022, shade(TANK, .86), 5); P = [(x + (r + .008) * math.cos(a), y + (r + .008) * math.sin(a), z0 + z) for r, z in bowl[1:]]; T.tube(P, .022, shade(TANK, .86), 5)
    # the paint of 2019
    F = lambda u, v: (x - (R + .0) * math.sin(u / R), y + R * math.cos(u / R), z0 + v); up = lambda p: (p[0] - x, p[1] - y, 0); words(L, "HARMONY", F, 0, 16.02, 1.0, out=up); words(L, "CREEK", F, 0, 14.86, .98, out=up)
    c = lambda t: (.34 * math.sin(t * 5.4 + .4) * (1.15 - .5 * t) + .10, lerp(13.86, 14.62, t)); m = 22; W = lambda t: .36 * (1 - t) ** 1.3 + .055; E = [(c(i / m)[0] + W(i / m), c(i / m)[1]) for i in range(m + 1)] + [(c(i / m)[0] - W(i / m), c(i / m)[1]) for i in range(m, -1, -1)]
    for k in (-1, 1):
        h = [(k * .16, 13.86), (k * 2.3, 13.86), (k * 2.3, 14.10), (k * 1.9, 14.30), (k * 1.35, 14.40), (k * .8, 14.52), (k * .2, 14.64)]; L.panel(h if k > 0 else h[::-1], F, .03, HILLS, lift=.012, out=up, step=.3)
        for i, (u, g) in enumerate(((2.05, .30), (1.72, .42), (1.40, .34), (1.12, .30))): b = lerp(14.18, 14.46, 1 - (u - 1.1)); L.panel([(k * u - g * .24, b), (k * u + g * .24, b), (k * u, b + g)], F, .03, shade(HILLS, .7), lift=.03, out=up, step=.4)
    L.panel(E, F, .04, CREEK, lift=.032, out=up, step=.25)
    # legs, their feet, struts and rods
    for i, a in enumerate(A):
        b = A[(i + 1) % legs]; s.rod(leg(a, .30), leg(a, z1 - .05, -.02), .215, STEEL, 14); s.lathe([(0, -.6), (.75, -.6), (.75, .16), (.62, .24), (0, .24)], CONCRETE, 14, 'z', (leg(a, 0)[0], leg(a, 0)[1], z0)); s.lathe([(0, .24), (.42, .24), (.42, .30), (0, .30)], STEEL, 14, 'z', (leg(a, 0)[0], leg(a, 0)[1], z0))
        for z in (5.0, 9.4): s.rod(leg(a, z), leg(b, z), .125, STEEL, 8); [s.lathe([(0, -.16), (.29, -.16), (.29, .16), (0, .16)], STEEL, 12, 'z', leg(a, z))]
        for za, zb in ((.9, 4.8), (5.2, 9.2), (9.6, 13.2)):
            P, Q = leg(a, za), leg(b, zb); U, V = leg(b, za), leg(a, zb); M = tuple((p + q + u + v) / 4 for p, q, u, v in zip(P, Q, U, V)); [s.rod(e, M, .058, STEEL, 6) for e in (P, Q, U, V)]; c_, d_ = M[0] - x, M[1] - y; k = math.hypot(c_, d_); s.rod((M[0] - c_ / k * .05, M[1] - d_ / k * .05, M[2]), (M[0] + c_ / k * .05, M[1] + d_ / k * .05, M[2]), .21, STEEL, 12)
    # riser: a wide pipe with its hoops, a door at the foot, a flared head in the bowl
    s.lathe([(0, -.4), (1.15, -.4), (1.15, .28), (.70, .36), (.62, .5), (.62, 10.4), (.80, 11.1), (1.15, 11.62), (0, 11.62)], [CONCRETE, CONCRETE, CONCRETE, STEEL, STEEL, STEEL, STEEL, STEEL], 22, 'z', (x, y, z0)); [s.lathe([(.60, z - .06), (.655, z - .05), (.655, z + .05), (.60, z + .06)], shade(STEEL, .85), 22, 'z', (x, y, z0), loop=True) for z in (2.6, 5.0, 7.3, 9.4)]; s.lathe([(0, 0), (.30, 0), (.30, .08), (0, .10)], shade(STEEL, .8), 14, 'y', (x, y + .60, z0 + 1.3)); [s.rod((x + 5.2 * k * math.cos(A[0]) * .11, y, z0 + 5.0), leg(A[i], 5.0), .03, STEEL, 5) for i, k in ((0, 1), (2, -1), (3, -1), (5, 1))]
    # catwalk: deck, brackets, posts, two rails, a toe board
    s.lathe([(R - .02, z1 - .02), (R + .92, z1 - .02), (R + .92, z1 + .06), (R - .02, z1 + .06)], STEEL, 48, 'z', (x, y, z0), loop=True); n = 24
    for i in range(n):
        a = 2 * math.pi * i / n; c, d = math.cos(a), math.sin(a); p = lambda r, z: (x + r * c, y + r * d, z0 + z); s.bar(p(R + .88, z1 - .04), p(R - .22, z1 - .62), .05, .09, STEEL, up=(c, d, .4)); s.rod(p(R + .86, z1), p(R + .86, z1 + 1.10), .034, STEEL, 7)
    for r, z in ((.046, 1.10), (.034, .58)): s.tube([(x + (R + .86) * math.cos(2 * math.pi * i / 48), y + (R + .86) * math.sin(2 * math.pi * i / 48), z0 + z1 + z) for i in range(48)], r, STEEL, 7, loop=True)
    s.lathe([(R + .86, z1 + .06), (R + .90, z1 + .06), (R + .90, z1 + .20), (R + .86, z1 + .20)], STEEL, 48, 'z', (x, y, z0), loop=True)
    # the ladder up the leg that looks at the avenue's east side, its cage from 2.6 m, a locked guard at its foot
    a = A[0] if legs == 6 else A[0]; tu = (-math.sin(a), math.cos(a)); P = lambda z, o, k: (leg(a, z, o)[0] + tu[0] * k, leg(a, z, o)[1] + tu[1] * k, z0 + z)
    for k in (-.24, .24): s.rod(P(.5, .42, k), P(z1 + 1.1, .42, k), .034, STEEL, 7)
    for i in range(38): z = .8 + .34 * i; s.rod(P(z, .42, -.24), P(z, .42, .24), .020, STEEL, 5)
    for z in (1.2, 4.2, 7.2, 10.2, 13.0): [s.rod(P(z, .20, k), P(z, .42, k), .028, STEEL, 6) for k in (-.24, .24)]
    H = [(-.36, 0.0), (-.36, .42), (-.20, .68), (0, .76), (.20, .68), (.36, .42), (.36, 0.0)]
    for i in range(7): z = 2.8 + 1.66 * i; s.tube([P(z, .42 + v, u) for u, v in H], .038, STEEL, 6)
    for u, v in H[1:6:2]: s.rod(P(2.8, .42 + v, u), P(12.8, .42 + v, u), .034, STEEL, 5)
    s.panel([(-.30, .6), (.30, .6), (.30, 2.6), (-.30, 2.6)], lambda u, v: P(v, .50, u), .03, shade(STEEL, .8), out=(math.cos(a), math.sin(a), 0), step=1, grid=False)
    # the crown: a small railed platform, hatch, vent, lamp, and the short mast the picture of the place shows
    T.lathe([(0, top - .30), (1.25, top - .30), (1.25, top - .02), (0, top + .02)], STEEL, 24, 'z', (x, y, z0)); [T.rod((x + 1.2 * math.cos(i * math.pi / 5), y + 1.2 * math.sin(i * math.pi / 5), z0 + top - .05), (x + 1.2 * math.cos(i * math.pi / 5), y + 1.2 * math.sin(i * math.pi / 5), z0 + top + .85), .030, STEEL, 6) for i in range(10)]; [T.tube([(x + 1.2 * math.cos(2 * math.pi * i / 24), y + 1.2 * math.sin(2 * math.pi * i / 24), z0 + top + z) for i in range(24)], .034, STEEL, 6, loop=True) for z in (.45, .85)]
    T.lathe([(0, 0), (.24, 0), (.24, .22), (.42, .28), (.42, .36), (.10, .50), (0, .52)], STEEL, 16, 'z', (x - .55, y + .35, z0 + top)); T.box((x + .55, y - .35, z0 + top + .12), (.75, .75, .24), shade(TANK, .9)); T.box((x + .55, y - .35, z0 + top + .27), (.82, .82, .05), STEEL)
    q = [(x + .22 * math.cos(b), y + .22 * math.sin(b)) for b in (.5, .5 + 2.094, .5 + 4.189)]; [T.rod((u, v, z0 + top - .05), (u, v, z0 + top + 2.2), .034, GREY, 6) for u, v in q]
    for i in range(5): z = z0 + top + .25 + .42 * i; [T.rod((*q[k], z), (*q[(k + 1) % 3], z + (.42 if i < 4 else 0)), .022, GREY, 5) for k in range(3)]
    T.lathe([(0, 0), (.10, 0), (.10, .16), (0, .22)], RED, 10, 'z', (x, y, z0 + top + 2.2)); T.rod((x, y, z0 + top + 2.3), (x, y, z0 + top + 3.2), .022, GREY, 6)
    return [q.emit() for q in (s, T, L)]


def valve_house(name, x, y, yaw=0., z0=0.):
    """the small block building at the tower's foot: a steel door, a louvre, a flat roof with its edge, a lamp, pipes that come up outside"""
    s = Shape(name); B = (.72, .70, .65, 1.)
    with s.at((x, y, z0), yaw):
        s.box((0, 0, 1.25), (3.2, 2.4, 2.7), B, ch=0); [s.box((0, k * 1.205, .2 * i + .1), (3.2, .015, .02), shade(B, .75), ch=0) for k in (-1, 1) for i in range(1, 13)]; [s.box((k * 1.605, 0, .2 * i + .1), (.015, 2.4, .02), shade(B, .75), ch=0) for k in (-1, 1) for i in range(1, 13)]; s.box((0, 0, 2.68), (3.6, 2.8, .16), CONCRETE, ch=.03); s.box((0, 0, 2.80), (3.4, 2.6, .10), GREY)
        s.box((-.6, 1.22, 1.08), (.98, .06, 2.14), GREY); s.box((-.6, 1.25, 1.06), (.86, .05, 2.04), shade(BLUE, 1.2)); s.rod((-.30, 1.29, 1.02), (-.30, 1.36, 1.02), .045, STEEL); s.box((.85, 1.23, 1.7), (.80, .06, .60), GREY); [s.box((.85, 1.265, 1.48 + .10 * i), (.70, .03, .05), DARK, roll=30, ch=0) for i in range(5)]; s.box((-.6, 1.33, 2.40), (.26, .22, .14), DARK); s.box((-.6, 1.36, 2.33), (.18, .14, .03), LENS)
        s.tube([(1.9, .5, -.2), (1.9, .5, .7), (2.0, .5, .85), (2.9, .5, .85), (3.0, .5, .7), (3.0, .5, -.2)], .14, shade(BLUE, 1.3), 12); [s.rod((u, .5, .85), (u + .05, .5, .85), .23, shade(BLUE, 1.3), 14) for u in (2.12, 2.72)]; s.rod((2.45, .5, .85), (2.45, .5, 1.25), .05, DARK); s.tube([(2.45 + .20 * math.cos(i * math.pi / 6), .5 + .20 * math.sin(i * math.pi / 6), 1.25) for i in range(12)], .025, RED, 6, loop=True)
    return s.emit()


# ════════════════════════════════════════════════════════════════
# THE AVENUE
# ════════════════════════════════════════════════════════════════
def noise(x, y, seed=0):
    """a slow unevenness, -1 to 1"""
    return (math.sin(x * .73 + seed) * math.cos(y * .61 + seed * 1.7) + .6 * math.sin(x * 1.9 + y * 1.3 + seed * 2.1) + .4 * math.sin(3.7 * x - 2.9 * y + seed * .6)) / 2.


def hashed(i, j, k=0):
    n = (i * 374761393 + j * 668265263 + k * 1442695041) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; return ((n ^ (n >> 16)) & 0xFFFF) / 65536.


def field(name, x0, x1, y0, y1, cell, h, col, foot=.4, paint=None):
    """uneven ground: h(x, y) -> z over a grid, with a foot all round it"""
    s = Shape(name, angle=50); nx, ny = max(1, int(round((x1 - x0) / cell))), max(1, int(round((y1 - y0) / cell))); q = lambda i, j: j * (nx + 1) + i; X = lambda i: lerp(x0, x1, i / nx); Y = lambda j: lerp(y0, y1, j / ny)
    v = [(X(i), Y(j), h(X(i), Y(j))) for j in range(ny + 1) for i in range(nx + 1)]; low = min(p[2] for p in v) - foot; f = []; c = []
    for j in range(ny):
        for i in range(nx):
            a, b, d, e = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); f += [[a, b, d], [a, d, e]] if (i + j) % 2 else [[a, b, e], [b, d, e]]; k = (paint(X(i + .5), Y(j + .5)) if paint else None) or col; c += [k, k]
    rim = [q(i, 0) for i in range(nx)] + [q(nx, j) for j in range(ny)] + [q(i, ny) for i in range(nx, 0, -1)] + [q(0, j) for j in range(ny, 0, -1)]; n = len(v); v += [(v[i][0], v[i][1], low) for i in rim]; m = len(rim)
    for k in range(m): f.append([rim[(k + 1) % m], rim[k], n + k, n + (k + 1) % m]); c.append(col)
    s.add(v, f, c, closed=False); return s.emit()


def crack(s, x, y, a, L, z, seed, w=.05):
    """a sealed crack: a wandering bead of tar"""
    r = random.Random(seed); P = [(x, y)]
    while L > 0: d = r.uniform(.25, .6); a += r.uniform(-.55, .55); x, y = x + d * math.cos(a), y + d * math.sin(a); P.append((x, y)); a -= (a - a) * .5; L -= d
    s.ribbon(P, w, lambda u, v: (u, v, z(u, v)), TAR, lift=.016, t=.05, out=(0, 0, 1))


def manhole(s, x, y, z, r=.33):
    s.lathe([(0, -.05), (r + .10, -.05), (r + .10, .012), (r + .02, .018), (r + .02, .006), (r, .006), (r, .016), (0, .016)], [DARK, DARK, GREY, BLACK, BLACK, GREY, GREY], 24, 'z', (x, y, z)); [s.box((x + i * .11, y, z + .02), (.045, 2 * math.sqrt(max(.01, (r - .05) ** 2 - (i * .11) ** 2)), .016), shade(GREY, .8), ch=0) for i in (-2, -1, 0, 1, 2)]


def kerb(s, x, k, y0, y1, dips=(), hole=()):
    """a rolled kerb and its gutter pan along y, k the side it stands on; dips: (from, to) where a drive comes over it; hole: the drain's mouth"""
    ys = [y0]
    for a, b in dips: ys += [a - .8, a, b, b + .8]
    for a, b in hole: ys += [a - .02, a, b, b + .02]
    ys += [y0 + 3 * i for i in range(1, int((y1 - y0) / 3) + 1)] + [y1]; ys = sorted(set(y for y in ys if y0 <= y <= y1))
    def h(y):
        for a, b in dips:
            if a <= y <= b: return .035
            if a - .8 < y < a: return lerp(.15, .035, (y - a + .8) / .8)
            if b < y < b + .8: return lerp(.035, .15, (y - b) / .8)
        return .15
    R = []
    for y in ys: t = h(y); R.append([(x - k * .52, y, -.16), (x - k * .52, y, .004), (x - k * .10, y, -.022), (x - k * .05, y, t * .55), (x + k * .015, y, t * .93), (x + k * .06, y, t), (x + k * .18, y, t), (x + k * .18, y, -.16)])
    s.loft(R, CONCRETE); n = int((y1 - y0) / 3)
    for i in range(1, n): y = y0 + 3 * i; t = h(y); s.loft([[(x - k * .52, y + e, .0), (x - k * .10, y + e, -.02), (x + k * .19, y + e, -.02), (x + k * .19, y + e, t + .003), (x + k * .05, y + e, t + .003), (x - k * .055, y + e, t * .55 + .004), (x - k * .104, y + e, -.018), (x - k * .52, y + e, .008)] for e in (-.009, .009)], shade(CONCRETE, .55))


def walk(s, x, w, y0, y1, z=.10, seed=1, broken=(), dips=(), near=8.):
    """a sidewalk of slabs, none quite level with the next; broken: the numbers of slabs in pieces, lifted by a root"""
    r = random.Random(seed); n = int(round((y1 - y0) / 1.5)); L = (y1 - y0) / n; s.box((x, (y0 + y1) / 2, z - .13), (w - .06, y1 - y0, .12), shade(CONCRETE, .5), ch=0)
    for i in range(n):
        y = y0 + L * (i + .5); d = any(a - .5 < y < b + .5 for a, b in dips); zz = (.055 if d else z) + r.uniform(-.006, .006)
        if i in broken:
            for px, py, sx, sy, dz, p, q in ((-.26, .30, .50, .60, .05, 3, -4), (.27, .36, .46, .50, .085, -5, -5), (-.18, -.32, .66, .58, .03, 2, 4), (.36, -.26, .34, .66, .055, -6, 3)): s.box((x + px * w, y + py * L, zz + dz - .05), (sx * w, sy * L * .9, .10), shade(CONCRETE, r.uniform(.88, 1.0)), pitch=p, roll=q, yaw=r.uniform(-5, 5), ch=.012)
            continue
        s.box((x, y, zz - .05), (w - .012, L - .018, .10), shade(CONCRETE, r.uniform(.93, 1.05)), pitch=r.uniform(-.35, .35), roll=r.uniform(-.35, .35), ch=.010 if y < near else 0)


def meter_lid(s, x, y, z, yaw=0.):
    """a water meter's iron lid in its frame, let into the walk"""
    with s.at((x, y, z), yaw): s.box((0, 0, .0), (.62, .42, .03), shade(CONCRETE, .8), ch=.008); s.box((0, 0, .008), (.52, .32, .03), GREY, ch=.008); s.box((0, 0, .02), (.44, .24, .016), shade(GREY, .8), ch=0); [s.box((-.16 + .08 * i, 0, .031), (.028, .20, .012), GREY, ch=0) for i in range(5)]; s.rod((.19, .0, .02), (.19, 0, .034), .028, BLACK, 8)


def storm_drain(s, x, y, k):
    """a kerb inlet: the hood, the dark mouth under it, an iron grate in the gutter"""
    s.box((x + k * .42, y, .10), (.92, 1.9, .16), CONCRETE, ch=.03); s.box((x - k * .02, y, .055), (.10, 1.30, .11), BLACK, ch=0); s.box((x - k * .02, y, .135), (.16, 1.9, .07), shade(CONCRETE, .95), ch=.02); s.rod((x + k * .5, y, .17), (x + k * .5, y, .20), .29, GREY, 18); s.box((x - k * .30, y, -.02), (.46, 1.1, .05), BLACK, ch=0); [s.box((x - k * .30, y - .48 + .12 * i, .008), (.44, .045, .03), GREY, ch=0) for i in range(9)]; [s.box((x - k * .30 + e, y, .010), (.035, 1.1, .03), GREY, ch=0) for e in (-.21, .21)]


def pole(s, x, y, h=9.4, z=0., arms=1, can=False, along='y', lamp=None, guy=None, seed=0):
    """a wooden pole: crossarm on its braces with three pin insulators, a transformer can with its bushings and cut-outs, step bolts, a ground
    wire, a cable box. Returns the points its wires hang from (three on the arm, one below)"""
    r = random.Random(seed); lean = (r.uniform(-.06, .06), r.uniform(-.06, .06)); s.rod((x, y, z - .4), (x + lean[0], y + lean[1], z + h), .165, POLE, 12, r2=.115); X = lambda q: (x + lean[0] * q / h, y + lean[1] * q / h); tips = []; ax = (1, 0) if along == 'y' else (0, 1)
    for j in range(arms):
        zz = h - .42 - .75 * j; c = X(zz); o = (.16 * ax[1], .16 * ax[0]); s.bar((c[0] - ax[0] * 1.2 + o[0], c[1] - ax[1] * 1.2 + o[1], z + zz), (c[0] + ax[0] * 1.2 + o[0], c[1] + ax[1] * 1.2 + o[1], z + zz), .11, .13, shade(POLE, 1.1)); [s.bar((c[0] + ax[0] * .72 * k + o[0] * 1.3, c[1] + ax[1] * .72 * k + o[1] * 1.3, z + zz - .04), (c[0] + o[0] * .9, c[1] + o[1] * .9, z + zz - .62), .05, .025, STEEL) for k in (-1, 1)]
        for k in (-1.05, -.42 if j else 0, 1.05):
            p = (c[0] + ax[0] * k + o[0], c[1] + ax[1] * k + o[1], z + zz + (.06 if k else .06)); s.lathe([(0, 0), (.022, 0), (.022, .08), (.065, .09), (.075, .13), (.045, .15), (.06, .18), (.05, .23), (.028, .25), (0, .27)], (.36, .24, .20, 1.), 10, 'z', p); (tips.append((p[0], p[1], p[2] + .25)) if not j else None)
    c = X(h - 1.75); tips.append((c[0] + ax[0] * .16, c[1] + ax[1] * .16, z + h - 1.75)); s.lathe([(0, 0), (.05, 0), (.06, .05), (.035, .08), (.05, .12), (0, .13)], CREAM, 8, 'z', (c[0] + ax[0] * .16, c[1] + ax[1] * .16, z + h - 1.80))
    if can:
        c = X(h - 2.0); q = (c[0] - ax[0] * .42, c[1] - ax[1] * .42); s.lathe([(0, 0), (.20, 0), (.235, .05), (.235, .72), (.25, .74), (.25, .79), (.10, .86), (0, .87)], GREY, 18, 'z', (q[0], q[1], z + h - 2.45)); [s.lathe([(0, 0), (.035, 0), (.05, .05), (.03, .08), (.045, .13), (.025, .17), (0, .2)], (.36, .24, .20, 1.), 8, 'z', (q[0] + e * .1, q[1], z + h - 1.62)) for e in (-1, 1)]; [s.bar((c[0], c[1], z + h - 2.3 + e), (q[0], q[1], z + h - 2.3 + e), .10, .06, STEEL) for e in (0, .45)]; s.tube([(q[0], q[1], z + h - 1.44), (q[0] - .1, q[1] + .1, z + h - .9), (tips[0][0], tips[0][1], tips[0][2])], .018, BLACK, 5); s.box((c[0] + ax[0] * .75, c[1] + .16, z + h - .72), (.10, .09, .36), CREAM)
    s.bar((x + .14, y - .08, z), (x + lean[0] * .5 + .12, y - .08, z + h * .5), .06, .04, GREY); s.box((x, y - .20, z + 3.3), (.26, .16, .42), GREY); [s.rod((x - .12 * (1 if i % 2 else -1), y, z + 3.9 + .4 * i), (x - .30 * (1 if i % 2 else -1), y, z + 3.9 + .4 * i), .016, STEEL, 5) for i in range(8)]; s.box((x + .165, y, z + 1.75), (.02, .13, .20), CHROME, ch=0)
    if lamp: c = X(7.2); s.tube([(c[0], c[1], z + 6.7), (c[0] + lamp[0] * .35, c[1] + lamp[1] * .35, z + 7.25), (c[0] + lamp[0] * 1.1, c[1] + lamp[1] * 1.1, z + 7.55), (c[0] + lamp[0] * 1.9, c[1] + lamp[1] * 1.9, z + 7.60)], .035, STEEL, 8); s.lathe([(0, -.36), (.08, -.34), (.15, -.1), (.17, .16), (.10, .34), (0, .38)], STEEL, 12, 'x' if lamp[0] else 'y', (c[0] + lamp[0] * 2.2, c[1] + lamp[1] * 2.2, z + 7.60)); s.lathe([(0, 0), (.09, .02), (.12, .10), (0, .10)], LENS, 12, 'z', (c[0] + lamp[0] * 2.25, c[1] + lamp[1] * 2.25, z + 7.42))
    if guy: s.rod((x, y, z + h - 1.9), (x + guy[0], y + guy[1], z), .022, STEEL, 6); s.rod((lerp(x, x + guy[0], .72), lerp(y, y + guy[1], .72), z + lerp(h - 1.9, 0, .72)), (x + guy[0], y + guy[1], z), .045, YELLOW, 8)
    return tips


def wire(s, a, b, sag=.6, r=.030, n=10, col=BLACK):
    s.tube([(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)], r, col, 5)


def barrier(s, x0, x1, y, z=0.):
    """the town's own dead end: a steel W-beam on timber posts across the road, red diamonds on it"""
    n = 5
    for i in range(n): x = lerp(x0 + .25, x1 - .25, i / (n - 1)); s.box((x, y - .17, z + .28), (.20, .20, 1.10), WOOD, ch=.02); s.box((x, y - .055, z + .58), (.14, .06, .30), shade(WOOD, .8))
    P = [(.0, .42), (.0, .47), (.085, .52), (.085, .57), (.0, .615), (.0, .635), (.085, .68), (.085, .73), (.0, .78), (.0, .83)]; q = [(u, v) for u, v in P] + [(u - .022, v) for u, v in P[::-1]]; s.prism([(y + u, z + v) for u, v in q], x1 - x0, CHROME, 'x', ((x0 + x1) / 2, 0, 0)); [s.lathe([(0, -.02), (.028, -.02), (.028, .015), (0, .02)], GREY, 8, 'y', (lerp(x0 + .25, x1 - .25, i / (n - 1)), y + .01, z + .625)) for i in range(n)]
    for k, x in ((-1, x0), (1, x1)): s.tube([(x, y + .04, z + .625), (x + k * .16, y - .02, z + .625), (x + k * .20, y - .16, z + .625)], .10, CHROME, 8)
    for x in (lerp(x0, x1, .14), lerp(x0, x1, .5), lerp(x0, x1, .86)):
        s.bar((x, y - .10, z + .5), (x, y - .10, z + 1.25), .06, .035, STEEL)
        with s.at((x, y - .06, z + 1.30), roll=0, pitch=45): s.box((0, 0, 0), (.46, .03, .46), RED, ch=0); [s.box((a, .02, b), (.07, .015, .07), shade(RED, 1.35), ch=0) for a in (-.14, 0, .14) for b in (-.14, 0, .14)]


def road_sign(s, x, y, kind='diamond', face=0., h=2.15, z=0.):
    """a sign on a square steel post, facing `face` degrees (0 = +y): 'diamond' yellow with two dark bars, 'plate' white, 'street' two green blades"""
    s.bar((x, y, z - .2), (x, y, z + h + (.55 if kind != 'street' else .75)), .055, .055, STEEL); [s.rod((x, y - .035, z + .35 * i), (x, y + .035, z + .35 * i), .010, BLACK, 5) for i in range(1, 7)]
    with s.at((x, y, z + h + .10), face):
        if kind == 'diamond':
            with s.at((0, .05, 0), pitch=45): s.panel(fillet([(-.34, -.34), (.34, -.34), (.34, .34), (-.34, .34)], .06, 3, True), lambda u, v: (u, 0, v), .025, YELLOW, out=(0, 1, 0), step=.5); p = fillet([(-.30, -.30), (.30, -.30), (.30, .30), (-.30, .30)], .05, 3, True); s.ribbon(p + [p[0]], .028, lambda u, v: (u, 0, v), BLACK, lift=.012, t=.02, out=(0, 1, 0))
            [s.box((0, .062, e), (w, .014, .10), BLACK, ch=0) for e, w in ((.09, .46), (-.09, .30))]
        elif kind == 'plate': s.panel(fillet([(-.23, -.34), (.23, -.34), (.23, .34), (-.23, .34)], .05, 3, True), lambda u, v: (u, .05, v), .025, WHITE, out=(0, 1, 0), step=.5); [s.box((0, .055, .20 - .13 * i), (w, .014, .05), RED if i == 0 else DARK, ch=0) for i, w in enumerate((.34, .30, .34, .22))]
        else: s.box((0, 0, .52), (.86, .035, .20), (.12, .42, .24, 1.)); s.box((0, 0, .75), (.035, .76, .20), (.12, .42, .24, 1.)); s.box((-.05, .022, .52), (.62, .012, .07), WHITE, ch=0); s.box((-.05, -.022, .52), (.62, .012, .07), WHITE, ch=0); s.box((.022, 0, .75), (.012, .52, .07), WHITE, ch=0)


def bin_(s, x, y, yaw=0., z=0., col=(.22, .36, .30, 1.), open_=False):
    """a wheeled refuse bin, its lid's hinge at the back"""
    with s.at((x, y, z), yaw):
        ring = lambda a, b, h, o=0: [(o - a, -b, h), (o + a, -b, h), (o + a, b, h), (o - a, b, h)]; s.loft([ring(.23, .24, .06, .02), ring(.25, .27, .30, .01), ring(.30, .31, .98)], col); s.box((.0, 0, .985), (.68, .68, .05), shade(col, .85)); [s.lathe([(0, 0), (.125, 0), (.125, .06), (0, .06)], BLACK, 14, 'y', (-.24, k * .29 - .03, .125)) for k in (-1, 1)]; s.rod((-.24, -.3, .125), (-.24, .3, .125), .02, STEEL, 6); s.rod((-.37, -.26, 1.0), (-.37, .26, 1.0), .022, shade(col, .7), 7); [s.box((-.33, k * .24, 1.0), (.10, .04, .05), shade(col, .7), ch=0) for k in (-1, 1)]
        with s.at((-.32, 0, 1.02), pitch=0 if not open_ else -105): s.panel(fillet([(0, -.34), (.68, -.34), (.68, .34), (0, .34)], .06, 2, True), lambda u, v: (u, v, .07 - .12 * (u - .34) ** 2 - .10 * v * v), .05, shade(col, 1.1), out=(0, 0, 1), step=.2)


def garden_chair(s, x, y, yaw=0., z=0., col=(.78, .80, .80, 1.)):
    """a shell-backed metal lawn chair on bent tube legs"""
    with s.at((x, y, z), yaw):
        s.panel(fillet([(-.24, -.26), (.26, -.26), (.26, .26), (-.24, .26)], .08, 2, True), lambda u, v: (u, v, .42 + .05 * u + .25 * v * v), .025, col, out=(0, 0, 1), step=.17); s.panel(fillet([(-.27, .40), (.27, .40), (.29, .80), (.14, .94), (-.14, .94), (-.29, .80)], .10, 2, True), lambda u, v: (-.22 - .22 * (v - .40) + .55 * u * u, u, v), .025, col, out=(1, 0, 0), step=.17)
        for k in (-1, 1): s.tube([(-.30, k * .27, .02), (.26, k * .27, .02), (.33, k * .27, .10), (.27, k * .28, .60), (.20, k * .28, .64), (-.32, k * .27, .60)], .017, STEEL, 7)


def low_mesh_fence(name, p, q, h=1.1, gap=(), seed=1, z=0.):
    """a front yard's chain link, waist high: posts, rail and the wire (a wide diamond that holds). gap: (from, to) in metres left open for a gate, standing ajar"""
    s = Shape(name); L, d, n = _run(p, q); at = lambda u, o, v: (p[0] + d[0] * u + n[0] * o, p[1] + d[1] * u + n[1] * o, z + v); runs = []; a = 0.
    for g in gap: runs.append((a, g[0])); a = g[1]
    runs.append((a, L))
    for a, b in runs:
        N = max(1, int(round((b - a) / 2.6))); [s.rod(at(lerp(a, b, i / N), 0, -.2), at(lerp(a, b, i / N), 0, h + .03), .034 if i in (0, N) else .028, STEEL, 8) for i in range(N + 1)]; [s.lathe([(0, 0), (.036, 0), (.02, .05), (0, .055)], CHROME, 8, 'z', at(lerp(a, b, i / N), 0, h + .02)) for i in range(N + 1)]; s.rod(at(a, 0, h), at(b, 0, h), .022, STEEL, 7); mesh_wires(s, lambda u, v: at(u, .03, v), a, b, .05, h, cell=.17, r=.0085)
    for a, b in gap:
        w = b - a - .1; o = at(a + .05, 0, 0); t = math.degrees(math.atan2(d[1], d[0])) + 62
        with s.at(o, t): s.tube([(0, 0, .10), (w, 0, .10), (w, 0, h - .02), (0, 0, h - .02)], .020, STEEL, 7, loop=True); mesh_wires(s, lambda u, v: (u, .02, v), .02, w - .02, .10, h - .02, cell=.17, r=.0085); s.box((w - .03, 0, h * .62), (.10, .05, .06), CHROME)
    return s.emit()


def picket_fence(name, p, q, h=.95, gap=(), seed=1, z=0., col=WHITE):
    """a front yard's fence: broad pickets with cut heads on two rails, posts with caps, a gate standing ajar in each gap (from, to in metres)"""
    s = Shape(name); r = random.Random(seed); L, d, n = _run(p, q); t = math.degrees(math.atan2(d[1], d[0])); runs = []; a = 0.
    def run(w):
        k = max(1, int(round(w / .19))); [s.box((w / 2, .035, v), (w, .04, .09), shade(col, .9), ch=0) for v in (.24, h - .28)]
        for i in range(k): x = w * (i + .5) / k; o = r.uniform(-.012, .012); s.prism([(x - .058, .06), (x + .058, .06), (x + .058, h - .08 + o), (x, h + o), (x - .058, h - .08 + o)], .024, shade(col, r.uniform(.92, 1.03)), 'y', (0, 0, 0))
    for g in gap: runs.append((a, g[0])); a = g[1]
    runs.append((a, L))
    for a, b in runs:
        with s.at((p[0] + d[0] * a, p[1] + d[1] * a, z), t):
            k = max(1, int(round((b - a) / 2.4))); run(b - a)
            for i in range(k + 1): x = (b - a) * i / k; s.box((x, .09, h * .5), (.10, .10, h + .10), col, ch=.01); s.prism([(-.075, 0), (.075, 0), (0, .07)], .15, shade(col, .95), 'y', (x, .09, h + .05))
    for a, b in gap:
        with s.at((p[0] + d[0] * a, p[1] + d[1] * a, z), t + 62): run(b - a - .08); s.bar((.04, .07, .26), (b - a - .14, .07, h - .30), .03, .08, shade(col, .9))
    return s.emit()


def weeds(name, spots, h=.16, seed=1, col=((.30, .42, .20, 1.), (.38, .46, .24, 1.), (.46, .47, .26, 1.))):
    """clumps of coarse grass: a few broad bent blades each, thick enough to hold. spots (x, y, z) or (x, y, z, size)"""
    s = Shape(name, angle=20); r = random.Random(seed)
    for q in spots:
        x, y, z = q[:3]; k = h * (q[3] if len(q) > 3 else 1) * r.uniform(.7, 1.3); n = r.choice((4, 5, 6)); a0 = r.uniform(0, 6.28); c = r.choice(col)
        for i in range(n):
            a = a0 + 6.283 * i / n + r.uniform(-.3, .3); g = k * r.uniform(.7, 1.15); u, v = math.cos(a), math.sin(a); w = .020 + .05 * k; b = (x + u * .02, y + v * .02, z - .02); m = (x + u * g * .32, y + v * g * .32, z + g * .72); e = (x + u * g * .95, y + v * g * .95, z + g * .80); V = [(b[0] - v * w, b[1] + u * w, b[2]), (b[0] + v * w, b[1] - u * w, b[2]), (m[0] + v * w * .9, m[1] - u * w * .9, m[2]), (m[0] - v * w * .9, m[1] + u * w * .9, m[2]), e]
            s.add(V, [[0, 1, 2, 3], [3, 2, 4], [3, 2, 1, 0], [4, 2, 3]], shade(c, r.uniform(.85, 1.15)), closed=False)
    return s.emit()


def wood(name, p, q, h=11., rows=2, deep=9., gap=.62, seed=1, col=((.27, .35, .24, 1.), (.31, .38, .27, 1.), (.25, .33, .24, 1.)), pale=0., z=0., trunks=True, leafy=False):
    """a wood seen from outside: whole trees side by side, a trunk that forks into a crown of four or five rounded masses, no two the same height"""
    s = Shape(name, angle=180); r = random.Random(seed); L, d, n = _run(p, q); k = max(2, int(L / (h * gap))); f = lambda c: tuple(lerp(a, .62, pale) for a in c[:3]) + (1.,)
    for w in range(rows):
        for i in range(k):
            u = (i + r.uniform(.15, .85) + .5 * (w % 2)) / k * L; o = deep * (w / max(1, rows - 1) if rows > 1 else 0) + r.uniform(-.1, .1) * h; x, y = p[0] + d[0] * u + n[0] * o, p[1] + d[1] * u + n[1] * o; t = h * r.uniform(.72, 1.12) * (1 + .10 * w); c = f(r.choice(col)); a0 = r.uniform(0, 6.28)
            if w == 0 and trunks: s.rod((x, y, z - .3), (x + r.uniform(-.3, .3), y, z + t * .45), t * .030, f((.36, .30, .25, 1.)), 5, r2=t * .020)
            m = r.choice((3, 4, 4)) if pale < .2 else 2; R = t * r.uniform(.22, .28); g = dict(n=10, m=7, rough=.13) if leafy else dict(n=8, m=5); s.lump((x, y, z + t * .74), R * 1.05, c, k=.92, noise=.16, seed=r.randrange(9999), **g)
            for j in range(m): a = a0 + 6.283 * j / m; e = R * r.uniform(.72, 1.0); s.lump((x + math.cos(a) * R * 1.05, y + math.sin(a) * R * .8, z + t * r.uniform(.40, .60)), e, shade(c, r.uniform(.88, 1.08)), k=.80, noise=.18, seed=r.randrange(9999), **(dict(n=9, m=6, rough=.14) if leafy else dict(n=7, m=4)))
    return s.emit()


def far_trees(name, spots, seed=1, col=((.27, .35, .22, 1.), (.31, .39, .25, 1.), (.24, .33, .22, 1.))):
    """single spreading trees for the next streets: a trunk that forks in three, a crown of seven masses. spots (x, y, height)"""
    s = Shape(name, angle=180); r = random.Random(seed)
    for x, y, h in spots:
        c = r.choice(col); a0 = r.uniform(0, 6.28); R = h * .24; s.rod((x, y, -.4), (x, y, h * .30), h * .045, (.36, .30, .25, 1.), 7, r2=h * .032)
        for i in range(3): a = a0 + 2.094 * i; s.rod((x, y, h * .27), (x + math.cos(a) * h * .26, y + math.sin(a) * h * .26, h * .62), h * .026, (.36, .30, .25, 1.), 5, r2=h * .013)
        s.lump((x, y, h * .80), R * .95, c, k=.72, noise=.16, seed=r.randrange(9999), n=8, m=4)
        for i in range(6): a = a0 + 1.047 * i + r.uniform(-.2, .2); s.lump((x + math.cos(a) * h * .33, y + math.sin(a) * h * .33, h * r.uniform(.56, .74)), R * r.uniform(.72, .95), shade(c, r.uniform(.88, 1.1)), k=.66, noise=.18, seed=r.randrange(9999), n=7, m=4)
    return s.emit()


def weld(names, angle=28):
    """parts drawn sheet by sheet share their corners again: the same look, half the points to store"""
    import bpy, bmesh
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(o.name.startswith(n) for n in names):
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); b.to_mesh(o.data); b.free()
    soften(names, angle)


def soften(names, angle=75):
    """round the light over leaves that were cut flat: no more like stones, and a third of the points to store"""
    import bpy
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(o.name.startswith(n) for n in names):
            me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            if hasattr(me, 'use_auto_smooth'): me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(angle)
            elif hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(angle))


# ════════════════════════════════════════════════════════════════
# THE SMALL HOUSES (1950s and 60s): deep_out's walls, windows and roofs on older, lower plans
# ════════════════════════════════════════════════════════════════
def bungalow(name, cx, cy, front, *, w=10.4, d=7.6, kind='gable', style='siding', wall=(.80, .76, .66, 1.), roof=(.38, .34, .31, 1.), door=(.36, .22, .18, 1.), stone=(.62, .42, .34, 1.),
             porch='shed', car='L', lit=(), seed=1, detail=2, B=.42, H=2.62, p=.40, shutters=None, cooler='R', chimney=False, aerial=True, posts='wood', rail=False, back_porch=True, z0=0.):
    """a small house of the fifties. Frame as in deep_out (u to the right as you look at it, v out of its front). kind: 'gable' (ridge along
    the street), 'front' (gable to the street), 'hip'. porch: 'shed' (a lean-to over half the front), 'gable' (its own small gable), 'stoop'
    (slab, steps and a tin awning). car: the side of the carport or None. cooler: the side with an air conditioner in the window"""
    rnd = random.Random(seed); S = O.Shape(O._house_frame(cx, cy, z0, front)); hu, hv = w / 2, d / 2; P1 = B + H; T1 = O.TRIM; det = detail; dim = O.dim
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2])); WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2])); WL = S.sub(lambda q: (-hu - q[1], q[0], q[2])); WR = S.sub(lambda q: (hu + q[1], -q[0], q[2])); g = {'L': -1, 'R': 1}.get(car, 0)
    da = {'shed': -g * w * .06 if g else 0., 'gable': 0., 'stoop': g * w * .10}[porch]                 # the front door
    pic = -1 if g >= 0 else 1; big = pic * w * .28; W = [('F0', 'F', big, B + .62, 2.1 if kind != 'front' else 1.7, 1.45), ('F1', 'F', -pic * w * .30, B + .80, 1.3, 1.25), ('B0', 'B', -hu + 1.7, B + .85, 1.2, 1.2), ('B1', 'B', hu - 2.0, B + 1.05, .85, .9), ('B2', 'B', hu * .22, B + .95, 1.3, 1.05), ('L0', 'L', d * .22, B + .85, 1.1, 1.2), ('L1', 'L', -d * .26, B + .85, 1.1, 1.2), ('R0', 'R', d * .26, B + .85, 1.1, 1.2), ('R1', 'R', -d * .22, B + .85, 1.1, 1.2)]
    if chimney: W = [q for q in W if q[0] != ('R0' if g <= 0 else 'L1')]
    F = {'F': (WF, hu), 'B': (WB, hu), 'L': (WL, hv), 'R': (WR, hv)}; bd = -hu * .42                    # the back door
    S.box(-hu + .04, hu - .04, -hv + .04, hv - .04, -.3, B, (.62, .61, .58, 1.) if style == 'siding' else dim(stone, .9), skip=('-z', '+z'))
    for f, h in ((WF, hu), (WB, hu), (WL, hv), (WR, hv)):                # crawl-space vents, the sill board
        for a in (-h * .62, h * .55): f.box(a - .22, a + .22, -.06, .02, .10, .32, T1, skip=('-v',)); [f.box(a - .18, a + .18, .0, .035, .13 + .045 * i, .155 + .045 * i, O.IRON, skip=('-v',)) for i in range(4)]
        f.box(-h - .02, h + .02, -.02, .05, B - .06, B + .10, T1, skip=('-v',))
    for k, (f, h) in F.items():
        holes = [(a, zb, ww, hh) for n, s, a, zb, ww, hh in W if s == k] + ([(da, B, .95, 2.05)] if k == 'F' else [(bd, B, .85, 2.0)] if k == 'B' else [])
        brick = style == 'brick' or (style == 'half' and k == 'F'); O._wall(f, -h, h, B, P1, holes, 'brick' if brick else 'siding', stone if brick else wall, det, rnd)
        if det and not brick: [f.box(sg * (h - .10), sg * (h + .035), -.02, .035, B, P1, T1, skip=('-v',)) for sg in (-1, 1)]
        if det: f.box(-h, h, 0., .04, P1 - .16, P1, T1, skip=('-v',))
    sh = shutters
    for n, s, a, zb, ww, hh in W:
        O._window(F[s][0], a, zb, ww, hh, rnd=rnd, lit=n in lit, detail=det, shutter=sh if s == 'F' and sh else None, kind='drapes' if n == 'F0' else None)
        if (cooler == 'R' and n == 'R1') or (cooler == 'L' and n == 'L0') or (cooler == 'B' and n == 'B2'):       # an air conditioner sits in this one
            f = F[s][0]; f.box(a - .36, a + .36, -.10, .42, zb + .03, zb + .47, (.80, .79, .74, 1.)); [f.box(a - .32, a + .32, .42, .445, zb + .08 + .055 * i, zb + .105 + .055 * i, O.IRON) for i in range(7)]; [f.box(a + e - .02, a + e + .02, .02, .38, zb - .10, zb - .02, O.GALV) for e in (-.25, .25)]; f.box(a - ww / 2 + .05, a - .36, -.10, -.02, zb + .03, zb + .47, CREAM); f.box(a + .36, a + ww / 2 - .05, -.10, -.02, zb + .03, zb + .47, CREAM)
    # the roof
    if kind == 'hip': O._roof_hip(S, -hu, hu, -hv, hv, P1, p, roof, det, e=.55); top = P1 + min(hu, hv) * p + .17
    elif kind == 'front':
        O._roof_gable(S.sub(lambda q: (q[0], q[1], q[2])), hu, P1, p, -hv, hv, roof, det, e=.50); top = P1 + hu * p + .17; [O._gable_wall(f, hu, P1, p, 'siding', wall, det) for f in (WF, WB)]
    else:
        O._roof_gable(S.sub(lambda q: (q[1], q[0], q[2])), hv, P1, p, -hu, hu, roof, det, e=.50); top = P1 + hv * p + .17; [O._gable_wall(f, hv, P1, p, 'siding', wall, det) for f in (WL, WR)]
    zt = (lambda u, v: P1 + (hv - abs(v)) * p + .17) if kind != 'front' else (lambda u, v: P1 + (hu - abs(u)) * p + .17)
    if kind == 'hip': zt = lambda u, v: P1 + min(hv - abs(v), hu - abs(u)) * p + .17
    if det:
        for u, v, r, h in ((hu * .45, -hv * .42, .055, .42), (-hu * .30, -hv * .5, .05, .36)): S.lathe(u, v, zt(u, v) - .12, [(.16, 0), (.12, .14), (r, .18), (r, .18 + h), (0, .18 + h)], O.GALV, 8)
        S.lathe(hu * .1, -hv * .30, zt(hu * .1, -hv * .30) - .1, [(.20, 0), (.16, .18), (.16, .32), (.28, .42), (.31, .55), (.2, .70), (0, .76)], O.GALV, 12)
    if chimney:
        k = 1 if g <= 0 else -1; f = WR if k > 0 else WL; c = -hv * .42 if k > 0 else hv * .42; f.box(c - .55, c + .55, 0., .62, -.3, 1.7, stone, skip=('-v', '-z')); f.prism([(c - .55, 1.7), (c + .55, 1.7), (c + .36, 2.2), (c - .36, 2.2)], 'v', 0., .62, stone); f.box(c - .36, c + .36, 0., .62, 2.2, top + .55, stone); f.box(c - .43, c + .43, -.07, .69, top + .55, top + .70, dim(stone, .9)); f.box(c - .15, c + .15, .16, .46, top + .70, top + .95, (.60, .42, .34, 1.)); O._bricks_box(f, c - .36, c + .36, .62, 2.2, top + .5, stone, rnd) if det > 1 else None
    if aerial and det:                                                    # a dish on the end wall
        f = WL if g > 0 else WR; f.box(.52, .68, 0., .05, P1 - .62, P1 - .40, O.GALV); f.tube([(.6, .03, P1 - .5), (.6, .34, P1 - .42), (.6, .36, P1 - .16)], .030, O.GALV, 6); T = f.sub(lambda q: (.6 + q[0], .44 + q[2] * .82 + q[1] * .57, P1 + .02 + q[1] * .82 - q[2] * .57)); T.lathe(0., 0., 0., [(.0, -.05), (.20, -.02), (.33, .05), (.35, .05), (.21, -.05), (0, -.08)], (.70, .70, .68, 1.), 16); T.tube([(0, -.30, .02), (0, -.12, .36)], .018, O.GALV, 5); T.box(-.05, .05, -.17, -.07, .32, .42, O.IRON)
    # the front door and its porch
    O._door(WF, da, B, .95, 2.05, door, det, lite=True, lit='door' in lit); O._lantern(WF, da + .78, B + 1.70, 'porch' in lit) if det else None
    q = (lambda a: (a - .50, a + .50)); x0, x1 = q(da); [WF.box(*e, .04, .075, *z, dim(T1, .95)) for e, z in (((x0, x0 + .08), (B, B + 2.08)), ((x1 - .08, x1), (B, B + 2.08)), ((x0, x1), (B, B + .22)), ((x0, x1), (B + .92, B + 1.02)), ((x0, x1), (B + 1.98, B + 2.08)))] if det > 1 else None      # the screen door's frame
    pd = 2.1
    if porch == 'stoop':
        S.box(da - .95, da + .95, hv, hv + 1.25, -.3, B - .05, CONCRETE); [S.box(da - .8, da + .8, hv + 1.25 + .30 * i, hv + 1.55 + .30 * i, -.3, (B - .05) * (1 - (i + 1) / 3), CONCRETE) for i in range(2)]
        for k in range(9): a = da - .8 + .2 * k; S.prism([(hv, B + 2.62), (hv + 1.05, B + 2.20), (hv + 1.05, B + 2.02), (hv + 1.02, B + 2.02), (hv + 1.02, B + 2.17), (hv, B + 2.58)], 'u', a - .098, a + .098, T1 if k % 2 else dim(door, 1.6))
        for k in (-1, 1): S.tube([(da + k * .86, hv + .06, B + 1.75), (da + k * .86, hv + 1.0, B + 2.12)], .02, T1, 6); S.tube([(da + k * .88, hv + .10, B - .05), (da + k * .88, hv + .10, B + .85), (da + k * .88, hv + 1.18, B + .85), (da + k * .88, hv + 1.85, .85), (da + k * .88, hv + 1.85, -.1)], .032, O.IRON, 7); S.tube([(da + k * .88, hv + .64, B - .05), (da + k * .88, hv + .64, B + .85)], .026, O.IRON, 6)
    else:
        u0, u1 = (da - 1.75, da + 1.75) if porch == 'gable' else ((-hu, da + 1.15) if big < 0 else (da - 1.15, hu)); S.box(u0, u1, hv, hv + pd, B - .16, B - .03, (.60, .58, .54, 1.) if posts != 'wood' else WOOD); S.box(u0 + .06, u1 - .06, hv + pd - .10, hv + pd - .04, -.3, B - .16, dim(T1, .8)); [S.box(u - .03, u + .03, hv + pd - .11, hv + pd - .02, -.2, B - .16, dim(T1, .7)) for u in [lerp(u0 + .1, u1 - .1, i / 7) for i in range(8)]]; [S.box(u, u + .06, hv, hv + pd - .05, -.3, B - .16, dim(T1, .8)) for u in (u0 + .03, u1 - .09)]
        [S.box(da - .65, da + .65, hv + pd + .30 * i, hv + pd + .32 + .30 * i, -.3, (B - .03) * (1 - (i + 1) / 3), CONCRETE) for i in range(2)]; zb = B + 2.20; n = 2 if porch == 'gable' else 3; us = [lerp(u0 + .12, u1 - .12, i / (n - 1)) for i in range(n)]
        if n == 3 and abs(us[1] - da) < .75: us[1] = da + (.80 if us[1] > da else -.80)
        for u in us:
            if posts == 'iron': S.box(u - .07, u + .07, hv + pd - .19, hv + pd - .05, B - .03, zb, T1); S.box(u - .20, u + .20, hv + pd - .32, hv + pd + .06, -.2, B + .75, stone); S.box(u - .23, u + .23, hv + pd - .35, hv + pd + .09, B + .75, B + .82, CONCRETE)        # a post on a brick foot
            else: S.box(u - .06, u + .06, hv + pd - .18, hv + pd - .06, B - .03, zb, T1); S.box(u - .10, u + .10, hv + pd - .22, hv + pd - .02, B - .03, B + .12, T1); S.box(u - .10, u + .10, hv + pd - .22, hv + pd - .02, zb - .10, zb, T1)
        S.box(u0 + .02, u1 - .02, hv + pd - .20, hv + pd - .04, zb, zb + .20, T1)
        if porch == 'gable': half = (u1 - u0) / 2; Tq = S.sub(lambda q: (da + q[0], q[1], q[2])); O._roof_gable(Tq, half, zb + .20, p, hv + .30 - half, hv + pd, roof, det, e=.30, near_only=True, gut=False); O._gable_wall(S.sub(lambda q: (da + q[0], hv + pd - .04 + q[1], q[2])), half, zb + .20, p, 'siding', wall, det, vent=False); [S.box(u, u + .1, hv, hv + pd - .1, zb, zb + .20, T1) for u in (u0 + .04, u1 - .14)]
        else: O._shed_roof(S, u0 - .15, u1 + .15, hv, hv + pd + .32, P1 + .06, zb + .26, roof, det)
        for a, b in ([(u0 + .12, da - .78), (da + .78, u1 - .12)] if rail else ()):           # a boarded half wall, open at the steps
            if b - a > .5: S.box(a, b, hv + pd - .16, hv + pd - .08, B - .03, B + .74, wall); S.box(a - .02, b + .02, hv + pd - .20, hv + pd - .04, B + .74, B + .80, T1); [S.box(a, b, hv + pd - .08, hv + pd - .065, B + .12 + .16 * i, B + .135 + .16 * i, dim(wall, .7)) for i in range(4)]
    # the carport: posts, a flat sheet roof with its ribs, what stands at its back
    if g:
        a, b = (-hu - 3.3, -hu - .02) if g < 0 else (hu + .02, hu + 3.3); v0, v1 = -hv + .5, hv - .6; ze = P1 - .42
        S.box(a - .1, b, v0 - .2, v1 + .3, ze, ze + .10, (.84, .84, .80, 1.)); [S.box(a - .14, a - .08, v0 - .22, v1 + .32, ze - .10, ze + .13, T1)] if g < 0 else [S.box(b + .0, b + .06, v0 - .22, v1 + .32, ze - .10, ze + .13, T1)]; [S.box(a - .1, b, v, v + .06, ze - .10, ze + .13, T1) for v in (v1 + .28, v0 - .22)]; [S.box(a, b, v - .04, v + .04, ze - .12, ze, T1) for v in (lerp(v0, v1, .33), lerp(v0, v1, .67))]; [S.box(a + (b - a) * (i + .5) / 9 - .025, a + (b - a) * (i + .5) / 9 + .025, v0 - .2, v1 + .3, ze + .10, ze + .135, (.76, .76, .72, 1.)) for i in range(9)]
        e = a + .08 if g < 0 else b - .08; [S.tube([(e, v, 0.), (e, v, ze)], .045, T1, 8) for v in (v0 + .1, lerp(v0, v1, .5), v1)]; S.box(a - .1, b + .1, v0 - .3, hv + 5.3, -.25, .0, CONCRETE); [S.box(a - .1, b + .1, q - .012, q + .012, -.02, .007, dim(CONCRETE, .55)) for q in (v1 - 2.4, v1 + .1, hv + 1.7, hv + 3.6)]; S.box((a + b) / 2 - .012, (a + b) / 2 + .012, v1 + .1, hv + 5.3, -.02, .007, dim(CONCRETE, .55)); S.box((a + b) / 2 - 1.3, (a + b) / 2 + 1.3, v0 - .1, v0 + .85, 0., 2.0, dim(wall, .92)); S.box((a + b) / 2 - .42, (a + b) / 2 + .42, v0 + .85, v0 + .89, .06, 1.92, dim(door, 1.3)); S.box((a + b) / 2 + .28, (a + b) / 2 + .34, v0 + .89, v0 + .94, .9, 1.0, O.IRON)
    # the back: steps, a door, a small roof, a meter, a tap
    O._door(WB, bd, B, .85, 2.0, dim(door, 1.2), det, lite=True, lit='back' in lit); WB.box(bd - .75, bd + .75, 0., 1.1, -.3, B - .05, CONCRETE); WB.box(bd - .65, bd + .65, 1.1, 1.42, -.3, B * .45, CONCRETE)
    if back_porch and det: O._shed_roof(S.sub(lambda q: (-q[0], -q[1], q[2])), bd - .95, bd + .95, hv, hv + 1.25, B + 2.52, B + 2.28, roof, 1); [WB.box(bd + k * .82 - .04, bd + k * .82 + .04, 1.08, 1.16, -.05, B + 2.18, T1) for k in (-1, 1)]
    if det:
        f = WR if g <= 0 else WL; a = -hv * .05; f.box(a - .16, a + .16, 0., .13, 1.15, 1.72, (.56, .57, .57, 1.)); f.lathe(a, .13, 1.38, [(.09, 0.), (.09, .02), (0., .02)], O.GALV, 10); f.tube([(a, .07, 1.72), (a, .07, P1 + .9 if kind == 'gable' else P1 - .5)], .032, O.GALV, 6); f.box(a - .75, a - .45, .02, .30, .30, .55, (.62, .62, .60, 1.)); f.tube([(a - .6, .16, -.1), (a - .6, .16, .32)], .03, O.GALV, 6)
        ez = P1 - .50 * p - .02
        if kind == 'gable' and porch != 'shed': O._downpipe(S, hu - .12, hv, ez, dv=.95)
        for sg in (-1, 1): (O._downpipe(S, sg * (hu - .12), -hv, ez, dv=-.95) if kind != 'front' else O._downpipe(S, sg * hu, -hv + .2, ez, du=sg * .95))
    S.emit(name); return S
