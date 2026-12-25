"""Larkspur Drive, the front yard and the one tree — vol 8, chapters 21 to 28, draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch21_one_tree 10, 11  "around the trunk of the live oak in the front yard, slowly, in
                             the dust where the St. Augustine had died"; "a perfect brown
                             circle three inches deep, like the tree was standing in the
                             middle of a record"; the low branches
  same 7                     the front step "in the strip of shade the porch roof made"
  same 18-20                 "the only tree on the street"; "all the same house, one story,
                             brick on the front and siding on the sides, with a carport and
                             a window unit … and a chain-link fence"
  same 52                    the van "white, a Ford, with MOREAU HEATING & AIR painted on
                             the side in blue letters"
  same 159, 160              the feeder road and the freeway's overpass at the end of the
                             street; vol8_ch21_one_tree_b 5 Esther's window; 47 "the bike
                             leaned against the only tree with its wheel in the ring"
  vol8_ch22_freon 37         "built it up on blocks himself, a foot higher than code"
  vol8_ch27_visits_b 67      the roots "had pushed the sidewalk up in a long slow wave"
  vol8_ch28_niece_b 15, 31   the top step, the rail
Laid out after vol8_larkspur_front_yard.jpg: the oak left of centre, the brick front with
its window, the door, the carport on the right. The painting gives the tree a brick-edged
bed of bark in green grass and lays the storm's limbs on the van; the text has a worn ring in
dust, and the limbs are down only on the mornings after the storm, so the set stands whole.
The house matches build_moreau_kitchen.py: same front room, same doors, x east, y north, but
the ground here is z 0 and its floor z .45.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
_L = os.path.dirname(os.path.abspath(__file__))
if _L not in sys.path: sys.path.insert(0, _L)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_blob, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, pole_line, chain_link, street_lamp, car, sheet
from _props.stage_kit_c8 import *
from build_moreau_kitchen import bicycle

BRICK, SIDE, TRIM, ROOF, DUST, CONC = (0.54, 0.33, 0.26, 1), (0.74, 0.70, 0.62, 1), (0.86, 0.84, 0.78, 1), (0.42, 0.40, 0.39, 1), (0.60, 0.50, 0.37, 1), (0.68, 0.65, 0.59, 1)
TX, TY = -2.8, -11.4                                                                       # the oak
FL, FY = .45, -4.6                                                                        # the floor, the front face


def wave(x): return .26 * math.exp(-((x - TX) / 1.9) ** 2)
def land(x, y):
    r = math.hypot(x - TX, y - TY); ring = -.075 * math.exp(-((r - 2.15) / .20) ** 2); hump = .16 * math.exp(-(r / 1.5) ** 2); return ring + hump + .012 * math.sin(x * 1.3) * math.sin(y * 1.1)
def paint(x, y, z):
    r = math.hypot(x - TX, y - TY); q = r + .9 * math.sin(math.atan2(y - TY, x - TX) * 3 + 1) + .5 * math.sin(x * 1.7); k = .95 + .06 * math.sin(x * 4.1) * math.sin(y * 3.7)
    return shade((0.50, 0.40, 0.29, 1), k) if abs(r - 2.15) < .30 else shade(DUST, k) if q < 5.2 else shade((0.60, 0.54, 0.34, 1), k) if math.sin(x * 1.1 + 1.7 * math.sin(y * .9)) > -.2 else shade((0.53, 0.52, 0.31, 1), k)


def oak():
    """a live oak too big to bulldoze: a flared trunk, long low limbs, a wide low crown"""
    B = (0.44, 0.37, 0.30, 1); n = 22; w = lambda k, g: 1 + g * (.10 * math.sin(k * 1.7) + .08 * math.sin(k * 2.9 + 1)); loft("Oak_Trunk", [[(TX + math.cos(math.tau * k / n) * r * w(k, g), TY + math.sin(math.tau * k / n) * r * w(k, g), z) for k in range(n)] for r, z, g in ((1.25, -.05, 2.4), (.92, .22, 1.9), (.72, .70, 1.2), (.64, 1.5, .9), (.68, 2.2, 1.0), (.80, 2.8, 1.4), (.55, 3.3, 1.0))], B)
    for i in range(8): a = i * .785 + .2 * math.sin(i * 2.3); L = 1.55 + .3 * math.sin(i * 1.9); make_tube(f"Oak_Root_{i}", [(TX + math.cos(a) * r, TY + math.sin(a) * r, z) for r, z in ((.70, .40), (1.0, .20), (1.3, .10), (L, .0))], .13, shade(B, .92), segments=7)
    rnd = random.Random(21); leaves = Batch("Oak_Leaves"); tips = []
    for i in range(9):
        a = i * .70 + .15 * math.sin(i * 3); L = 5.2 + 1.3 * math.sin(i * 2.1); up = 1.7 + 1.5 * ((i * 5) % 3) / 2; p = [(TX + math.cos(a) * .3, TY + math.sin(a) * .3, 2.5), (TX + math.cos(a) * L * .30, TY + math.sin(a) * L * .30, 3.35 + up * .28), (TX + math.cos(a + .12) * L * .62, TY + math.sin(a + .12) * L * .62, 3.55 + up * .55), (TX + math.cos(a + .05) * L, TY + math.sin(a + .05) * L, 3.5 + up * .85)]
        loft(f"Oak_Limb_{i}", [[(x + math.cos(math.tau * k / 9) * r * -math.sin(a), y + math.cos(math.tau * k / 9) * r * math.cos(a), z + math.sin(math.tau * k / 9) * r) for k in range(9)] for (x, y, z), r in zip(p, (.36, .28, .19, .07))], shade(B, 1.04)); tips += p[1:]
        for j, (f, s) in enumerate(((.45, 1), (.7, -1), (.85, 1))): q = [p[1][k] + (p[3][k] - p[1][k]) * f for k in range(3)]; e = (q[0] + math.cos(a + s * .9) * 1.9, q[1] + math.sin(a + s * .9) * 1.9, q[2] + .5); make_tube(f"Oak_Branch_{i}{j}", [tuple(q), e], .07, B, segments=6); tips.append(e)
    G = [(0.30, 0.40, 0.20, 1), (0.36, 0.45, 0.22, 1), (0.26, 0.35, 0.19, 1), (0.42, 0.48, 0.24, 1)]
    for k, (x, y, z) in enumerate(tips + [(TX + rnd.uniform(-3.5, 3.5), TY + rnd.uniform(-3.5, 3.5), rnd.uniform(5.2, 7.2)) for _ in range(26)]):
        for j in range(9): a, b = rnd.random() * 6.3, rnd.uniform(-.5, 1.0); R = rnd.uniform(.5, 1.5); leaves.bush(x + math.cos(a) * R, y + math.sin(a) * R, z + b - .25, rnd.uniform(.40, .85), rnd.uniform(.35, .75), shade(G[(k + j) % 4], rnd.uniform(.8, 1.2)), n=6, yaw=a)
    for j in range(34):                                                                   # the low twigs that brushed her hair
        a, R, z = rnd.random() * 6.3, 3.2 + rnd.random() * 2.4, 2.35 + rnd.random() * .7; x, y = TX + math.cos(a) * R, TY + math.sin(a) * R; make_tube(f"Oak_Twig_{j}", [(x - math.cos(a) * .9, y - math.sin(a) * .9, 4.0), (x - math.cos(a) * .25, y - math.sin(a) * .25, z + .75), (x, y, z + .1)], .022, B, segments=5)
        for q in range(9): f = q / 9; leaves.bush(x - math.cos(a) * .35 * f + rnd.uniform(-.22, .22), y - math.sin(a) * .35 * f + rnd.uniform(-.22, .22), z + 1.15 * f, rnd.uniform(.10, .22), rnd.uniform(.10, .22), shade(G[(j + q) % 4], rnd.uniform(.8, 1.15)), n=5, yaw=a + q)
    leaves.done()


def far_house(b, x, y, face, tint, z=0.0):
    """the same house again; face +1 looks south, -1 north"""
    f = -face; b.box(x, y, z, 11.4, 8.8, 2.95, tint); b.box(x, y + f * 4.42, z, 11.4, .10, 2.7, (0.54, 0.35, 0.28, 1)); b.roof(x + 2.2, y, z + 2.9, 17.0, 9.8, 1.7, ROOF)
    for u, w, h0, h1 in ((-3.3, 1.7, 1.15, 2.35), (1.2, 1.9, 1.15, 2.35)): b.box(x + u, y + f * 4.50, z + h0, w, .10, h1 - h0, (0.24, 0.28, 0.32, 1)); b.box(x + u, y + f * 4.49, z + h0 - .1, w + .2, .10, .10, TRIM)
    b.box(x + 3.9, y + f * 4.50, z + .45, .95, .10, 2.05, (0.40, 0.30, 0.24, 1)); b.box(x + 3.9, y + f * 5.1, z, 1.7, 1.1, .42, CONC)
    for u in (6.6, 10.4): b.box(x + u, y + f * 4.4, z, .12, .12, 2.7, TRIM)
    b.box(x + 8.4, y - 2.0, z, 5.0, 14.0, .06, CONC)


def main():
    clear_scene(); rnd = random.Random(22); fxw = 92
    painted_ground("Yard", -13.2, 5.6, -15.9, -4.4, .235, lambda x, y: land(x, y) - .14 * max(0, 1 - (math.hypot(x - TX, y - TY) / 4.4) ** 6), paint, skirt=.3); RR = [.6 + .10 * k for k in range(39)]; sheet("RingDust", [[(TX + math.cos(a) * q, max(-15.93, TY + math.sin(a) * q), land(TX + math.cos(a) * q, TY + math.sin(a) * q) + .012 - (.03 if q > 4.3 else 0)) for a in [math.tau * j / 96 for j in range(97)]] for q in RR], lambda x, y, z, i, j: shade((0.45, 0.35, 0.25, 1) if abs(RR[i] + .05 - 2.15) < .21 else DUST, .97 + .04 * math.sin(j * .7 + i)), flip=True); bx("Block_N", -150, fxw, -17.4, 150, -.5, -.06, (0.54, 0.52, 0.34, 1)); bx("Block_S", -150, fxw, -170, -27.4, -.5, -.06, (0.54, 0.52, 0.34, 1)); bx("YardE", 5.6, 16, -15.9, 14, -.4, -.02, (0.52, 0.50, 0.32, 1)); bx("YardBack", -13.2, 5.6, -4.4, 14, -.4, -.02, (0.54, 0.50, 0.32, 1)); bx("YardW", -30, -13.2, -15.9, 14, -.4, -.02, (0.50, 0.50, 0.32, 1))
    g = Batch("Tufts")
    while len(g.c) < 9000:
        x, y = rnd.uniform(-13, 2.85), rnd.uniform(-15.7, -5.4)
        if math.hypot(x - TX, y - TY) > 4.6 + rnd.random() * 2.5: g.cone(x, y, land(x, y) - .01, .018, rnd.uniform(.04, .11), shade((0.60, 0.56, 0.34, 1), rnd.uniform(.75, 1.2)), n=4)
        else: g.c.append(None); g.f.append(None)
    g.c = [c for c in g.c if c]; g.f = [f for f in g.f if f]; g.done()
    for i in range(120): a, r = rnd.random() * 6.3, rnd.uniform(1.4, 6); x, y = TX + math.cos(a) * r, TY + math.sin(a) * r; make_rot_box(f"DeadLeaf_{i}", (x, y, land(x, y) + .012), (.07, .035, .008), shade((0.52, 0.42, 0.24, 1), rnd.uniform(.7, 1.2)), yaw=a * 3) if y > -15.6 else None
    oak(); placed(lambda: bicycle("Bike", (0.48, 0.17, 0.16, 1), (0.13, 0.13, 0.13, 1)), (TX + 1.12, TY - .72, -.03), yaw=-.95, pitch=-.16, s=1.06)
    # the house: brick front, siding sides, on its blocks
    x0, x1, y1, e = -9.2, 2.7, 4.6, 2.95; w1, w2, dx = -1.2, -6.3, 1.45; holes = [(w1, FL + .75, FL + 2.0, 1.9), (w2, FL + .75, FL + 2.0, 1.7), (dx, FL, FL + 2.05, .95)]
    with plain(): wall("House_S", "S", x0 + .2, x1 - .2, FY + .2, y1, e, BRICK, holes); wall("House_W", "W", x0 + .2, x1 - .2, FY + .2, y1, e, SIDE); wall("House_E", "E", x0 + .2, x1 - .2, FY + .2, y1, e, SIDE, [(.72, FL, FL + 2.05, .92)]); wall("House_N", "N", x0 + .2, x1 - .2, FY, y1 - .2, e, SIDE)
    bricks("House_Bricks", "N", FY, x0, x1, FL - .1, e - .12, BRICK, holes, w=.21, h=.078, d=.016); bx("House_Blocks", x0 + .02, x1 - .02, FY - .03, FY, 0, FL - .10, (0.56, 0.54, 0.50, 1)); [bx(f"House_BlockJoint_{i}", x0 + .4 * i - .006, x0 + .4 * i + .006, FY - .035, FY - .03, .02, FL - .12, (0.40, 0.39, 0.37, 1)) for i in range(1, 30)]
    s = Batch("Siding"); [slab(s, x1, x1 + .022, FY, y1, FL + .19 * k, FL + .19 * k + .175, shade(SIDE, .96 + .05 * (k % 2))) if not (k * .19 < 2.05) else [slab(s, x1, x1 + .022, a, b, FL + .19 * k, FL + .19 * k + .175, shade(SIDE, .96 + .05 * (k % 2))) for a, b in ((FY, .20), (1.24, y1))] for k in range(13)]; [slab(s, x0 - .022, x0, FY, y1, FL + .19 * k, FL + .19 * k + .175, shade(SIDE, .96 + .05 * (k % 2))) for k in range(13)]; s.done()
    GL = (0.30, 0.36, 0.40, .55)
    for i, (c, z0, z1, w) in enumerate(holes[:2]):
        n = f"FrontWin_{i}"; [bx(f"{n}_{k}", *a, FY - .03, FY + .10, *z, TRIM) for k, a, z in (("L", (c - w / 2 - .09, c - w / 2), (z0 - .09, z1 + .09)), ("R", (c + w / 2, c + w / 2 + .09), (z0 - .09, z1 + .09)), ("T", (c - w / 2, c + w / 2), (z1, z1 + .09)), ("B", (c - w / 2, c + w / 2), (z0 - .09, z0)))]; bx(f"{n}_Glass", c - w / 2, c + w / 2, FY + .09, FY + .10, z0, z1, GL); [bx(f"{n}_Mun_{k}", c - w / 2 + w * k / 3 - .015, c - w / 2 + w * k / 3 + .015, FY + .06, FY + .10, z0, z1, TRIM) for k in (1, 2)]; bx(f"{n}_MunH", c - w / 2, c + w / 2, FY + .06, FY + .10, (z0 + z1) / 2 - .015, (z0 + z1) / 2 + .015, TRIM); [bx(f"{n}_Blind_{k}", c - w / 2, c + w / 2, FY + .16, FY + .175, z1 - .06 * (k + 1), z1 - .06 * k - .012, (0.82, 0.80, 0.72, 1)) for k in range(20 if i == 0 else 5)]; bx(f"{n}_Behind", c - w / 2 - .2, c + w / 2 + .2, FY + .7, FY + .72, z0 - .2, z1 + .2, (0.40, 0.36, 0.30, 1)); [bx(f"{n}_Shutter_{k:+d}", c + k * (w / 2 + .30) - .19, c + k * (w / 2 + .30) + .19, FY - .045, FY - .01, z0 - .05, z1 + .05, (0.30, 0.38, 0.34, 1)) for k in (-1, 1)]
    bx("FrontDoor_Leaf", dx - .47, dx + .47, FY + .10, FY + .14, FL, FL + 2.05, (0.46, 0.32, 0.22, 1)); [bx(f"FrontDoor_Screen_{k}", *a, FY + .0, FY + .035, *z, TRIM) for k, a, z in (("L", (dx - .47, dx - .39), (FL, FL + 2.05)), ("R", (dx + .39, dx + .47), (FL, FL + 2.05)), ("M", (dx - .39, dx + .39), (FL + .85, FL + .97)), ("T", (dx - .39, dx + .39), (FL + 1.95, FL + 2.05)), ("B", (dx - .39, dx + .39), (FL, FL + .14)))]; [bx(f"FrontDoor_Case_{k}", *a, FY - .03, FY + .03, *z, TRIM) for k, a, z in (("L", (dx - .57, dx - .475), (FL, FL + 2.14)), ("R", (dx + .475, dx + .57), (FL, FL + 2.14)), ("T", (dx - .475, dx + .475), (FL + 2.05, FL + 2.14)))]; bx("PorchLight", dx + .72, dx + .84, FY - .12, FY, FL + 1.65, FL + 1.88, GLOW)
    # the porch roof, the steps she sat on, the rail
    bx("Porch_Slab", .35, 2.6, FY - 1.25, FY, 0, FL - .02, CONC); bx("Porch_Step1", .75, 2.15, FY - 1.60, FY - 1.25, 0, .29, shade(CONC, 1.05)); bx("Porch_Step2", .75, 2.15, FY - 1.95, FY - 1.60, 0, .145, shade(CONC, 1.05)); loft("Porch_Roof", [[(.1, y, z), (2.9, y, z), (2.9, y, z + .10), (.1, y, z + .10)] for y, z in ((FY - 1.55, 2.62), (FY, 2.86))], ROOF); [bx(f"Porch_Post_{i}", x - .045, x + .045, FY - 1.40, FY - 1.31, FL - .02, 2.64, TRIM) for i, x in enumerate((.45, 2.5))]
    make_tube("Step_Rail", [(2.22, FY - 1.90, 0), (2.22, FY - 1.90, .95), (2.22, FY - 1.28, 1.36), (2.22, FY - .02, 1.36)], .022, IRON, segments=7); [rod(f"Step_RailPost_{i}", (2.22, y, z0), (2.22, y, z1), .014, IRON) for i, (y, z0, z1) in enumerate(((FY - 1.55, .15, 1.18), (FY - 1.28, .43, 1.36), (FY - .65, .43, 1.36)))]
    # the roof over all, and the carport on the east side running back past the kitchen door
    with plain(): loft("House_Roof", [[(x0 - .45, y, z), (x1 + .45, y, z), (x1 + .45, y, z - .12), (x0 - .45, y, z - .12)] if False else [(x0 - .45, y, z - .12), (x1 + .45, y, z - .12), (x1 + .45, y, z), (x0 - .45, y, z)] for y, z in ((FY - .55, 2.92), (0, 4.45), (y1 + .55, 2.92))], ROOF)
    make_prismy = [loft(f"House_Gable_{k}", [[(x, FY, 2.90), (x, y1, 2.90), (x, 0, 4.36)] for x in (a, a + .1)], SIDE) for k, a in enumerate((x0, x1 - .1))]; bx("House_Fascia", x0 - .45, x1 + .45, FY - .60, FY - .55, 2.72, 2.92, TRIM); bx("Soffit", x0 - .4, x1 + .4, FY - .55, FY, 2.74, 2.78, TRIM); bx("Chimney_Vent", -4.6, -4.3, 1.0, 1.3, 3.8, 4.8, (0.60, 0.60, 0.58, 1))
    bx("Drive", 3.0, 7.6, -18.2, 9.8, -.12, .025, CONC); [bx(f"Drive_Joint_{i}", 3.0, 7.6, -16 + 3 * i, -15.98 + 3 * i, .02, .028, shade(CONC, .7)) for i in range(9)]; [bx(f"Carport_Post_{i}", x - .05, x + .05, y - .05, y + .05, 0, 2.62, TRIM) for i, (x, y) in enumerate(((7.5, -5.2), (7.5, -.6), (7.5, 4.2), (7.5, 8.6), (3.3, -5.2)))]; loft("Carport_Roof", [[(2.6, y, 2.86), (7.9, y, 2.66), (7.9, y, 2.74), (2.6, y, 2.94)] for y in (-5.6, 9.0)], shade(TRIM, .9)); bx("Carport_Beam", 7.42, 7.58, -5.5, 8.9, 2.50, 2.66, TRIM); bx("Carport_BeamF", 2.7, 7.9, -5.62, -5.5, 2.56, 2.88, TRIM); [bx(f"Carport_Joist_{i}", 2.7, 7.6, -4.6 + 1.5 * i, -4.52 + 1.5 * i, 2.60, 2.70, shade(TRIM, .85)) for i in range(9)]
    bx("KitchenStep", 2.75, 3.65, .15, 1.25, 0, .22, shade(CONC, .92)); bx("KitchenDoor", 2.64, 2.72, .27, 1.17, FL, FL + 2.05, (0.80, 0.78, 0.72, 1)); bx("KitchenDoor_Glass", 2.72, 2.735, .40, 1.04, FL + 1.0, FL + 1.9, GL); [bx(f"KitchenDoor_Case_{k}", 2.70, 2.75, a, b, FL, FL + 2.14, TRIM) for k, (a, b) in enumerate(((.17, .27), (1.17, 1.27)))]
    van("Van", 5.35, -1.6, .02, 0, (0.88, 0.88, 0.85, 1), (0.24, 0.36, 0.62, 1)); [make_cyl(f"Freon_{i}", (3.35 + .32 * i, 6.3, .27), .13, .48, ((0.50, 0.66, 0.50, 1), (0.84, 0.84, 0.80, 1))[i % 2], segments=14) for i in range(4)]; bx("OldUnit", 6.6, 7.2, 5.6, 6.1, .03, .48, (0.62, 0.62, 0.58, 1)); [placed(lambda: bicycle("LittleBike", (0.46, 0.32, 0.56, 1), (0.16, 0.16, 0.16, 1)), (7.05, 2.2, .02), yaw=1.62, pitch=-.12, s=.74)]
    # window unit at the back bedroom, bins, a hose, the mailbox, chain link round the lot
    bx("WindowUnit", x0 - .48, x0 - .02, 2.4, 3.1, FL + .85, FL + 1.3, (0.70, 0.69, 0.64, 1)); [bx(f"WindowUnit_Slat_{k}", x0 - .49, x0 - .48, 2.45, 3.05, FL + .89 + .05 * k, FL + .915 + .05 * k, (0.46, 0.46, 0.44, 1)) for k in range(8)]; coil("Hose", -8.6, -5.0, 0, .26, 5, (0.30, 0.46, 0.32, 1), .016); [make_lathe(f"Bin_{i}", (3.15, 2.2 + .62 * i, .02), [(0, 0), (.21, 0), (.25, .62), (.26, .66), (.06, .74), (0, .74)], (0.58, 0.59, 0.60, 1), segments=16) for i in range(2)]
    bx("Mailbox_Post", -8.05, -7.95, -16.05, -15.95, 0, 1.05, (0.44, 0.34, 0.26, 1)); make_cyl("Mailbox", (-8.0, -16.05, 1.18), .11, .48, (0.24, 0.27, 0.31, 1), axis="Y", segments=16); bx("Mailbox_Low", -8.11, -7.89, -16.29, -15.81, 1.04, 1.18, (0.24, 0.27, 0.31, 1)); bx("Mailbox_Flag", -7.885, -7.87, -16.0, -15.9, 1.2, 1.36, (0.68, 0.18, 0.14, 1))
    chain_link("Fence_W", (-13.2, -4.2), (-13.2, 13.5), 1.2, 0, mesh=.26); chain_link("Fence_WF", (-13.2, -4.2), (-9.3, -4.2), 1.2, 0, mesh=.26); chain_link("Fence_E", (9.2, -4.2), (9.2, 13.5), 1.2, 0, mesh=.26); chain_link("Fence_N", (-13.2, 13.5), (9.2, 13.5), 1.2, 0, mesh=.30)
    # the walk with its long slow wave, the curb, the street with its soft tar seams
    for i in range(46):
        a = -50 + 2.2 * i; b = a + 2.2; loft(f"Sidewalk_{i}", [[(x, -17.35, z - .22), (x, -15.95, z - .22), (x, -15.95, z), (x, -17.35, z)] for x, z in ((a + .012, .03 + wave(a + .1)), ((a + b) / 2, .03 + wave((a + b) / 2)), (b - .012, .03 + wave(b - .1) * (.86 if abs(b - TX) < 1.6 else 1)))], shade(CONC, rnd.uniform(.92, 1.06)))
    [make_tube(f"WalkRoot_{i}", [(TX + a, -17.30, wave(TX + a) - .05), (TX + a * 1.15, -17.55, .06), (TX + a * 1.3, -17.80, -.05)], .045, (0.44, 0.37, 0.30, 1), segments=6) for i, a in enumerate((-.7, .3, 1.1))]; bx("Strip", -150, 150, -18.3, -17.35, -.3, -.005, (0.52, 0.50, 0.32, 1)); bx("Curb", -150, 150, -18.55, -18.3, -.3, .02, shade(CONC, .92)); bx("Street", -150, 160, -27.2, -18.55, -.4, -.13, (0.38, 0.38, 0.39, 1)); bx("Curb_S", -150, 150, -27.45, -27.2, -.3, .02, shade(CONC, .92)); bx("Walk_S", -150, 150, -29.6, -28.2, -.3, .03, CONC); bx("Strip_S", -150, 150, -28.2, -27.45, -.3, -.005, (0.52, 0.50, 0.32, 1))
    for i in range(16): x = -44 + 6 * i + rnd.uniform(-1, 1); make_tube(f"TarSeam_{i}", [(x + rnd.uniform(-.4, .4), -18.6 - 1.45 * k, -.128) for k in range(7)], .022, (0.14, 0.14, 0.15, 1), segments=4)
    # the same house and the same house and the same house: none has a tree
    h = Batch("SameHouses"); T = [(0.74, 0.70, 0.62, 1), (0.70, 0.72, 0.68, 1), (0.76, 0.72, 0.58, 1), (0.68, 0.66, 0.66, 1)]
    for i in range(-5, 6):
        if i: far_house(h, -3.2 + 22.4 * i, 0, 1, T[i % 4])
        far_house(h, -3.2 + 22.4 * i + 5, -45, -1, T[(i + 2) % 4])
        for r in range(1, 4): far_house(h, -3.2 + 22.4 * i + 7 * r, 34 * r + 6, 1 if r % 2 else -1, T[(i + r) % 4]); far_house(h, -3.2 + 22.4 * i - 6 * r, -45 - 33 * r, 1 if r % 2 else -1, T[(i + r + 1) % 4])
    h.done(); bx("FlatCity", -420, 420, -420, 420, -.9, -.5, (0.50, 0.50, 0.36, 1)); [bush(f"HouseBush_{i}", x, FY - .55, .45, .75, 0, (0.32, 0.42, 0.22, 1), i) for i, x in enumerate((-8.4, -7.5, -5.0, -3.6, -2.6, -.1))]
    [street_lamp(f"StreetLamp_{i}", x, -17.9, 0, 7.2, 1.8, -math.pi / 2) for i, x in enumerate((-46, -14.5, 17, 48, 78))]; pole_line("Poles", [(-70, 15.5, 0), (-36, 15.5, 0), (-10.5, 15.5, 0), (14, 15.5, 0), (42, 15.5, 0), (76, 15.5, 0)], 8.5, 2.2)
    car("ParkedCar", -19, -20.0, -.13, math.pi / 2, (0.44, 0.30, 0.26, 1)); car("CarAcross", 13.5, -33.5, 0, 0, (0.40, 0.46, 0.52, 1)); bx("Culdesac_W", -160, -150, -40, -10, -.2, -.1, CONC)
    # the end of the street: the feeder road and the freeway up on its columns
    fx = 104; bx("Feeder", fx - 12, fx - 3, -260, 260, -.3, -.12, (0.40, 0.40, 0.41, 1)); C = (0.70, 0.68, 0.64, 1); bx("Freeway_Deck", fx, fx + 22, -260, 260, 7.4, 8.6, C); [bx(f"Freeway_Wall_{k}", a, a + .4, -260, 260, 8.6, 9.6, shade(C, 1.05)) for k, a in enumerate((fx, fx + 21.6))]; [bx(f"Freeway_Col_{i}", fx + 3, fx + 5, -252 + 22 * i, -250 + 22 * i, -.4, 6.4, C) for i in range(24)]; [bx(f"Freeway_ColB_{i}", fx + 17, fx + 19, -252 + 22 * i, -250 + 22 * i, -.4, 6.4, C) for i in range(24)]; [bx(f"Freeway_Cap_{i}", fx + 1, fx + 21, -252.3 + 22 * i, -249.7 + 22 * i, 6.4, 7.4, shade(C, .95)) for i in range(24)]
    t = Batch("Freeway_Trucks"); [(t.box(fx + 5 + 5 * (i % 3), -200 + 37 * i, 8.7, 2.5, 13, 3.4, (0.80, 0.79, 0.76, 1)), t.box(fx + 5 + 5 * (i % 3), -192 + 37 * i, 8.7, 2.4, 2.6, 2.6, (0.46, 0.28, 0.24, 1))) for i in range(11)]; t.done(); [street_lamp(f"FreewayLamp_{i}", fx + 11, -110 + 44 * i, 8.6, 9, 2.4, math.pi) for i in range(6)]
    skyline("FarDowntown", 150, 250, 330, 360, seed=9, hmin=30, hmax=95, col=(0.56, 0.60, 0.66, 1), z=-1, step=12)
    out("larkspur_front_yard", gamma=.90)


if __name__ == "__main__": main()
