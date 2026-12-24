"""The deep end — vol 1 ch 13, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol1_ch13_deep_end.json:
  node 9  "The MUSIC aisle doesn't end. It slopes and curves downward and turns
          into concrete, smooth and pale, an empty swimming pool so big the far
          wall is out of sight, painted at the bottom with a faded blue that used
          to be water."
  node 10 "The coping is lined with kids sitting in a row with their boards across
          their knees, waiting to drop in."
  node 23 "Further down the coping there's a different crowd: boys in corpse paint
          … sitting around a record player that plays the riff backward."
  node 34 "He carves the wall, rides it up, turns high off the far side"
and vol1_ch11_drugstore.json (nodes at the rear of the store): "there are three
aisles. The hanging signs over them read, in the same corporate font as COUGH &
COLD: HISTORY. MUSIC. ART."
The look follows the painting the scene shows (vol1_deep_end_pool.jpg): a tiled
band under a rounded coping, record bins and tall windows behind it, a city at
low sun outside. The kids and the boys are not built; the record player is.

The pool is a bowl 116 m across; its near rim passes (0, 0) and curves away to
the north on both sides. Deck z 0, floor -4.3 falling to -6.2. The aisle comes
in from the south (x -1.7..1.7) and rolls over the rim. The far wall is NOT
built: the floor runs out past the edge of sight.
NEXT (draft 2): the pool with water in it (node 58); the store end of the aisle.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_soft_box, make_tube, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import *

PALE, BLUE, TILE, COPE = (0.74, 0.72, 0.68, 1), (0.16, 0.30, 0.44, 1), (0.14, 0.32, 0.46, 1), (0.82, 0.78, 0.72, 1)
WOOD, WOOD_DK, METAL, FLOOR = (0.42, 0.30, 0.21, 1), (0.24, 0.17, 0.13, 1), (0.30, 0.31, 0.33, 1), (0.60, 0.57, 0.51, 1)
R, CY = 58.0, 58.0            # the rim's circle; its centre is north of the aisle


def P(a, d, z=0.0):
    """a: angle along the rim (0 = the aisle, + east); d: metres out from the rim (- = into the pool)"""
    r = R + d; return (math.sin(a) * r, CY - math.cos(a) * r, z)


def profile(d):
    """the wall: how deep the pool is, d metres in from the rim"""
    if d <= 0: return 0.0
    r = 3.3
    if d < r: return -1.0 - math.sqrt(max(0.0, r * r - (r - d) ** 2))
    return -4.3 - min(1.9, (d - r) * .05)


def pool():
    rnd = random.Random(3); ds = [0.02, .10, .28, .55, .9, 1.35, 1.9, 2.55, 3.3, 4.5, 6, 8, 11, 15, 20, 26, 33, 41, 50, 58.0 - .5]; n = 132; A = 1.25
    rows = [[P(-A + 2 * A * j / n, 0.0, z) for j in range(n + 1)] for z in (0.0, -.30, -.42, -1.0)] + [[P(-A + 2 * A * j / n, -d, profile(d)) for j in range(n + 1)] for d in ds[1:]]
    def paint(x, y, z, i, j):
        k = .96 + .06 * math.sin(j * 1.7) * math.sin(i * 2.1 + j * .3)
        if i == 1: return shade(TILE, .85 + .4 * ((j * 7) % 3) / 2)
        if z > -3.55: return shade(PALE, k * (.92 if (j % 11) == 0 else 1.0))
        return shade((0.40, 0.45, 0.48, 1) if math.sin(j * 2.3 + i * 1.7) > .90 else BLUE, k)
    sheet("Pool_Shell", rows, paint)
    m = n * 2
    for j in range(m):                                      # the coping, stone by stone
        a, b = -A + 2 * A * j / m, -A + 2 * A * (j + 1) / m - .0008
        if abs((a + b) / 2) < 1.75 / R: continue            # the aisle rolls over here
        loft(f"Coping_Stock_{j}", [[P(q, d, z) for d, z in ((-.10, -.10), (-.13, -.02), (-.08, .05), (.04, .08), (.34, .06), (.34, -.04), (.0, -.12))] for q in (a, b)], shade(COPE, .95 + .07 * (j % 3) / 2))
    # the deck round it, wide enough to sit and stand on
    for j in range(n):
        a, b = -A + 2 * A * j / n, -A + 2 * A * (j + 1) / n; e = 2.5 if abs((a + b) / 2) < 1.6 / R else .02; loft(f"Deck_Stock_{j}", [[P(q, e, -.30), P(q, e, 0), P(q, 22, 0), P(q, 22, -.30)] for q in (a, b)], shade(FLOOR, .96 + .05 * (j % 2)))
    # the roll-in: the aisle's own lino bending over the rim and turning into concrete
    lip = [(2.6, 0.022), (1.4, .022), (.7, .0), (.2, -.10), (-.18, -.36), (-.5, -.86), (-.8, -1.5), (-1.25, -2.35), (-1.9, -3.05), (-2.7, -3.75), (-3.5, -4.18), (-4.4, -4.42)]
    rows = [[P(x / R, d, z + .05) for x in (-1.75, -1.72, -.86, 0, .86, 1.72, 1.75)] for d, z in lip]; rows = [[(p[0], p[1], min(p[2] - .06, profile(-d) - .15) if k in (0, 6) else p[2]) for k, p in enumerate(r)] for r, (d, z) in zip(rows, lip)]
    sheet("Aisle_Rollover", rows, lambda x, y, z, i, j: shade((0.62, 0.57, 0.50, 1), (.95, 1.06)[(i + j) % 2]) if i < 4 else shade(PALE, 1.04) if i < 9 else BLUE)
    for i, (a, d, L, y) in enumerate(((.05, -9, 1.1, .3), (-.09, -7, .8, 1.2), (.13, -13, 1.4, 2.0), (-.02, -16, .9, .7))): p = P(a, d, profile(-d)); make_rot_box(f"Pool_Leaves_{i}", (p[0], p[1], p[2] + .02), (L, .5, .05), (0.45, 0.36, 0.24, 1), yaw=y)
    p = P(.02, -24, profile(24)); make_cyl("Pool_Drain", (p[0], p[1], p[2] + .03), .5, .06, METAL, segments=20); make_cyl("Pool_Drain_Grate", (p[0], p[1], p[2] + .07), .38, .02, BLACK, segments=20)


def records(b, a, d0, d1, z, seed):
    """a row of sleeves standing in a bin, from d0 to d1 across the rim direction"""
    rnd = random.Random(seed); d = d0
    while d < d1: p = P(a, d, z); b.box(*p, .31, .022, .31 * rnd.uniform(.92, 1.04), SPINES[rnd.randrange(len(SPINES))], yaw=a, pitch=rnd.uniform(-.16, -.05)); d += .034


def bin_unit(name, b, a, d, seed, L=2.4, double=True):
    """a record bin: a plinth, a slanted trough, five crates of sleeves; long side along the rim"""
    n = 6
    for dd in ((0,) if not double else (-.43, .43)):
        p = P(a, d + dd, 0); make_rot_box(f"{name}_{dd:+.1f}_Base", (p[0], p[1], .33), (L, .62, .66), WOOD_DK, yaw=a); make_rot_box(f"{name}_{dd:+.1f}_Tray", (p[0], p[1], .72), (L + .04, .74, .10), WOOD, yaw=a)
        for k in (-1, 1): q = P(a, d + dd + k * .36, 0); make_rot_box(f"{name}_{dd:+.1f}_Lip{k:+d}", (q[0], q[1], .84), (L + .04, .03, .20), WOOD, yaw=a)
        for i in range(n + 1): u = -L / 2 + L * i / n; make_rot_box(f"{name}_{dd:+.1f}_Div{i}", (p[0] + math.cos(a) * u, p[1] + math.sin(a) * u, .88), (.025, .70, .26), WOOD, yaw=a)
        for i in range(n): u = (-L / 2 + L * (i + .5) / n) / (R + d); records(b, a + u, d + dd - .30, d + dd + .30, .77, seed * 10 + i)


def store():
    b = Batch("Records_Stock_all"); k = 0; col = (0.40, 0.31, 0.24, 1)
    for a in [s * (.066 + .058 * i) for i in range(12) for s in (-1, 1)]:                 # bins behind the coping, two deep
        for j, d in enumerate((3.4, 6.6)):
            if abs(abs(a) - .24) < .02 and j == 0 and a > 0: continue                      # the boys' place: open deck by the coping
            bin_unit(f"Bin_{k}", b, a, d, k); k += 1
    for y in (0, 1, 2, 3):                                   # the aisle's own shelves, a passage 3.4 m wide coming in from the south
        for s in (-1, 1):
            x0, x1 = (1.75, 2.35) if s > 0 else (-2.35, -1.75); y1 = -9.2 - 2.5 * y; bx(f"Aisle_Rack_{s:+d}{y}_Back", s * 2.02, s * 2.08, y1 - 2.4, y1, 0, 2.15, METAL)
            for z in (.10, .55, 1.0, 1.45, 1.90): bx(f"Aisle_Rack_{s:+d}{y}_Shelf{z}", x0, x1, y1 - 2.4, y1, z, z + .035, (.72, .72, .70, 1)); [b.box(s * q, y1 - .2 - .335 * i, z + .035, .03 if i % 3 else .10, .31, .31, SPINES[(i * 3 + y + int(z * 10)) % 10]) for i in range(7) for q in (1.86, 2.24)]
            for q in (0, 2.4): bx(f"Aisle_Rack_{s:+d}{y}_End{q}", x0, x1, y1 - q - .03, y1 - q + .03, 0, 2.15, METAL)
    b.done()
    bx("Aisle_Lino", -1.75, 1.75, -22, -2.4, 0, .02, (0.76, 0.72, 0.64, 1))
    for i in range(33):
        for j in range(6):
            if (i + j) % 2: bx(f"Aisle_Tile_Stock_{i}_{j}", -1.75 + .583 * j, -1.75 + .583 * (j + 1), -21.8 + .583 * i, -21.8 + .583 * (i + 1), .02, .024, (0.62, 0.57, 0.50, 1))
    # the hanging sign (its word is left to the game), the ceiling with its tubes over the store only
    bx("AisleSign_Board", -1.05, 1.05, -8.24, -8.16, 2.95, 3.45, (0.20, 0.34, 0.52, 1)); [bx(f"AisleSign_Face_{k}", -.95, .95, y0, y1, 3.05, 3.35, (.92, .92, .88, 1)) for k, (y0, y1) in enumerate(((-8.265, -8.24), (-8.16, -8.135)))]; [rod(f"AisleSign_Rod_{x}", (x, -8.2, 3.45), (x, -8.2, 4.2), .012, METAL) for x in (-.8, .8)]
    n = 60; A = 1.2
    for j in range(n):
        a, c = -A + 2 * A * j / n, -A + 2 * A * (j + 1) / n; loft(f"Store_Ceiling_Stock_{j}", [[P(q, 1.0, 4.2), P(q, 1.0, 4.5), P(q, 21, 4.5), P(q, 21, 4.2)] for q in (a, c)], (0.66, 0.64, 0.60, 1)); loft(f"Store_Fascia_Stock_{j}", [[P(q, .85, 3.95), P(q, .85, 4.62), P(q, 1.05, 4.62), P(q, 1.05, 3.95)] for q in (a, c)], shade(METAL, .9))
        if j % 2 == 0:
            for d in (3.4, 6.6, 9.8): p = P((a + c) / 2, d, 4.14); make_rot_box(f"Tube_{j}_{d}", p, (1.9, .16, .08), (1, .96, .86, 1), yaw=(a + c) / 2)
    # columns on the deck, the window wall behind, posters and shelves on it
    for i in range(-8, 9):
        a = i * .145 + .0725; p = P(a, 1.9, 2.1); make_rot_box(f"Column_{i}", p, (.42, .42, 4.2), (0.56, 0.52, 0.47, 1), yaw=a)
    bays = 44
    for j in range(bays):
        a = -A + 2 * A * (j + .5) / bays; w = 2 * A * (R + 9.6) / bays
        if abs(a) < .072: 
            continue
        q = P(a, 9.7, 0); solid = j % 4 == 1; Q = lambda nm, z0, z1, ww, t, c, u=0.0, off=0.0: make_rot_box(f"Front_{j}_{nm}", (P(a, 9.7 + off)[0] + math.cos(a) * u, P(a, 9.7 + off)[1] + math.sin(a) * u, (z0 + z1) / 2), (ww, t, z1 - z0), c, yaw=a)
        if solid:
            Q("Wall", 0, 4.2, w + .02, .25, (0.34, 0.28, 0.24, 1)); [Q(f"Poster{e}", 1.9, 2.9, .72, .03, SPINES[(j + e) % 10], u=(-.85, .0, .85)[e], off=-.14) for e in range(3)]; [Q(f"Shelf{e}", z, z + .04, w - .3, .26, WOOD, off=-.24) for e, z in enumerate((.5, .95, 1.4))]
        else:
            Q("Sill", 0, .55, w + .02, .25, (0.44, 0.38, 0.32, 1)); Q("Head", 3.9, 4.2, w + .02, .25, METAL); Q("Mull", .55, 3.9, .12, .16, METAL, u=-w / 2); Q("MullMid", .55, 3.9, .07, .12, METAL); Q("Bar", 2.55, 2.62, w, .10, METAL); Q("Glass", .55, 3.9, w - .1, .02, GLASS)
    for s in (-1, 1): bx(f"Aisle_Wall_{s:+d}", s * 2.45, s * 2.65, -22, -9.6, 0, 4.2, (0.60, 0.56, 0.50, 1))
    bx("Aisle_Ceiling", -2.65, 2.65, -22, -9.5, 4.2, 4.4, (0.66, 0.64, 0.60, 1)); bx("Aisle_End", -2.65, 2.65, -22.3, -22, 0, 4.2, (0.52, 0.48, 0.44, 1)); [bx(f"Aisle_Tube_{i}", -.75, .75, -20 + 3.4 * i, -19.84 + 3.4 * i, 4.10, 4.2, (1, .97, .88, 1)) for i in range(4)]


def things():
    # the boys' record player on the deck, further down the coping, with its crates and sleeves
    a = .235; p = P(a, 1.0, 0); C = lambda u, d: (P(a, 1.0 + d)[0] + math.cos(a) * u, P(a, 1.0 + d)[1] + math.sin(a) * u)
    c = C(0, .35); make_rot_box("RecordPlayer_Crate", (*c, .20), (.62, .46, .40), WOOD, yaw=a); [make_rot_box(f"RecordPlayer_Slat_{k}", (C(0, .35 - .245)[0], C(0, .35 - .245)[1], .10 + .12 * k), (.60, .02, .07), shade(WOOD, 1.2), yaw=a) for k in range(3)]
    make_rot_box("RecordPlayer_Case", (*c, .46), (.50, .40, .12), (0.16, 0.15, 0.16, 1), yaw=a); make_cyl("RecordPlayer_Platter", (*C(-.05, .35), .54), .155, .03, (0.05, 0.05, 0.06, 1), segments=24); make_cyl("RecordPlayer_Label", (*C(-.05, .35), .558), .05, .008, (0.70, 0.60, 0.40, 1), segments=16)
    q0, q1 = C(.19, .47), C(.05, .30); rod("RecordPlayer_Arm", (*q0, .59), (*q1, .575), .010, STEEL); make_cyl("RecordPlayer_ArmPost", (*q0, .555), .025, .07, STEEL, segments=10); l = C(0, .60); make_rot_box("RecordPlayer_Lid", (*l, .68), (.50, .10, .36), (0.20, 0.19, 0.20, 1), yaw=a, roll=-.25)
    for i, (u, d, y) in enumerate(((.8, .25, .3), (.95, .5, 1.1), (-.85, .6, -.4), (-1.0, .3, .2))): make_rot_box(f"Sleeve_{i}", (*C(u, d), .012 + .008 * (i % 2)), (.31, .31, .016), SPINES[i * 2], yaw=a + y)
    m = C(-1.55, .75); make_rot_box("MilkCrate", (*m, .17), (.38, .38, .34), (0.18, 0.20, 0.22, 1), yaw=a + .2); [make_rot_box(f"MilkCrate_Lp_{i}", (m[0] + math.cos(a + .2) * (-.13 + .035 * i), m[1] + math.sin(a + .2) * (-.13 + .035 * i), .27), (.018, .31, .31), SPINES[i % 10], yaw=a + .2) for i in range(8)]
    # a city beyond the store's windows, the low sun behind it
    for i in range(46):
        a = -1.25 + 2.5 * i / 45; r = random.Random(i); h = r.uniform(8, 30); p = P(a, 58 + r.uniform(0, 26), 0); make_rot_box(f"City_{i}", (p[0], p[1], h / 2 - 6), (r.uniform(5, 9), 7, h), shade((0.52, 0.42, 0.42, 1), r.uniform(.8, 1.15)), yaw=a)
    for i in range(24): a = -1.2 + 2.4 * i / 23; p = P(a, 32, -.55); make_rot_box(f"Street_{i}", p, (10.5, 44, .3), (0.42, 0.40, 0.40, 1), yaw=a)


def main():
    clear_scene(); pool(); store(); things(); out("deep_end_pool", gamma=.6)


if __name__ == "__main__": main()
