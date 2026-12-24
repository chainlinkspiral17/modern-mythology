"""Above the Record — vol 1 ch 12, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol1_ch12_history.json:
  node 47 "Jacob flies over history. It's laid out like a board game seen from
          above, a map with the paint still wet, little lit-up places where things
          happened, and he can zoom in on any of them by looking."
  node 50 "It's a lot of people, having the worst day of their lives in tiny
          dioramas."
  node 57 "Below him one of the little lit places brightens: an old city, a
          square, a stake and smoke."
  node 61 "The square comes up close. Smoke, crowd, and in the middle a girl in
          armor that doesn't fit her" (the crowd and the girl are not built)
  node 83 "A horizon line comes back, clean and level."
The look follows the painting the scene shows (vol1_above_the_record.jpg): dark
land cut up by rivers and islands, lit towns, the old city on the near bank.

THE SCALE IS A MODEL'S, 1 to 50 (a house is 16 cm): a splat reaches 50 m, so the
country is a table 130 m wide and the aeroplane is a camera 2 to 9 m above it.
The old city stands at (4, 14), its square in the middle, stake and all. A line
of flat round spaces runs from place to place, as on a board.
Smoke is not built: it moves, so the game draws it.
NEXT (draft 2): the square as a set of its own at life size, for node 61.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import *
from _props.stage_kit_b import *

CX, CYY = 4.0, 14.0
LAND, WOODS, WATER, LIT, STONE = (0.30, 0.34, 0.20, 1), (0.14, 0.20, 0.13, 1), (0.16, 0.24, 0.32, 1), (1.0, 0.78, 0.36, 1), (0.50, 0.46, 0.40, 1)
# where things happened: x, y, size, kind
PLACES = [(-9, 6, 1.5, "village"), (-17, 17, 1.8, "castle"), (17, 9, 1.4, "harbour"), (15, 24, 1.8, "castle"), (-6, 29, 1.6, "village"), (-24, 31, 1.7, "works"), (6, 37, 1.9, "tents"), (26, 34, 1.7, "village"), (-14, 43, 2.0, "castle"), (17, 47, 1.8, "works"), (-33, 12, 1.5, "tents"), (32, 16, 1.6, "village"), (-34, 46, 2.0, "village"), (36, 50, 2.0, "castle"), (0, 55, 2.2, "village"), (-20, 60, 2.2, "works"), (22, 63, 2.3, "village"), (-13, -6, 1.3, "village"), (11, -4, 1.3, "tents"), (-27, -3, 1.4, "castle"), (26, 0, 1.4, "village"), (-44, 28, 2.0, "village"), (45, 32, 2.0, "tents"), (-3, -13, 1.2, "village")]


def river(x, y):
    """how far inside the water: positive is water"""
    a = 2.2 + .5 * math.sin(x * .13) - abs(y - (8.3 + 2.0 * math.sin(x * .10 + .8) - .10 * x + (.055 * (x - 4) ** 2 * .0)))          # the great river, in front of the city
    b = 1.1 - abs(x - (10.6 + 2.6 * math.sin(y * .11) + .10 * (y - 14))) if y > 7 else -9                                          # its branch, up the east side
    c = 1.3 - abs(y - (33 + 5 * math.sin(x * .09) + .12 * x)); d = .9 - abs(x + 13 + 4.0 * math.sin(y * .13)) if 9 < y < 40 else -9; e = (y - (74 + 4 * math.sin(x * .08))) if x > -10 else -9
    f = 1.0 - abs(y - (51 + 3 * math.sin(x * .13 + 2) - .1 * x))
    return max(a, b, c, d, f, e * .3)


def height(x, y):
    w = river(x, y); r = math.hypot(x - CX, y - CYY); hill = .55 * math.sin(x * .21 + 1) * math.sin(y * .17) + .30 * math.sin(x * .47 + y * .31) + .45
    hill += max(0, y - 62) * .16 + max(0, abs(x) - 42) * .10; hill *= min(1, max(0, (r - 4.6) / 5)) * min(1, max(0, -w) / 2.2)
    return -.16 if w > 0 else max(0.0, .05 + hill)


def tint(x, y, z, i, j):
    if z < -.10: return shade(WATER, .92 + .10 * math.sin(x * .9 + y * 1.7))
    if z < .02: return (0.42, 0.40, 0.30, 1)
    u, v = x * .92 + y * .39, -x * .39 + y * .92; k = math.sin(math.floor(u / 1.9) * 12.9898 + math.floor(v / 1.3) * 78.233) * 43758.5; k -= math.floor(k)
    if math.sin(x * .33 + 2) * math.sin(y * .29) > .25: return shade(WOODS, .85 + .4 * k)
    return shade((LAND, (0.38, 0.38, 0.22, 1), (0.24, 0.32, 0.20, 1), (0.42, 0.36, 0.22, 1))[int(k * 4)], .92 + .1 * math.sin(k * 40))


def house(b, x, y, z, w, d, h, yaw, rnd, wall=None, roof=None):
    wall = wall or shade((0.60, 0.52, 0.42, 1), rnd.uniform(.7, 1.1)); b.box(x, y, z - .05, w, d, h + .05, wall, yaw=yaw); b.roof(x, y, z + h, w * 1.08, d * 1.14, d * .62, roof or shade((0.36, 0.22, 0.17, 1), rnd.uniform(.75, 1.2)), yaw=yaw)
    if rnd.random() < .7:
        c, s = math.cos(yaw), math.sin(yaw)
        for u in (-.25, .22): X, Y = x + c * u * w + s * d * .52, y + s * u * w - c * d * .52; b.box(X, Y, z + h * .35, .035, .012, .05, LIT, yaw=yaw)


def city():
    """the old city: a square with a stake in it, rings of steep roofs, a great church, a wall with towers, a bridge"""
    rnd = random.Random(4); b = Batch("City_all"); L = Batch("City_lights"); cob = (0.56, 0.48, 0.38, 1)
    b.cone(CX, CYY, .03, 5.15, .04, shade(cob, .75), 48, r1=5.15); b.cone(CX, CYY, .05, 1.28, .035, (0.86, 0.68, 0.42, 1), 32, r1=1.26)
    gates = (-1.62, .15, 1.75, 3.4)
    for ring, (r, n) in enumerate(((1.52, 26), (1.95, 32), (2.5, 40), (3.0, 48), (3.55, 54), (4.05, 60), (4.5, 62))):
        for i in range(n):
            a = math.tau * (i + .5 * (ring % 2)) / n
            if min(abs((a - g + math.pi) % math.tau - math.pi) for g in gates) * r < .13: continue
            if ring < 4 and abs((a - 1.05 + math.pi) % math.tau - math.pi) * r < .62 and r < 3.2: continue     # the church's ground
            q = r + rnd.uniform(-.05, .05); house(b, CX + math.cos(a) * q, CYY + math.sin(a) * q, .07, math.tau * r / n * rnd.uniform(.82, .98), rnd.uniform(.20, .28), rnd.uniform(.16, .34), a + math.pi / 2, rnd)
    for i in range(48):                                      # the wall and its towers
        a = math.tau * i / 48; g = min(abs((a - k + math.pi) % math.tau - math.pi) for k in gates)
        if g > .05: b.box(CX + math.cos(a) * 5.0, CYY + math.sin(a) * 5.0, 0, .67, .10, .30, STONE, yaw=a + math.pi / 2); [b.box(CX + math.cos(a + k * .035) * 5.04, CYY + math.sin(a + k * .035) * 5.04, .30, .07, .05, .05, STONE, yaw=a + math.pi / 2) for k in (-1.3, 0, 1.3)]
        if i % 6 == 0: a += .065; b.cone(CX + math.cos(a) * 5.0, CYY + math.sin(a) * 5.0, 0, .17, .52, STONE, 10, r1=.16); b.cone(CX + math.cos(a) * 5.0, CYY + math.sin(a) * 5.0, .52, .21, .26, (0.30, 0.20, 0.18, 1), 10)
    for g in gates:
        for k in (-1, 1): X, Y = CX + math.cos(g + k * .04) * 5.0, CYY + math.sin(g + k * .04) * 5.0; b.box(X, Y, 0, .14, .22, .62, STONE, yaw=g); b.cone(X, Y, .62, .14, .20, (0.30, 0.20, 0.18, 1), 4, yaw=g + .78)
        for q in range(26): r = 1.35 + .145 * q; b.box(CX + math.cos(g) * r, CYY + math.sin(g) * r, .07, .13, .17, .012, cob, yaw=g)
    # the great church on the square's north-east side
    ca, sa = math.cos(1.05), math.sin(1.05); K = lambda u, v: (CX + ca * u - sa * v, CYY + sa * u + ca * v); S = (0.58, 0.54, 0.47, 1); T = (0.26, 0.26, 0.30, 1)
    b.box(*K(2.35, 0), .05, 1.35, .42, .62, S, yaw=1.05); b.roof(*K(2.35, 0), .67, 1.38, .48, .40, T, yaw=1.05); b.box(*K(2.55, 0), .05, .34, .95, .60, S, yaw=1.05); b.roof(*K(2.55, 0), .65, .98, .38, .34, T, yaw=1.05 + math.pi / 2); b.cone(*K(3.02, 0), .05, .24, .55, S, 8, r1=.24); b.cone(*K(3.02, 0), .60, .27, .30, T, 8)
    for k in (-1, 1): b.box(*K(1.62, k * .19), .05, .20, .20, 1.15, S, yaw=1.05); b.cone(*K(1.62, k * .19), 1.20, .15, .62, T, 8)
    L.cone(*K(1.51, 0), .55, .09, .02, LIT, 12, r1=.09); [L.box(*K(1.95 + .2 * i, -.215), .28, .06, .012, .22, LIT, yaw=1.05) for i in range(5)]; [b.box(*K(1.85 + .22 * i, k * .27), .05, .05, .12, .45, S, yaw=1.05) for i in range(6) for k in (-1, 1)]
    # the stake on its woodpile, and the lamps and fires round the square
    b.cone(CX, CYY, .08, .19, .07, (0.36, 0.24, 0.15, 1), 10, r1=.13); [b.box(CX + math.cos(i * .7) * .09, CYY + math.sin(i * .7) * .09, .13, .20, .022, .022, (0.42, 0.28, 0.17, 1), yaw=i * .7, pitch=.2) for i in range(9)]; b.box(CX, CYY, .10, .022, .022, .24, (0.26, 0.17, 0.11, 1)); L.cone(CX - .13, CYY - .10, .10, .05, .10, (1, .55, .16, 1), 6)
    for i in range(18): a = i * math.tau / 18; X, Y = CX + math.cos(a) * 1.16, CYY + math.sin(a) * 1.16; b.box(X, Y, .08, .014, .014, .12, BLACK); L.box(X, Y, .20, .035, .035, .04, LIT)
    for i in range(9): a = 3.7 + .11 * i; b.box(CX + math.cos(a) * .92, CYY + math.sin(a) * .92, .08, .10, .06, .06, SPINES[i], yaw=a); b.roof(CX + math.cos(a) * .92, CYY + math.sin(a) * .92, .15, .12, .09, .03, shade(SPINES[i], 1.3), yaw=a)
    b.cone(CX - .75, CYY + .45, .08, .09, .05, STONE, 10, r1=.09); b.cone(CX - .75, CYY + .45, .13, .02, .09, STONE, 6)
    # the bridge south over the river, its piers in the water
    gx, gy = CX + math.cos(gates[0]) * 5.0, CYY + math.sin(gates[0]) * 5.0; hx, hy = gx - .3, 4.9; n = 14; yw = math.atan2(hy - gy, hx - gx)
    for i in range(n): t = (i + .5) / n; X, Y = gx + (hx - gx) * t, gy + (hy - gy) * t; b.box(X, Y, .02 + .10 * math.sin(math.pi * t), .34, .24, .07, STONE, yaw=yw); [b.box(X + math.sin(yw) * k * .11, Y - math.cos(yw) * k * .11, .09 + .10 * math.sin(math.pi * t), .34, .025, .06, STONE, yaw=yw) for k in (-1, 1)]; (b.box(X, Y, -.2, .10, .30, .24, STONE, yaw=yw) if i % 2 else None)
    b.done(); L.done()


def places():
    rnd = random.Random(9); b, L = Batch("Places_all"), Batch("Places_lights"); W = (0.62, 0.56, 0.46, 1)
    for p, (x, y, s, kind) in enumerate(PLACES):
        z = height(x, y); n = int(13 * s)
        def spot(r0, r1):
            for _ in range(20):
                a, r = rnd.uniform(0, math.tau), rnd.uniform(r0, r1) * s; X, Y = x + math.cos(a) * r, y + math.sin(a) * r
                if river(X, Y) < -.25: return X, Y, height(X, Y), a
            return x, y, z, 0
        for i in range(12): X, Y, Z, a = spot(.05, .9); L.box(X, Y, Z, .05, .05, .10, LIT)
        L.cone(x, y, z - .02, .34 * s, .05, (0.95, 0.70, 0.34, 1), 14, r1=.33 * s)
        if kind == "castle":
            for i in range(6): a = i * math.tau / 6; b.cone(x + math.cos(a) * .55 * s, y + math.sin(a) * .55 * s, z - .1, .12, .75, STONE, 8, r1=.11); b.cone(x + math.cos(a) * .55 * s, y + math.sin(a) * .55 * s, z + .65, .15, .26, (0.28, 0.20, 0.22, 1), 8); q = a + math.pi / 6; b.box(x + math.cos(q) * .48 * s, y + math.sin(q) * .48 * s, z - .1, .52 * s, .08, .42, STONE, yaw=q + math.pi / 2)
            b.box(x, y, z, .42, .34, .85, W); b.roof(x, y, z + .85, .46, .40, .24, (0.28, 0.20, 0.22, 1)); L.box(x, y - .18, z + .45, .06, .02, .10, LIT)
        elif kind == "works":
            for i in range(3): b.box(x + (i - 1) * .42, y, z, .38, .9, .34, W); b.roof(x + (i - 1) * .42, y, z + .34, .92, .40, .16, (0.30, 0.28, 0.27, 1), yaw=math.pi / 2); L.box(x + (i - 1) * .42, y - .46, z + .10, .22, .02, .14, LIT)
            for i in range(3): b.cone(x - .5 + .5 * i, y + .7, z, .07, 1.15, (0.46, 0.30, 0.24, 1), 8, r1=.05)
        elif kind == "tents":
            for i in range(26): X, Y, Z, a = spot(.3, 1.0); b.cone(X, Y, Z - .02, .12, .17, (0.72, 0.68, 0.58, 1), 4, yaw=a)
            b.box(x, y, z, .012, .012, .8, BLACK); b.box(x + .12, y, z + .62, .24, .012, .15, (0.60, 0.16, 0.14, 1))
        if kind in ("village", "harbour", "castle"):
            for i in range(n): X, Y, Z, a = spot(.45 if kind != "castle" else .8, 1.15); house(b, X, Y, Z, rnd.uniform(.17, .24), .15, rnd.uniform(.11, .17), a + math.pi / 2, rnd)
        if kind == "village": b.box(x, y, z, .16, .16, .62, W); b.cone(x, y, z + .62, .13, .38, (0.28, 0.24, 0.26, 1), 4, yaw=.78); b.box(x + .26, y, z, .40, .22, .26, W); b.roof(x + .26, y, z + .26, .42, .26, .18, (0.28, 0.24, 0.26, 1))
        if kind == "harbour":
            for i in range(5): X = x - 1.2 + .55 * i; b.box(X, y - 1.45, -.18, .09, .30, .08, (0.36, 0.26, 0.18, 1)); b.box(X, y - 1.45, -.10, .012, .012, .34, WOODS); b.box(X, y - 1.45, .0, .16, .012, .20, (0.80, 0.74, 0.62, 1))
    # the spaces of the board: a dotted road from place to place
    order = [(CX, CYY)] + [p[:2] for p in PLACES]; done = [order[0]]
    for q in order[1:]:
        o = min(done, key=lambda d: math.hypot(d[0] - q[0], d[1] - q[1])); done.append(q); D = math.hypot(o[0] - q[0], o[1] - q[1]); n = int(D / .62)
        for i in range(2, n - 1):
            t = i / n; X, Y = o[0] + (q[0] - o[0]) * t + .7 * math.sin(t * math.pi * 2) * (q[1] - o[1]) / D, o[1] + (q[1] - o[1]) * t - .7 * math.sin(t * math.pi * 2) * (q[0] - o[0]) / D
            if math.hypot(X - CX, Y - CYY) < 5.3: continue
            wet = river(X, Y) > -.1; b.cone(X, Y, (.0 if wet else height(X, Y)) - .05, .17, .075, (0.74, 0.64, 0.46, 1) if i % 3 else (0.66, 0.34, 0.24, 1), 12, r1=.165)
            if wet: b.box(X, Y, -.3, .07, .07, .3, STONE)
    b.done(); L.done(); t = Batch("Trees_all"); n = 0
    for i in range(9000):
        x, y = rnd.uniform(-46, 46), rnd.uniform(-22, 70); d = river(x, y); w = math.sin(x * .33 + 2) * math.sin(y * .29)
        if d > -.22 or math.hypot(x - CX, y - CYY) < 5.4 or (w < .22 and not (-.8 < d and rnd.random() < .5) and rnd.random() > .05) or any(math.hypot(x - a, y - b_) < 1.25 * s for a, b_, s, _ in PLACES): continue
        h = rnd.uniform(.16, .34); z = height(x, y); c = shade((0.16, 0.24, 0.14, 1), rnd.uniform(.75, 1.35))
        (t.cone(x, y, z - .02, h * .32, h, c, 5) if rnd.random() < .45 else t.bush(x, y, z - .02, h * .42, h * .9, c, 6)); n += 1
    t.done()


def main():
    clear_scene(); c = .55; X0, X1, YA, YB = -66, 66, -30, 96
    xs = [X0 + c * i for i in range(int((X1 - X0) / c) + 1)]; ys = [YA + c * j for j in range(int((YB - YA) / c) + 1)]
    sheet("Land", [[(x, y, height(x, y)) for x in xs] for y in ys], tint); city(); places()
    for i in range(16): x = -70 + 9.5 * i; make_blob(f"Mountains_{i}", (x, 100 + 9 * math.sin(i * 1.9), -2), 11 + 4 * math.sin(i * 2.3), (0.22, 0.24, 0.30, 1), noise=.18, seed=i, squash=.62)
    out("above_the_record", gamma=.62)


if __name__ == "__main__": main()
