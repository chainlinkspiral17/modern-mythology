"""The tree Iris flies to — vol 5 prologue, draft 1 (2026-12-25).

Reads from vol5_prelude_arcana_ep04_iris_title.json:
  2   "Shapes like spires, rising, pluming smoke."
      "I soar over deserts and mountains."
      "I follow a stream to a river and follow that into the earth."
      "Layers of compaction and compression, the geology of just this one spot is staggering."
      "The deep roots that permeate and hold fast an ancient life form."
      "The tree of life is older than any of its animals or animal minds."
      "I return here to drink of its sap and bud among its leaves."
      "It reaches so high, it reaches so low."
So: desert, mountains, a stream that grows into a river and goes down into a pit in the earth;
over the pit a table of layered rock with one enormous tree on it, its roots coming down the
face of the rock and on into the pit. Laid out after the painting the scene shows
(vol5_prelude_ep04_iris_title.jpg): mountains with snow at the left, the winding river, spires
in the red sand, the tree at the right against the rising sun, the fall into the chasm.
One can stand in the desert, at the pit's edge, under the tree, and at the bottom of the pit.
Blender metres, z up, y north. The table's middle (22, 18), the pit's (15, -13).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props.deep_desert import *

MX, MY, MR, TOP = 22., 18., 19., 13.
CX, CY, CR, DEEP = 15., -13., 11.5, -21.
RIVER = [(-190., 240.), (-150., 190.), (-128., 150.), (-88., 122.), (-78., 92.), (-46., 74.), (-42., 52.), (-20., 40.), (-20., 24.), (-6., 14.), (-8., 2.), (1., -4.), (CX - CR * .86, CY + CR * .52)]
SAND, SAND_DK = (.60, .32, .17, 1), (.46, .23, .13, 1)


def mesa(a): q = MR * (1 + .10 * math.sin(3 * a + 1) + .055 * math.sin(7 * a) + .03 * math.sin(13 * a + 2)); return MX + q * math.cos(a) * 1.10, MY + q * math.sin(a)
def pit(a): q = CR * (1 + .08 * math.sin(3 * a + .5) + .05 * math.sin(8 * a + 1) + .03 * math.sin(15 * a)); return CX + q * math.cos(a), CY + q * math.sin(a)


LINE = bend(RIVER)


def to_river(x, y):
    """how far to the river's middle, and how wide it is there"""
    m, w = 1e9, 3.
    for i in range(len(LINE) - 1):
        a, b = LINE[i], LINE[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0., min(1., ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - a[0] - dx * t, y - a[1] - dy * t)
        if d < m: m, w = d, 1.4 + 2.2 * (i + t) / len(LINE)
    return m, w


def height(x, y):
    r = math.hypot(x, y)
    a = math.atan2(y, x)
    z = .55 * fbm(x * .06, y * .06, 3) + .10 * noise(x * .5, y * .5, 5)
    dune = smooth(-6, -40, x + .4 * y) * smooth(170, 60, r)                                         # long dunes in the west and south-west
    z += dune * 2.6 * ridged(x * .018 + .3 * noise(x * .01, y * .01, 9), y * .034, 11, 2) ** 1.5
    rim = math.hypot(x - CX, y - CY) - CR
    z += .5 * smooth(9, 1, rim)
    skirt = math.hypot((x - MX) / 1.1, y - MY) - MR
    z += 3.4 * smooth(10, -1, skirt) + .5 * noise(x * .4, y * .4, 8) * smooth(10, 0, skirt)          # what has fallen from the table
    d, w = to_river(x, y) if r < 330 else (99., 3.)
    if d < w * 5: z = z * smooth(w * 1.2, w * 5, d) - 1.5 * smooth(w * 1.5, w * .55, d)
    # mountains: high in the north-west and north, a lower range east and south
    far = smooth(130, 270, r)
    if far > 0:
        nw = max(0., math.cos(a - 2.15)) ** 1.3
        z += far * (4 + 118 * nw * ridged(x * .0075, y * .0075, 21) ** 1.25 + 17 * (1 - nw) * ridged(x * .012, y * .012, 31, 3) ** 1.6) * (1 - .25 * smooth(360, 420, r))
        if d < w * 7: z = z * (.15 + .85 * smooth(w * 1.5, w * 7, d))
    return z


def colour(x, y, z, flat):
    r = math.hypot(x, y)
    k = .88 + .24 * noise(x * .22, y * .22, 14) if r < 90 else .92 + .16 * noise(x * .03, y * .03, 14)
    if z > 44 + 18 * noise(x * .03, y * .03, 40) and flat > .45: return shade((.80, .80, .84, 1), k)
    if z > 9 and r > 130: return shade((.36, .30, .32, 1) if flat < .72 else (.44, .35, .32, 1), k)
    d, w = to_river(x, y) if r < 200 else (99, 3)
    if d < w * 1.5: return shade((.34, .22, .15, 1), k)
    if d < w * 2.6: return shade((.40, .36, .20, 1), k)                                              # a green edge along the water
    return shade(SAND if flat > .96 else SAND_DK, k)


def in_pit(x, y, m=.985):
    a = math.atan2(y - CY, x - CX)
    p = pit(a)
    return math.hypot(x - CX, y - CY) < m * math.hypot(p[0] - CX, p[1] - CY)


def in_mesa(x, y, m=.86):
    a = math.atan2((y - MY), (x - MX) / 1.1)
    p = mesa(a)
    return math.hypot(x - MX, y - MY) < m * math.hypot(p[0] - MX, p[1] - MY)


def the_land():
    s = Shape("Desert", 60)
    R = [0.] + [1.2 * 1.052 ** i for i in range(116)]
    R = [r for r in R if r < 420] + [420.]
    polar_ground(s, 0, -4, R[1:], 176, height, colour, hole=lambda x, y: in_pit(x, y) or in_mesa(x, y))
    s.emit()
    # the river: a skin on its bed, ripples along it, and where it goes over
    s = Shape("Water_River", 60)
    v, f, c = [], [], []
    m = 7
    for i, p in enumerate(LINE):
        a, b = LINE[max(i - 1, 0)], LINE[min(i + 1, len(LINE) - 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / q, (b[0] - a[0]) / q
        w = 1.4 + 2.2 * i / len(LINE)
        zz = height(p[0], p[1]) + .85 if i < len(LINE) - 14 else -.62
        for k in range(m + 1): u = (k / m - .5) * 2.7 * w; v.append((p[0] + nx * u, p[1] + ny * u, min(zz, 6.) + .03 * math.sin(i * 1.9 + k * 2.3)))
        if i:
            for k in range(m): f.append([(i - 1) * (m + 1) + k, i * (m + 1) + k, i * (m + 1) + k + 1, (i - 1) * (m + 1) + k + 1]); c.append(shade((.30, .40, .46, 1), .85 + .35 * noise(i * .9, k * .9, 6)))
    s.add(v, f, c, closed=False); s.emit()
    lip = RIVER[-1]
    s = Shape("Waterfall", 50)
    ux, uy = (CX - lip[0]), (CY - lip[1]); q = math.hypot(ux, uy); ux, uy = ux / q, uy / q
    g = random.Random(3)
    for j in range(7):
        w0 = -2.6 + .87 * j
        o = g.uniform(0, .5)
        s.cloth(lambda a, b: (lip[0] - uy * (w0 + (.92 + .3 * b) * (a - .5)) + ux * (-.9 + 4.4 * min(1, b * 1.5) ** .8 + o + .15 * math.sin(a * 9 + j)), lip[1] + ux * (w0 + (.92 + .3 * b) * (a - .5)) + uy * (-.9 + 4.4 * min(1, b * 1.5) ** .8 + o), -.60 - .10 * min(1, b * 8) - (DEEP + 1.6) * -1 * max(0, (b - .12) / .88) ** 1.7), 5, 22, .05, (.74, .80, .84, 1), paint=lambda a, b, j=j: shade((.66, .74, .80, 1), .85 + .4 * noise(a * 7 + j, b * 4, j)))
    s.emit()


def the_pit():
    s = Shape("Pit_Walls", 40)
    cliff(s, pit, DEEP - .4, .15, 150, seed=5, layer=1.5, bite=.9, crack=.45, lean=.10, inward=True, base=4); s.emit()
    s = Shape("Pit_Rim", 40)
    n = 150
    v, f, c = [], [], []
    for i, (k, dz) in enumerate(((1.30, -.6), (1.24, .02), (1.12, .30), (1.03, .32), (1.0, .10), (.985, -1.6), (.99, -4.8))):
        for j in range(n):
            x, y = pit(2 * math.pi * j / n)
            x, y = CX + (x - CX) * k, CY + (y - CY) * k
            d, w = to_river(x, y)
            v.append((x, y, (height(x, y) if k > 1.1 else height(CX + (x - CX) * 1.12 / k, CY + (y - CY) * 1.12 / k)) + dz * smooth(w * .8, w * 2, d) + .20 * noise(x * .8, y * .8, 4) * (k < 1.29)))
        if i:
            for j in range(n): q = (j + 1) % n; f.append([(i - 1) * n + j, (i - 1) * n + q, i * n + q, i * n + j]); c.append(shade((.52, .32, .20, 1), .85 + .3 * noise(j * .5, i, 2)))
    s.add(v, f, c, closed=False); s.emit()
    # its floor: a pool where the water lands, a shelf of gravel and blocks to stand on, the river going off under the rock
    s = Shape("Pit_Floor", 50)
    def fz(x, y):
        d = math.hypot(x - CX + 3.4, y - CY - 2.6)
        return DEEP + 1.15 * smooth(4.2, 8.5, d) + .35 * noise(x * .7, y * .7, 7)
    polar_ground(s, CX, CY, [.6 + .55 * i for i in range(27)], 90, fz, lambda x, y, z, k: shade((.40, .26, .18, 1), .8 + .45 * noise(x * .8, y * .8, 3))); s.emit()
    s = Shape("Water_Pool", 60); s.lathe([(0, DEEP + .42), (3, DEEP + .44), (8.6, DEEP + .42), (8.6, DEEP + .1), (0, DEEP + .1)], (.20, .32, .36, 1), 56, c=(CX - 3.4, CY + 2.6, 0))
    for i in range(5): s.tube([(CX - 6.2 + (1.2 + .8 * i) * math.cos(6.2832 * k / 40), CY + 4.6 + (1.2 + .8 * i) * .9 * math.sin(6.2832 * k / 40), DEEP + .43) for k in range(40)], .035, (.44, .56, .60, 1), 4, loop=True)
    s.emit()
    s = Shape("Pit_Blocks", 38); g = random.Random(8)
    for i in range(34):
        a, r = g.uniform(0, 6.28), g.uniform(4.5, 10.5)
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        if math.hypot(x - CX + 3.4, y - CY - 2.6) < 6.4 and i > 8: continue
        boulder(s, x, y, fz(x, y), g.uniform(.3, 1.3), shade(g.choice(STRATA), .85), seed=i, k=.75)
    s.emit()


def the_table():
    s = Shape("Table_Rock", 40); cliff(s, mesa, -1.5, TOP, 168, seed=11, layer=1.35, bite=1.0, crack=.55, lean=.07, base=1); s.emit()
    s = Shape("Table_Top", 60)
    def tz(x, y):
        d = math.hypot(x - MX, y - MY)
        return TOP + .05 + 1.5 * smooth(13, 2, d) + .35 * noise(x * .35, y * .35, 5) * smooth(MR + 1, MR - 4, d)
    rings = [.6 * 1.16 ** i for i in range(24)]
    v, f, c = [], [], []
    n = 168
    K = [min(1., q / MR) for q in rings if q < MR * .97] + [1.0, 1.035]
    for i, k in enumerate(K):
        for j in range(n):
            x, y = mesa(2 * math.pi * j / n)
            x, y = MX + (x - MX) * k, MY + (y - MY) * k
            v.append((x, y, tz(x, y) - (.55 if k > 1.02 else 0)))
        if i:
            for j in range(n):
                q = (j + 1) % n
                f.append([(i - 1) * n + j, i * n + j, i * n + q, (i - 1) * n + q])
                x, y, _ = v[-n + j]
                c.append(shade((.44, .42, .22, 1) if noise(x * .3, y * .3, 9) > .42 else (.56, .38, .22, 1), .85 + .3 * noise(x * .9, y * .9, 2)))
    f.append(list(range(n))); c.append((.40, .32, .20, 1))
    s.add(v, f, c, closed=False); s.emit()
    return tz


def the_tree(tz):
    s, L = Shape("Tree", 50), Shape("Tree_Leaves", 60)
    z = tz(MX, MY)
    great_tree(s, L, MX, MY, z, h=21., spread=19., r=2.5, seed=6, bark=(.40, .30, .22, 1))
    s.emit(); L.emit()
    s = Shape("Roots", 50); g = random.Random(4); B = (.38, .28, .20, 1)
    for i in range(17):                                              # over the top of the table
        a = 2 * math.pi * i / 17 + g.uniform(-.12, .12)
        if math.sin(a) < -.55: continue
        P = [(MX + 2.4 * math.cos(a), MY + 2.4 * math.sin(a), z + .9)]
        for r in (3.6, 5.2, 7.2, 9.4, 11.8, 14.): a += g.uniform(-.12, .12); x, y = MX + r * math.cos(a), MY + r * math.sin(a); P.append((x, y, tz(x, y) + (.18 if r < 9 else .03)))
        root(s, P, .62, .07, shade(B, g.uniform(.85, 1.15)), seed=i)
        x, y, zz = P[3]; b = a + g.choice((-.45, .45)); root(s, [(x, y, zz), (MX + 9.2 * math.cos(b), MY + 9.2 * math.sin(b), tz(MX + 9.2 * math.cos(b), MY + 9.2 * math.sin(b)) + .06), (MX + 12.5 * math.cos(b + .08), MY + 12.5 * math.sin(b + .08), tz(MX + 12 * math.cos(b), MY + 12 * math.sin(b)) + .02)], .26, .05, shade(B, 1.05), seed=i + 60)
    # down the south face, over the talus, and into the pit
    def edge(a, k=1.): x, y = mesa(a); return MX + (x - MX) * k, MY + (y - MY) * k
    for i in range(15):
        a = -math.pi / 2 - .62 + 1.12 * i / 14 + g.uniform(-.05, .05)
        r0 = g.choice((.62, .46, .36, .30))
        P = [(MX + 2.6 * math.cos(a), MY + 2.6 * math.sin(a), z + .9)] + [(MX + r * math.cos(a), MY + r * math.sin(a), tz(MX + r * math.cos(a), MY + r * math.sin(a)) + .2) for r in (5.5, 9., 13.)]
        x, y = edge(a, .985); P.append((x, y, TOP + .35))
        w = a
        last = None
        for zz in (11.6, 9.8, 7.6, 5.4, 3.6):
            w += g.uniform(-.055, .055)
            x, y = edge(w, 1.03 + .004 * (TOP - zz)); P.append((x, y, zz)); last = (x, y, zz)
            if g.random() < .6:                                       # a side root feels along a soft layer
                q = w + g.choice((-1, 1)) * g.uniform(.08, .20)
                xx, yy = edge(q, 1.03 + .004 * (TOP - zz)); x3, y3 = edge(q * 1.0 + g.uniform(-.05, .05), 1.03 + .004 * (TOP - zz + 2)); root(s, [(x, y, zz), ((x + xx) / 2, (y + yy) / 2, zz - .5), (xx, yy, zz - g.uniform(.8, 2.)), (x3, y3, zz - g.uniform(2.6, 4.2))], r0 * .45, .035, shade(B, g.uniform(.9, 1.2)), seed=i * 9 + int(zz * 10), n=6)
        t = math.atan2(last[1] - CY, last[0] - CX)
        far = math.hypot(last[0] - CX, last[1] - CY)
        for k in (.55, .25): r = CR * 1.12 + (far - CR * 1.12) * k; x, y = CX + r * math.cos(t), CY + r * math.sin(t); P.append((x, y, height(x, y) + .22))
        x, y = pit(t); x, y = CX + (x - CX) * 1.02, CY + (y - CY) * 1.02; P.append((x, y, height(CX + (x - CX) * 1.12, CY + (y - CY) * 1.12) + .52))
        D = g.uniform(-19, -7)
        for zz in [(-1.2 + (D + 1.2) * e) for e in (0., .25, .5, .75, 1.)]: t += g.uniform(-.05, .05); x, y = pit(t); k = .93 - .009 * abs(zz); P.append((CX + (x - CX) * k, CY + (y - CY) * k, zz))
        root(s, P, r0 * 1.25, .06, shade(B, g.uniform(.85, 1.15)), seed=i + 30, n=9)
        for e in (-3, -2): p = P[e]; b = t + g.uniform(-.25, .25); xx, yy = pit(b); root(s, [p, (CX + (xx - CX) * .90, CY + (yy - CY) * .90, p[2] - 1.6), (CX + (xx - CX) * .86, CY + (yy - CY) * .86, max(DEEP + .6, p[2] - g.uniform(3, 5)))], r0 * .35, .03, shade(B, 1.1), seed=i * 7 + e, n=6)
    s.emit()


def what_stands_about(tz):
    g = random.Random(12)
    s = Shape("Spires", 40)
    for i, (x, y, h, r) in enumerate(((-34, 4, 11, 1.7), (-38, 7, 8, 1.5), (-31, 8, 6.5, 1.2), (-36.5, 1.5, 5, 1.1), (-29, 3, 3.4, .9), (-62, 30, 14, 2.4), (-67, 36, 10, 2.0), (-57, 38, 8, 1.8), (-13, 58, 9, 1.8), (-9, 62, 13, 2.2), (-5, 57, 6, 1.4), (-15, -14, 4.6, .95), (-17.5, -12, 2.8, .8), (-13.5, -11.5, 2.0, .6), (58, -30, 9, 1.9), (63, -26, 6, 1.5))): spire(s, x, y, height(x, y), h, r, seed=i + 3)
    s.emit()
    s = Shape("Rocks", 38)
    for i in range(170):
        a = g.uniform(0, 6.28)
        if i < 50: p = mesa(a); k = g.uniform(1.06, 1.42); x, y = MX + (p[0] - MX) * k, MY + (p[1] - MY) * k; r = g.uniform(.25, 1.5) * (1.5 - k + .3)
        else: q = 6 + 44 * g.random() ** .8; x, y = q * math.cos(a), q * math.sin(a) - 6; r = .10 + .6 * g.random() ** 2.2
        if in_pit(x, y, 1.15) or in_mesa(x, y, 1.03) or to_river(x, y)[0] < 2.2: continue
        boulder(s, x, y, height(x, y), r, shade(g.choice(STRATA), .95), seed=i + 5)
    s.emit()
    s, t = Shape("Brush", 60), Shape("Grass", 60)
    for i in range(330):
        a, q = g.uniform(0, 6.28), 3 + 52 * g.random() ** .75
        x, y = q * math.cos(a), q * math.sin(a) - 8
        d, w = to_river(x, y)
        if in_pit(x, y, 1.12) or in_mesa(x, y, 1.05) or d < w * 1.3: continue
        if d < w * 3.2: dry_grass(t, x, y, height(x, y), g.uniform(.4, .9), (.44, .46, .24, 1), 14, seed=i)
        elif g.random() < .42: sage(s, x, y, height(x, y), g.uniform(.25, .55), seed=i, n=12)
        else: dry_grass(t, x, y, height(x, y), g.uniform(.2, .45), seed=i, n=9)
    for i in range(60):
        a, q = g.uniform(0, 6.28), g.uniform(4.5, 16.5)
        x, y = MX + q * math.cos(a), MY + q * math.sin(a)
        dry_grass(t, x, y, tz(x, y), g.uniform(.25, .55), (.58, .54, .28, 1) if i % 3 else (.42, .46, .22, 1), 11, seed=i + 300)
    s.emit(); t.emit()


def main():
    clear_scene(); the_land(); the_pit(); tz = the_table(); the_tree(tz); what_stands_about(tz)
    out("dream_tree", gamma=.60)


if __name__ == "__main__": main()
