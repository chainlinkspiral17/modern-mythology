"""La Costilla, under the broken highway — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch5_wrapper 8–9 "La Costilla, the long rib of concrete where the highway stops in
     the air over Avenida Sin Nombre and simply forgets to continue. Under it the crew
     sleeps in a heap of cardboard and blankets and one stolen hammock … above it the
     rebar curls out of the broken edge like the fingers of someone who let go."
  ch5 21–23 "a broken pipe at the foot of pillar six … clean water … a little river
     through the dust that runs off down the slope toward the avenue"; the on-ramp.
  ch13 6, 9 "the big flat slab where the highway’s shadow fell"; "an upturned crate"
  ch21 31–35 "The cardboard was laid in overlapping squares, like tiles … a crate for a
     table and on it a jam jar with a plastic flower in it and a candle stub and a comb. A
     hammock … strung between two pillars … chalked lines … a big rough rectangle, like
     the walls of a house drawn by a child, with a gap in one side for a door. Inside the
     lines it was swept. Outside them were the bottles and the broken glass"
  ch34 26–27 "off the edge of the slab and into the storm drain that ran along the foot of
     the pillars, a concrete gutter half a meter deep and full of dry leaves"
  ch50c 20 "The pillars of La Costilla stood in a row under the broken edge of the deck,
     eight of them, wide as houses"; ch30 68 "The last pillar … at the very end, where the
     old road stopped in the air and the new road was going to meet it"
The old deck runs north along x 0 and stops at y 0, its road 10.6 m up. The pillars
stand every 9 m from y -4 south: the last is pillar eight, so pillar six with the pipe
is at y -22 and the camp lies between it and pillar seven. The avenue crosses beyond the
end, y 6..22, 5 m lower; the city lies in its bowl past it, the mountain north.

main(day=8) is the same place after the tree has come down and the ground has been
swept: build_costilla_deck_edge.py writes that one.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit_c9 import *

Z = 10.6                                                     # the road surface of the deck
PIL = [-4.0 - 9.0 * i for i in range(8)]                     # pillar eight … pillar one
def st(a, b, v): t = max(0.0, min(1.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def land(x, y):
    z = -5.0 * max(st(2, 7, y), st(17, 27, x) * st(-70, -30, y)) + .05 * math.sin(x * .9) * math.sin(y * .7)
    z += -15 * st(24, 62, y) + 100 * st(90, 250, y) * (.72 + .28 * math.sin(x * .021 + 1.1) + .10 * math.sin(x * .07))
    return z + 62 * st(55, 190, abs(x + 10)) * (1 - .3 * st(60, 160, y)) + 34 * st(-78, -150, y) + 120 * math.exp(-((x - 70) / 62) ** 2 - ((y - 268) / 74) ** 2)
def paint(x, y, z):
    k = .94 + .06 * math.sin(x * 1.7 + y) * math.sin(y * 1.3)
    if z > 34 or y > 150: return shade((0.26, 0.36, 0.26, 1), k)
    return shade((0.52, 0.45, 0.36, 1), k) if abs(x) < 24 and y < 8 else shade((0.36, 0.40, 0.26, 1), k)


def city(day):
    painted_ground("Ground", -36, 36, -84, 40, 1.0, lambda x, y: land(x, y) - (.62 if 2.5 < x < 4.5 and -77 < y < -1 else 0), paint, skirt=30)
    painted_ground("Valley", -230, 230, -170, 300, 6.0, lambda x, y: land(x, y) - (2.5 if -38 < x < 38 and -86 < y < 42 else 0), paint, skirt=30)
    # the avenue with no name, crossing under the end of the road
    bx("Avenue", -120, 120, 7.5, 21.5, -5.6, -4.92, (0.30, 0.30, 0.32, 1)); [bx(f"Avenue_Walk{i}", -120, 120, a, b, -5.6, -4.78, (0.58, 0.55, 0.51, 1)) for i, (a, b) in enumerate(((5.6, 7.5), (21.5, 24)))]; bx("Avenue_Median", -120, 120, 14.2, 14.8, -5.2, -4.72, (0.55, 0.52, 0.48, 1)); [bx(f"Avenue_Dash_Stock_{k}{i}", -118 + 7 * i, -115 + 7 * i, y - .08, y + .08, -4.92, -4.905, (0.80, 0.77, 0.66, 1), chamfer=0) for k, y in enumerate((10.8, 18.2)) for i in range(34)]
    for i, x in enumerate((-66, -44, -23, 23, 45, 68)): street_lamp(f"AvenueLamp{i}", x, 14.5, -4.8, 8.5, 2.2, yaw=math.pi / 2 if i % 2 else -math.pi / 2)
    city_bus("Bus", 27, 10.9, -4.92, -math.pi / 2); por_puesto("Van", -19, 17.6, -4.92, math.pi / 2, door=True); car("Car", 6, 18.0, -4.92, math.pi / 2, (0.30, 0.36, 0.46, 1))
    # the city in its bowl
    keep = lambda x, y: not (-34 < x < 34 and y < 36) and not (3 < y < 27) and not (abs(x) < 26 and y < 0) and not (30 < x < 60 and 25 < y < 40)
    barrio("Barrio_Low", land, -130, 130, 28, 92, 330, seed=1, size=(3.5, 7), keep=keep, tall=.18); barrio("Barrio_N", land, -150, 150, 92, 190, 520, seed=2, size=(3, 5.5)); barrio("Barrio_E", land, 42, 160, -90, 70, 230, seed=3, face=math.pi / 2 * -1, keep=keep); barrio("Barrio_W", land, -170, -42, -90, 70, 230, seed=4, face=math.pi / 2, keep=keep); barrio("Barrio_S", land, -70, 70, -150, -92, 90, seed=6, face=math.pi)
    green("Trees_Far", land, -200, 200, 150, 280, 520, seed=5, r=(4, 9)); green("Trees_Mid", land, -140, 140, -120, 140, 420, seed=6, r=(1.2, 3), keep=keep); green("Trees_Edge", land, -34, 34, -80, 3, 90, seed=8, r=(.7, 1.6), keep=lambda x, y: x < -17 or x > 21)
    towers("Towers", [(x, y, land(x, y), w, 9, h, shade(BARRIO[c], .85)) for x, y, w, h, c in ((-58, 44, 13, 34, 1), (-40, 60, 11, 42, 6), (46, 48, 14, 38, 4), (62, 66, 12, 46, 8), (24, 82, 11, 40, 0), (-18, 84, 13, 36, 7))], seed=2)
    # La Costilla: the old deck, its pillars, its broken end
    pts = [(0, y, Z) for y in [-80 + 4 * i for i in range(20)] + [-1.6]]; highway("Costilla", pts, 12.4, CONC, depth=1.7, para=.86, rail=True)
    for i, y in enumerate(PIL): make_soft_box(f"Pillar_{8 - i}", (0, y, (Z - 1.7) / 2 - .2), (4.6, 1.9, Z - 1.3), shade(CONC, .96 + .04 * (i % 3)), round=.16); make_rot_box(f"PillarCap_{8 - i}", (0, y, Z - 2.05), (8.2, 2.2, .8), CONC); make_soft_box(f"PillarFoot_{8 - i}", (0, y, .16), (5.1, 2.4, .5), shade(CONC, .86), round=.15)
    rnd = random.Random(4)
    for i in range(16): x = -5.9 + 11.8 * i / 15; q = rnd.uniform(.2, 1.35); make_rot_box(f"BrokenEdge_{i}", (x, -1.6 + q / 2, Z - .24 - rnd.uniform(0, .1)), (.95, q + .5, .46), shade(CONC, rnd.uniform(.82, 1.02)), yaw=rnd.uniform(-.3, .3), roll=rnd.uniform(-.1, .1))
    for i in range(9): x = -3 + 6 * i / 8; q = rnd.uniform(.1, .8); make_rot_box(f"BrokenGirder_{i}", (x, -1.7 + q / 2, Z - 1.0 - rnd.uniform(0, .3)), (.95, q + .4, .95), shade(CONC, rnd.uniform(.76, .94)), yaw=rnd.uniform(-.3, .3), roll=rnd.uniform(-.15, .15))
    rebar("Rebar", -5.7, 5.7, -.6, Z - .40, Z - .12, n=30, seed=2, L=(.6, 1.9)); rebar("RebarLow", -2.9, 2.9, -1.0, Z - 1.5, Z - .7, n=16, seed=5, L=(.6, 1.6))
    # the slab, the storm drain along the feet of the pillars, the on-ramp up its west side
    for i in range(12): bx(f"Slab_{i}", -8.5, DR0 - .12, -76 + 6.2 * i + .02, -76 + 6.2 * (i + 1) - .02, -.3, .10, shade((0.60, 0.57, 0.52, 1), .95 + .05 * (i % 3)))
    bx("Drain_LipW", DR0 - .12, DR0, -76, -1.6, -.7, .10, CONC); bx("Drain_LipE", DR1, DR1 + .14, -76, -1.6, -.7, .10, CONC); bx("Drain_Floor", DR0, DR1, -76, -1.6, -.62, -.46, shade(CONC, .7))
    bx("Drain_Bank", DR1 + .14, 5.05, -78, -.9, -.8, .03, (0.56, 0.49, 0.40, 1)); bx("Drain_End", 2.4, 5.05, -1.6, -.4, -.8, .06, CONC)
    b = Batch("Drain_Leaves"); [b.box(rnd.uniform(DR0 + .08, DR1 - .08), rnd.uniform(-45, -2), -.46 + rnd.uniform(0, .05), rnd.uniform(.08, .2), rnd.uniform(.05, .12), .025, shade((0.46, 0.34, 0.20, 1), rnd.uniform(.7, 1.2)), yaw=rnd.random() * 3) for _ in range(420)]; b.done()
    ramp = [(-11.4, 1, land(-11.4, 1) + .1), (-11.4, -8, .9), (-11.4, -20, 3.2), (-11.2, -32, 5.7), (-10.8, -44, 8.2), (-9.7, -55, 10.0), (-8.0, -64, Z), (-7.6, -74, Z)]; highway("OnRamp", ramp, 5.6, CONC, depth=1.0, para=.7, piers=(3, 4, 5, 6), pier=(1.8, 1.1), base=land); loft("OnRamp_Fill", [[(-14.0, y, -1), (-8.8, y, -1), (-8.8, y, z - .5), (-14.0, y, z - .5)] for y, z in ((1, .3), (-8, .9), (-20, 3.2), (-26, 4.4))], shade(CONC, .9))
    if day < 8:                                              # the new road, still far off across the avenue
        highway("NewRoad", [(0, 30, Z), (1, 42, Z + .8), (4, 56, Z + 2), (10, 72, Z + 3.6), (20, 90, Z + 5.6), (34, 110, Z + 8), (50, 134, Z + 11), (64, 160, Z + 15)], 12.4, CONC_NEW, depth=1.7, para=.86, piers=(1, 2, 3, 4, 5, 6), pier=(3.6, 1.8), base=land)
    else:                                                    # two metres of air, and then it goes on
        highway("NewRoad", [(0, 2.0, Z), (0, 14, Z + .1), (0, 28, Z + .4), (1, 42, Z + 1), (4, 56, Z + 2), (10, 72, Z + 3.6), (20, 90, Z + 5.6), (34, 110, Z + 8), (50, 134, Z + 11), (64, 160, Z + 15)], 12.4, CONC_NEW, depth=1.7, para=.86, piers=(2, 3, 4, 5, 6, 7, 8), pier=(3.6, 1.8), base=land)


DR0, DR1 = 3.1, 4.0


def camp():
    """the crew's house without walls, between pillar six and pillar seven"""
    rnd = random.Random(11); b = Batch("Cardboard")
    for i in range(5):
        for j in range(5): b.box(-3.0 + 1.15 * i + rnd.uniform(-.1, .1), -20.2 + 1.35 * j + rnd.uniform(-.1, .1), .10 + .012 * ((i + j) % 3), 1.35, 1.55, .014, shade(CARD, rnd.uniform(.82, 1.15)), yaw=rnd.uniform(-.09, .09))
    b.done()
    B = [(0.52, 0.30, 0.30, 1), (0.34, 0.42, 0.48, 1), (0.62, 0.54, 0.40, 1), (0.42, 0.34, 0.44, 1), (0.36, 0.44, 0.34, 1)]
    for i, (x, y, r) in enumerate(((-2.2, -19.6, .62), (-.6, -19.2, .55), (-2.6, -17.2, .60), (-.3, -16.6, .66), (1.3, -18.3, .55), (-1.5, -15.4, .5), (1.2, -15.6, .55))): heap(f"Blankets_{i}", x, y, r, .30, [B[(i + k) % 5] for k in range(3)], seed=i, z=.11, n=7)
    for i, (x, y, yaw) in enumerate(((-3.2, -18.4, .2), (.4, -20.7, .1), (2.1, -17.0, 1.3))): make_rot_box(f"BoxOpen_{i}", (x, y, .36), (.7, .5, .5), shade(CARD, .9 + .08 * i), yaw=yaw); [make_rot_box(f"BoxOpen_{i}_Flap{k:+d}", (x + math.cos(yaw) * k * .47, y + math.sin(yaw) * k * .47, .56), (.28, .5, .018), shade(CARD, 1.1), yaw=yaw, pitch=k * .5) for k in (-1, 1)]
    crate("CrateTable", .3, -17.7, .11, (0.52, 0.38, 0.24, 1), .15, .62, .44, .38); make_rot_box("CrateTable_Top", (.3, -17.7, .50), (.64, .46, .02), (0.58, 0.44, 0.28, 1), yaw=.15); make_lathe("JamJar", (.18, -17.65, .51), [(0, 0), (.04, 0), (.042, .09), (.034, .11), (0, .11)], (0.70, 0.80, 0.80, .6), segments=12); rod("PlasticFlower_Stem", (.18, -17.65, .55), (.21, -17.65, .78), .006, (0.24, 0.50, 0.28, 1), 5); ball("PlasticFlower", .21, -17.65, .80, .045, (0.82, 0.26, 0.38, 1)); candle("CandleStub", .42, -17.78, .51, .05, .022, lit=False); make_rot_box("Comb", (.30, -17.86, .515), (.13, .03, .008), (0.20, 0.24, 0.28, 1), yaw=.4)
    for i, (x, y) in enumerate(((-3.6, -15.9), (2.2, -19.6), (-1.0, -21.0))): crate(f"Crate_{i}", x, y, .10, ((0.28, 0.44, 0.34, 1), (0.60, 0.30, 0.24, 1), (0.52, 0.40, 0.26, 1))[i], .3 * i, .6, .42, .36)
    # the good hammock, pillar six to pillar seven, on long ropes
    a, c = (-1.7, -21.0, 2.0), (-1.7, -14.0, 2.0); m0, m1 = (-1.7, -19.2, 1.25), (-1.7, -15.8, 1.25); rows = []
    for i in range(13): f = i / 12; y = m0[1] + (m1[1] - m0[1]) * f; zz = 1.25 - .75 * (1 - (2 * f - 1) ** 2); w = .10 + .52 * math.sin(math.pi * f) ** .6; rows.append([(-1.7 + w * u, y, zz + .30 * abs(u) ** 2 * math.sin(math.pi * f)) for u in (-1, -.6, -.2, .2, .6, 1)] + [(-1.7 + w * u, y, zz - .03 + .30 * abs(u) ** 2 * math.sin(math.pi * f)) for u in (1, .6, .2, -.2, -.6, -1)])
    loft("Hammock", rows, (0.72, 0.52, 0.36, 1)); [rod(f"HammockRope{i}{k}", p, (q[0] + k * .08, q[1], q[2] + .02), .012, (0.70, 0.62, 0.46, 1)) for i, (p, q) in enumerate(((a, m0), (c, m1))) for k in (-1, 0, 1)]
    # the walls of a house drawn by a child, with a gap for a door on the drain side
    CH = (0.90, 0.88, 0.84, 1); W = [((-4.1, -20.95), (2.75, -20.9)), ((2.75, -20.9), (2.8, -18.9)), ((2.8, -17.6), (2.72, -14.2)), ((2.72, -14.2), (-4.15, -14.1)), ((-4.15, -14.1), (-4.1, -20.95))]
    for i, (p, q) in enumerate(W): L = math.hypot(q[0] - p[0], q[1] - p[1]); make_rot_box(f"Chalk_{i}", ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, .104), (L, .07, .012), CH, yaw=math.atan2(q[1] - p[1], q[0] - p[0]))
    # clothes and a tarp on a line, the fire tins
    make_tube("WashLine", catenary((-2.4, -21.0, 2.7), (-6.4, -13.2, 2.5), .3, 8), .010, BLACK, segments=4)
    for i, (f, c1) in enumerate(((.25, 1), (.42, 3), (.6, 0))): x, y = -2.4 - 4 * f, -21 + 7.8 * f; make_rot_box(f"Wash_{i}", (x, y, 2.05), (.75, .025, .72), B[c1], yaw=math.atan2(7.8, -4.0))
    make_cyl("FireTin", (-5.6, -18.6, .26), .24, .34, RUST, segments=14); make_cyl("FireTin_Ash", (-5.6, -18.6, .42), .20, .03, (0.20, 0.18, 0.17, 1), segments=14)
    # the pipe that has been running for three years, its little river
    x, y = 2.65, -22.9; make_tube("Pipe", [(2.42, -22.4, 5.2), (2.42, -22.4, 1.35), (2.42, -22.7, 1.05)], .10, RUST, segments=10); make_tube("Pipe_Elbow", [(2.42, -22.6, 1.12), (2.42, -23.1, .98), (2.42, -23.35, .78)], .12, shade(RUST, .8), segments=10); [make_cyl(f"Pipe_Collar{i}", (2.42, -22.4, z), .14, .12, shade(RUST, .7), segments=10) for i, z in enumerate((1.6, 3.4))]
    make_tube("Pipe_Water", [(2.42, -23.33, .76), (2.42, -23.5, .50), (2.44, -23.6, .12)], .055, (0.66, 0.76, 0.80, .8), segments=8); make_cyl("Water_Pool", (2.45, -23.7, .105), .55, .02, (0.38, 0.46, 0.50, 1), segments=18)
    make_cyl("Water_InDrain", (3.55, -24.4, -.44), .42, .03, (0.38, 0.46, 0.50, 1), segments=16); ribbon("River_Slab", [(2.45, -23.7), (2.9, -24.2), (3.1, -24.5)], lambda x, y: .10, .30, .008); ribbon("River", [(4.1, -24.8), (6, -25.7), (9, -25.2), (13, -23.9), (18, -24.6), (24, -23.2), (31, -22)], land, .42, .03, step=.7)
    # outside the lines: the bottles and the rest of the city
    for i in range(34): x, y = rnd.uniform(5, 15), rnd.uniform(-34, -4); (bottle(f"Bottle_{i}", x, y, land(x, y), ((0.30, 0.42, 0.28, 1), (0.46, 0.30, 0.18, 1), (0.60, 0.66, 0.62, 1))[i % 3], .26) if i % 3 else rock(f"Stone_{i}", x, y, land(x, y), rnd.uniform(.08, .28), seed=i))
    for i, (x, y) in enumerate(((6.5, -12), (-6.8, -30), (7.4, -31))): make_soft_box(f"Bag_{i}", (x, y, land(x, y) + .25), (.6, .5, .5), (0.16, 0.18, 0.20, 1), yaw=i, round=.5)
    make_lathe("Tyre", (6.8, -16.4, land(6.8, -16.4)), [(.20, .02), (.31, 0), (.34, .09), (.31, .19), (.20, .17), (.20, .02)], TYRE, segments=18)


def fallen_tree():
    """the oldest tree in the valley: its trunk up from the east like a ladder, its crown across the end of the deck"""
    rnd = random.Random(9); LEAF, BARK = (0.44, 0.37, 0.21, 1), (0.40, 0.33, 0.27, 1); path = [(25, -26, -3.2), (20, -22, 1.6), (14.5, -18, 6.4), (9.2, -14.6, Z + .9), (4.4, -12.6, Z + 1.7), (-.6, -11.2, Z + 2.2), (-4.0, -10.2, Z + 2.6)]; rad = [1.5, 1.25, 1.1, .95, .72, .42, .2]; rr = []
    u = (.80, -.60)                                          # across the trunk, on the flat
    for (x, y, z), r in zip(path, rad): rr.append([(x + math.cos(t) * r * -u[1] * .9, y + math.cos(t) * r * -u[0] * .9, z + math.sin(t) * r) for t in [math.tau * k / 12 for k in range(12)]])
    loft("FallenTree_Trunk", rr, BARK); make_soft_box("FallenTree_Butt", (25.6, -26.4, -3.6), (2.8, 3.0, 2.8), shade(BARK, 1.35), yaw=-.5, round=.35); sp = []
    for i in range(30):
        f = (i + rnd.random()) / 30; k = 1 - f; x0, y0, z0 = 6.5 - 10.5 * f, -13.4 + 3.2 * f, Z + 1.4 + .9 * f; a = rnd.uniform(0, math.tau); L = rnd.uniform(1.8, 4.6); p1 = (x0 + math.cos(a) * L * .55, y0 + math.sin(a) * L * .5, max(Z + .5, z0 + rnd.uniform(-.7, 1.4))); p2 = (x0 + math.cos(a) * L, y0 + math.sin(a) * L * .82, max(Z + .3, z0 + rnd.uniform(-1.4, 2.6))); make_tube(f"FallenTree_Branch{i}", [(x0, y0, z0), p1, p2], .07 + .06 * rnd.random(), BARK, segments=6)
        for px, py, pz in (p1, p2):
            if py < -5.4: r = rnd.uniform(.55, 1.05); sp.append((px, py, max(Z - .05, pz - .5), r, r * rnd.uniform(.9, 1.3)))
    leafage("FallenTree_Leaves", sp, LEAF, 4)
    b = Batch("FallenLeaves"); [b.box(rnd.uniform(-5.7, 5.7), rnd.uniform(-22, -2), Z + .004, rnd.uniform(.05, .15), rnd.uniform(.04, .10), .012, shade(LEAF, rnd.uniform(.7, 1.3)), yaw=rnd.random() * 3) for _ in range(520)]; b.done()


def deck_top():
    """cracked and weedy"""
    rnd = random.Random(21)
    for i in range(26):
        x, y = rnd.uniform(-5, 5), rnd.uniform(-60, -1.8); a = rnd.uniform(0, 3.1); p = [(x, y, Z - .012)]
        for k in range(4): a += rnd.uniform(-.6, .6); q = p[-1]; p.append((max(-5.8, min(5.8, q[0] + math.cos(a) * 1.0)), min(-1.4, q[1] + math.sin(a) * 1.0), Z - .012))
        make_tube(f"DeckCrack_Stock_{i}", p, .022, (0.20, 0.19, 0.18, 1), segments=4)
    [bx(f"DeckJoint{i}", -5.9, 5.9, -9 - 9 * i - .03, -9 - 9 * i + .03, Z, Z + .010, (0.24, 0.23, 0.22, 1)) for i in range(7)]; [bx(f"DeckLine_Stock_{i}", -.08, .08, -58 + 4 * i, -56 + 4 * i, Z, Z + .008, (0.72, 0.68, 0.56, 1), chamfer=0) for i in range(14)]
    sp = []
    for i in range(190): x = rnd.choice((-1, 1)) * rnd.uniform(4.9, 5.7) if rnd.random() < .6 else rnd.uniform(-5, 5); sp.append((x, rnd.uniform(-46, -1.7), Z, rnd.uniform(.16, .55), rnd.uniform(.12, .32)))
    weeds("DeckWeeds", sp, 2)


def main(day=1, name="la_costilla"):
    clear_scene(); city(day)
    if day < 8: camp()
    else:
        fallen_tree(); chain_link("Vialsol_Fence", (15.5, -72), (15.5, -34), 2.1, 0, mesh=.5); chain_link("Vialsol_FenceB", (15.5, -24), (15.5, 1), 2.1, -.05, mesh=.5)
        for i in range(9): bx(f"Swept_Stock_{i}", -8 + 2.1 * i, -7.96 + 2.1 * i, -60, -3, .10, .106, (0.50, 0.47, 0.43, 1), chamfer=0)
    deck_top(); out(name, gamma=.8)


if __name__ == "__main__": main()
