"""gallatin_water_tower: the south end of Gallatin Avenue, Harmony Creek, at
6:19 AM (vol6 ch0 "Prelude", "The Water Tower").

  "The Harmony Creek water tower stands at the south end of Gallatin Avenue,
  behind the NexCorp lot, which is currently enclosed in a chain-link fence
  with green privacy screen. The water tower is sixty-two feet tall. It was
  painted in 2019 with the words HARMONY CREEK in blue block letters and a
  small rendering of a creek that does not resemble the actual creek." ·
  "A white NexCorp Residential Solutions van is parked beside the fence,
  engine off. Nobody gets out." · "... is in the passenger seat, on his
  phone." · "... looks at the green privacy screen on the fence, behind which
  the machines have already begun their work for the day." · "The green
  privacy screen on the NexCorp fence moves slightly in the early wind and
  settles." · "The creek behind the Albertsons moves at the pace it always
  moves. The water tower stands at the south end of Gallatin."

DRAFT 3 (2026-12-25), fitted to the painting of angle 1 that Andy already has
(plans/v6_water_tower.json, looking south down Gallatin from 5.6 m up). Draft 2
was a deep set built before the paintings were known; the painter had worked
over draft 1's plain blocks. So the plan of the place is draft 1's again (houses
at y -23.5, -20, -8, -4, 8, 12.., trees, poles every 16 m, fence at y -40) in the
painting's forms (_props/fit_gallatin.py):

  · THE GROUND falls 1.1 m from y -26 to the fence: only so do the painting's
    kerbs, pole, wheels and fence foot stand where it has them. Level again
    west of the van and, half, to the east.
  · GALLATIN AVENUE, cracked asphalt with one yellow line, kerbs, slabs, no
    barrier, no pickets, no drives; an old pale sign at the east kerb.
  · LOW PALE BRICK HOUSES with brown roofs, a flat metal roof on thin posts at
    each door, shrubs at their feet.
  · THE LOT behind its fence (y -40 to -76): dark green screen, two gate
    leaves; raw earth, a digger with its boom up, a dozer, a loader, a red
    heap, concrete pipe, a long white box, floodlights on poles, a grey shed
    past its west end.
  · THE WATER TOWER at y -62.6, 18.9 m to its crown, six splayed legs, a pipe
    in the middle, HARMONY CREEK in one line over a band with a river.
  · THE VAN on the verge, its nose to the fence, its tail to us, plain white.
  · behind the lot the creek's wood, 12 m, from the ground up.

The other four paintings (angles 3, 11, 12, 15) put the same tower, van and sun
where these cameras do not look; what of them can be true (the first house's
south wall, its gable, the strip along the fence, the lane east, the oaks) is
built, the rest is on the lists in splat/fixes/v6_water_tower.json.

Coordinate frame: Blender Z-up; Gallatin runs along y, its dead end at the
fence (y = -40), the lot and the tower beyond. glTF export remaps to Godot
(x, z, -y). The far fields and the avenue's far end are the splat stage's
(tools/splat/land_b.py, gallatin()).

Draft 4 targets: the houses' back yards; the screen's cloth stirring in the wind
(a second shape of it to blend to); the lot's own side, seen from inside; the
man in the passenger seat when the scene wants him.
"""
import math
import os
import random
import sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, export_glb, join_prefix
import _props.deep_out as O
import _props.deep_works as W
import _props.deep_gallatin as G
import _props.fit_gallatin as T
from _props.deep_works import Shape, shade, lerp

FENCE_Y, REAR_Y, LOT_X = -40.0, -76.0, 40.0
TOWER = (4.1, -62.6)
NORTH = 122.0
KW, KE = -4.02, 4.28                       # the kerbs


def road_z(x, y): return .045 * (1 - (x / 3.6) ** 2) + .008 * G.noise(x * .9, y * .5, 4) * max(0, 1 - (abs(x) / 3.5) ** 6)
def lawn_z(x, y): return .040 + .012 * G.noise(x * .8, y * .8, 2) + .008 * (G.hashed(int(x * 9 + 900), int(y * 9 + 900)) - .5)


def surface(x, y):
    """what lies there: grass; along the fence worn paving; east past the first house the lane, west the old apron"""
    z = -y; n = .25 * G.noise(x * 1.1, z * 1.1, 6)
    if (x > 6.2 and 33.7 < z < 38.1) or z > 38.9 + n or (4 < x < 10.8 and z > 37.4 + n * .5) or (-10.2 < x < -4 and z > 35.0 + n) or (x < -16.6 and z > 34.3 + n): return shade(T.PAVE, .93 + .10 * G.hashed(int(x * 2 + 70), int(y * 2 + 170)))
    return shade(G.GRASS, .92 + .14 * G.hashed(int(x + 70), int(y + 170))) if G.noise(x * .5, y * .5, 1) < .5 else (.46, .44, .27, 1.)


HEAPS = ((-10.9, -60.0, 7.2, 3.35), (27.0, -66.5, 6.0, 2.2), (-31.0, -64.0, 5.0, 1.8))
def earth_z(x, y):
    z = .10 * G.noise(x * .55, y * .55, 9) + .05 * G.noise(x * 1.7, y * 1.6, 5) + .06 * (G.hashed(int(x * 2 + 400), int(y * 2 + 400), 3) - .5)
    for a, b, r, h in HEAPS:
        d = math.hypot(x - a, (y - b) * 1.15) / r; z += h * max(0., 1 - d) ** 1.05 * (1 + .10 * G.noise(x * 1.3, y * 1.3, a)) if d < 1 else 0
    return T.lot(x, y) + z * min(1., max(0., min(LOT_X - abs(x), FENCE_Y - y, y - REAR_Y) / 2.2)) + .02


def build_ground():
    g = (0.36, 0.44, 0.27, 1.0)            # the wide grass, in pieces round the ground that falls
    make_box("Ground_Grass_Far_N", (0.0, 102.0, -0.30), (300.0, 256.0, 0.40), g)
    for q, n in ((-1, "W"), (1, "E")): make_box(f"Ground_Grass_Far_{n}", (q * 95.0, -64.0, -0.30), (110.0, 76.0, 0.40), g); make_box(f"Ground_Grass_Side_{n}", (q * 36.0, -33.0, -0.30), (8.0, 14.4, 0.40), g)
    make_box("Ground_Grass_Far_S", (0.0, -125.0, -0.80), (300.0, 98.2, 0.50), g)
    for nm, x0, x1 in (("W", -32.0, -4.17), ("E", 4.40, 32.0)): G.field(f"Lawn_{nm}", x0, x1, -40.4, 26.0, 0.9, lawn_z, G.GRASS, foot=.3, paint=surface)
    make_box("Lawn_North_W", (-18.0, 74.0, -0.05), (27.6, 96.0, 0.14), G.GRASS); make_box("Lawn_North_E", (18.0, 74.0, -0.05), (27.2, 96.0, 0.14), G.GRASS)
    G.field("Raw_Earth", -LOT_X, LOT_X, REAR_Y - .4, FENCE_Y - .3, 0.8, earth_z, G.CLAY, foot=.5, paint=lambda x, y: shade(G.CLAY, .84 + .26 * G.hashed(int(x * 1.3 + 90), int(y * 1.3 + 90))))


def build_avenue():
    G.field("Gallatin_Road", -3.52, 3.80, -40.4, 30.0, 0.7, road_z, G.ASPHALT, foot=.2, paint=lambda x, y: shade(G.ASPHALT, .94 + .12 * G.hashed(int(x * 2 + 50), int(y * .7 + 90))))
    make_box("Gallatin_Road_North", (0.14, (30.0 + NORTH) / 2, -0.03), (7.32, NORTH - 30.0, 0.10), G.ASPHALT)
    s = Shape("Road_Yellow_Line"); s.ribbon([(.03 + .27 * T.sm(24, 34, -y), y) for y in [-39.6 + 1.2 * i for i in range(58)]], .15, lambda u, v: (u, v, road_z(u, v)), (.80, .62, .20, 1.), lift=.010, t=.03, out=(0, 0, 1)); s.box((.03, 76.0, .025), (.15, 92.0, .012), (.80, .62, .20, 1.), ch=0); s.emit()
    k = Shape("Kerbs_Curb"); q = [(-39.0 + .75 * i, -38.62 + .75 * i) for i in range(24)]; G.kerb(k, KW, -1, -39.8, 60.0, hole=q); G.kerb(k, KE, 1, -39.8, 60.0, hole=q); k.emit()
    for x in (KW, KE): make_box(f"Kerb_North_{'E' if x > 0 else 'W'}", (x, (60.0 + NORTH) / 2, .02), (.40, NORTH - 60.0, .24), G.CONCRETE)
    w = Shape("Sidewalks"); G.walk(w, -5.17, 1.53, -39.4, 60.6, seed=2); G.walk(w, 5.385, 1.55, -39.4, 60.6, seed=3)
    for q, x in ((-1, -4.30), (1, 4.53)): [w.box((x, -38.6 + 1.5 * i + .75, .045), (.24, 1.49, .10), G.CONCRETE, ch=0) for i in range(66)]
    [w.box((x, (60.6 + NORTH) / 2, .02), (1.55, NORTH - 60.6, .15), G.CONCRETE, ch=0) for x in (-5.17, 5.385)]
    for x0, x1, z0, z1 in ((6.16, 9.3, 22.45, 23.55), (6.16, 9.6, 26.75, 27.75), (-8.9, -5.94, 20.2, 21.6)): w.box(((x0 + x1) / 2, -(z0 + z1) / 2, .02), (x1 - x0, z1 - z0, .13), G.CONCRETE, ch=0)
    w.emit()
    # the lane that runs on east along the lot, its kerbs, its walk on the houses' side; west a foot of concrete under the fence
    a = Shape("Lane_Kerbs"); [a.box((10.9 + 1.5 * i + .75, -z, .06), (1.485, .22, .20), G.CONCRETE, ch=.03) for i in range(14) for z in (33.55, 38.25)]; [a.box((10.9 + 1.5 * i + .75, -32.95, .035), (1.485, .92, .12), G.CONCRETE, ch=0) for i in range(14)]; a.emit()
    f = Shape("Fence_Foot"); [f.box((-14.0 - 1.5 * i, -39.30, .04), (1.48, .20, .20), G.CONCRETE, ch=.02) for i in range(13)]; f.emit()
    T.settle("Gallatin_Road", "Road_Yellow", "Kerbs_Curb", "Sidewalks", "Lawn_W", "Lawn_E", "Lane_Kerbs", "Fence_Foot")
    # the poles down the west side and what they carry
    p = Shape("Utility_Poles"); at = lambda x, y: T.fall(x, y); line = [G.pole(p, x, y, h=9.35 if y < -30 else 8.95 if y < -10 else 9.2, z=at(x, y), can=y in (2.0, 50.0), lamp=(1, 0) if y in (18.0, 66.0) else None, seed=i) for i, (x, y) in enumerate([(-5.98, -32.1)] + [(-6.8, y) for y in (-18.0, -2.0, 14.0, 30.0, 46.0, 62.0, 78.0, 94.0, 110.0)])]      # the first one at the walk's edge, clear of the van's tail
    wires = Shape("Utility_Wires"); [G.wire(wires, a_[i], b_[i], sag=.35, r=.045) for a_, b_ in zip(line, line[1:]) for i in (0, 1, 2)]; G.pole(p, 22.7, -38.3, h=10.0, z=at(22.7, -38.3), can=True, seed=12); p.emit(); wires.emit()
    r = Shape("Road_Signs"); z = at(4.6, -33.7); r.bar((4.60, -33.7, z - .2), (4.60, -33.7, 2.34), .07, .07, (.42, .36, .30, 1.)); r.box((4.60, -33.65, 1.97), (.60, .03, .80), (.78, .70, .58, 1.), ch=.01); r.emit()
    r = Shape("Road_Sign_Street"); G.road_sign(r, 4.75, 23.0, 'street', face=0); r.emit()


def build_houses():
    H = T.house
    H("House_E0", 9.3, 20.2, 19.88, 27.02, 'W', H=3.90, ridge=6.62, e=.28, wins=((21.18, 1.07, 1.40, 1.50), (26.0, .85, .82, 1.82)), door=23.55, porch=(22.45, 24.5, 1.80, 2.80), seed=1)
    H("House_W0", -18.4, -9.5, 16.0, 24.02, 'E', H=3.25, ridge=5.42, wins=((22.80, .65, .95, 1.88),), door=19.4, porch=(18.5, 20.74, 2.08, 2.78), seed=2)
    for i, (z, f) in enumerate(((4., 'E'), (8., 'W'), (-12., 'E'), (-8., 'W'), (-28., 'E'), (-24., 'W'), (-44., 'E'), (-40., 'W'), (-60., 'E'), (-56., 'W'))):
        q = -1 if f == 'E' else 1; x0, x1 = sorted((q * 9.5, q * 18.6)); det = 1 if i < 4 else 0
        H(f"House_{'W' if q < 0 else 'E'}{1 + i // 2}", x0, x1, z - 4., z + 4., f, H=3.25, ridge=5.45, kind='hip', wins=((z + 2.3 * q, .9, 1.1, 1.5), (z - 2.6 * q, .9, 1.3, 1.5)), door=z - .2 * q, porch=(z - 1.4, z + 1.2, 1.7, 2.6), detail=det, seed=5 + i, back=det > 0)
    # the avenue's far end and the streets either side, their backs to us
    O.make_roofs_far("Houses_Avenue_Far", [(q * 17.5, y, '+X' if q < 0 else '-X', 0) for q in (-1, 1) for y in (76, 92, 108)], z0=.03, seed=5)
    O.make_roofs_far("Houses_Street_W", [(-47, -22 + 18 * i, '-X', i in (2, 5)) for i in range(7)], z0=-.05, seed=6); O.make_roofs_far("Houses_Street_E", [(47, -20 + 18 * i, '+X', i in (1, 4)) for i in range(7)], z0=-.05, seed=7)
    O.make_roofs_far("Houses_Past_Lot", [(60, -52, '-X', 0), (60, -70, '-X', 0), (-66, -88, '+X', 0)], z0=-.05, seed=8)
    F = O.make_board_fence
    for q, n in ((-1, "W"), (1, "E")): F(f"Board_Fence_{n}", (q * 31.0, -30.2), (q * 31.0, 60.0), detail=1, z0=.0, seed=3 + q); F(f"Board_Fence_Side_{n}", (q * 21.0, -30.2), (q * 31.0, -30.2), detail=1, z0=-.1, seed=5 + q, h=1.8)
    F("Board_Fence_W0", (-11.68, -28.1), (-11.6, -24.1), detail=1, z0=-.06, seed=9, h=1.75); F("Board_Fence_W01", (-21.0, -8.9), (-13.6, -8.9), detail=1, z0=.02, seed=11, h=1.8); F("Board_Fence_E0", (15.9, -30.0), (15.9, -32.8), detail=1, z0=-.35, seed=12, h=1.45); F("Board_Fence_E01", (13.6, -13.4), (21.0, -13.4), detail=1, z0=.02, seed=13, h=1.8)


def build_yards():
    s = O.Shape(); at = lambda x, z: T.ground(x, -z)
    for i, (x, z, r, h) in enumerate(((8.45, 23.95, .46, 1.25), (8.85, 27.75, .98, 2.80), (-13.4, 30.4, .66, 1.55), (-14.7, 30.6, .95, 2.1), 
                                      (-10.6, 8.55, .85, 1.7), (-8.75, 6.6, .55, 1.1), (-8.7, 7.5, .6, 1.2), (-8.75, .6, .6, 1.2), (8.75, 11.2, .7, 1.4), (8.75, 5.0, .55, 1.1), (-8.75, 16.8, .6, 1.2), (-8.75, -9.0, .7, 1.4), (8.75, -5.2, .7, 1.3), (-8.75, -15.0, .5, 1.1))): T.bush(s, x, -z, at(x, z), r, h, 40 + i, 1 if z > 15 else 0)
    # the bushes hard against the first houses' walls, drawn to the outlines the paintings give them
    X = lambda px, x: (x - 2.2) / (.99913 * (1024 - px) / 921.8 - .0416)
    for i, (px, py, k, x) in enumerate(((330, 1010, 60, 8.95), (370, 1062, 46, 8.9), (270, 1062, 60, 8.95), (215, 1097, 55, 8.95), (320, 1100, 75, 8.85), (165, 1092, 48, 8.95), (383, 1112, 32, 8.8), (240, 1140, 62, 8.85), (45, 1055, 62, 8.75), (92, 1092, 42, 8.8), (15, 1125, 80, 8.6), (112, 1135, 30, 8.8), (1784, 925, 58, -8.9), (1745, 942, 38, -8.85), (1822, 950, 38, -9.0), (1784, 966, 52, -8.8))): f = X(px, x); T.leaves(s, T.from1(px, py, f), k * f / 921.8, 90.0, 70 + i, thin=.42)
    for i, (px, py, k) in enumerate(((1310, 640, 62), (1370, 612, 56), (1460, 640, 82), (1530, 592, 70), (1592, 568, 62), (1650, 600, 70), (1720, 622, 70), (1782, 662, 54), (1600, 660, 92), (1420, 680, 62), (1700, 690, 62), (1250, 692, 36))): T.leaves(s, T.from11(px, py, 27.2), k * 7.8 / 834., 0.0, 90 + i, thin=.42)
    s.emit("Yard_Shrubs")


def build_trees():
    Z = lambda x, z: T.ground(x, -z) - .05 if abs(x) < 32 else -.1
    for i, (x, z, h, d, q) in enumerate(((20.4, 31.6, 8.9, 1, 5.6), (-9.6, 13.2, 9.0, 1, 6.2), (9.8, .4, 7.2, .5, 5.0), (-9.6, -4.0, 7.4, .5, 5.0), (-9.6, -20.0, 7.4, .5, 5.0), (9.8, -16.0, 7.2, .5, 4.8), (-9.6, -36.0, 7.4, .5, 5.0), (9.8, -32.0, 7.2, .5, 4.8), (-26.0, 12.0, 9.4, .5, 5.8), (26.5, 8.5, 9.0, .5, 5.2), (-25.5, -5.0, 9.4, .5, 5.8), (26.0, -14.0, 8.8, .5, 5.4), (-27.0, 26.0, 9.0, .5, 5.6), (27.0, 26.0, 9.2, .5, 5.6), (-34.0, 33.0, 9.6, .5, 5.6), (36.0, 34.0, 9.6, .5, 5.8))): O.make_live_oak(f"Live_Oak_{i}", x, -z, h, spread=q, z0=Z(x, z), seed=30 + i, detail=d)
    # three oaks the paintings fix the outline of: at the first house's north end (its limb hangs over the road's side of the roof), east of the lane, west of the van
    P = [(*T.from1(px, py, f), k * f / 921.8, 44.6) for px, py, f, k in ((50, 170, 6.5, 118), (30, 330, 6.5, 125), (55, 440, 6.5, 118), (128, 262, 6.45, 92), (75, 40, 6.5, 88), (-20, 80, 6.6, 130), (45, 600, 6.45, 122), (176, 285, 6.4, 52), (128, 120, 6.45, 54), (120, 565, 6.35, 84), (200, 640, 6.3, 48), (100, 725, 6.3, 72), (188, 795, 6.3, 34), (45, 780, 6.3, 72), (15, 850, 6.3, 52), (182, 378, 6.4, 40), (120, 385, 6.45, 72), (160, 700, 6.3, 48), (-30, 500, 6.6, 140), (-30, 700, 6.4, 120))] + [(10.8, -16.8, 7.6, 1.3), (11.6, -17.8, 8.4, 1.2), (10.2, -16.4, 9.0, 1.1), (9.2, -17.0, 9.2, 1.0), (11.4, -16.6, 6.0, 1.1), (12.2, -17.4, 7.0, 1.0)] + T.crown(11.4, 17.0, 6.6, 2.9, 2.5, 13, 8, k=.42)
    T.oak("Live_Oak_E0", 10.6, 17.4, 0., 2.6, .30, P, seed=3); T.oak("Live_Oak_Lane", 15.0, 34.1, Z(15, 34.1), 2.75, .185, T.crown(15.0, 33.9, 4.75, 3.1, 1.75, 13, 5), seed=5, lean=(.05, .1)); T.oak("Live_Oak_W", -20.0, 32.0, Z(-20, 32), 3.5, .32, T.crown(-21.5, 32.4, 6.6, 2.95, 2.75, 14, 6), seed=6)
    r = random.Random(5); G.far_trees("Street_Oaks_Far", [(q * (37 + r.uniform(-2, 3)), -8 + 17 * i + r.uniform(-3, 3), r.uniform(7.5, 10)) for q in (-1, 1) for i in range(6)] + [(q * (62 + r.uniform(-3, 3)), -30 + 34 * i, r.uniform(8, 11)) for q in (-1, 1) for i in range(4)] + [(q * 10.0, 78 + 18 * i, 7.5) for q in (-1, 1) for i in range(3)], seed=5)
    # the creek's wood behind the lot, from the ground up; pale woods round the rest
    G.wood("Creek_Wood_Low", (72, -84), (-72, -84), 5.6, rows=2, deep=5, gap=.70, seed=11, z=-.6, trunks=False, leafy=True); G.wood("Creek_Wood", (36, -92), (-86, -92), 12.2, rows=2, deep=9, gap=.52, seed=12, z=-.6, leafy=True); G.wood("Creek_Wood_East", (92, -88), (38, -92), 7.9, rows=2, deep=7, gap=.60, seed=15, z=-.5, leafy=True); G.wood("Creek_Wood_West", (-42, -86), (-66, -50), 11.6, rows=2, deep=8, gap=.55, seed=13, z=-.4, leafy=True)
    for n, p, q, h, c in (("West", (-104, -106), (-104, 128), 10.0, .10), ("East", (104, 128), (104, -106), 10.0, .10), ("Creek", (30, -112), (-104, -112), 13.0, .08), ("Creek_East", (104, -112), (30, -112), 8.2, .08)): G.wood(f"Treeline_{n}", p, q, h, rows=1, gap=.74, seed=len(n), pale=c, z=-.6 if n[:5] == "Creek" else -.1)
    G.soften(("Live_Oak", "Yard_Shrubs")); G.weld(("House_", "Houses", "Board_Fence"))


def build_lot():
    Y, R, X = FENCE_Y, REAR_Y, LOT_X; F = W.screen_fence; flat = lambda x, y: 0.; col = (.13, .27, .18, 1.); H = 2.0
    # the front, in runs whose posts stand where the painting has them; then drawn to the ground's line below and the painting's above
    n = [F("Chainlink_North_W0", (-12.7, Y), (-4.62, Y), post=4.05, z=flat, seed=1, col=col), F("Chainlink_North_W1", (-21.05, Y), (-12.7, Y), post=4.18, z=flat, seed=6, col=col), F("Chainlink_North_W2", (-X, Y), (-21.05, Y), post=3.8, z=flat, seed=7, col=col, fine=.5), F("Chainlink_North_E0", (4.62, Y), (9.36, Y), post=2.4, z=flat, seed=2, col=col), F("Chainlink_North_E1", (9.36, Y), (X, Y), post=4.4, z=flat, seed=8, col=col, fine=.6)]
    n = [o for q in n for o in q] + list(W.gate("Gate_Leaf_W", (-4.53, Y, 0.), 0.0, w=4.50, side=1, seed=2, col=col)) + list(W.gate("Gate_Leaf_E", (4.57, Y, 0.), 180.0, w=4.46, side=-1, seed=3, col=col)); s = Shape("Gate_Chain")
    for x in (-4.55, 4.59): s.rod((x, Y, -.3), (x, Y, H + .16), .060, W.STEEL, 12)
    W.chain(s, [(-.10, Y + .06, 1.16), (-.05, Y + .15, 1.10), (.05, Y + .16, 1.08), (.10, Y + .06, 1.18), (.05, Y - .07, 1.12), (-.05, Y - .07, 1.12), (-.10, Y + .06, 1.16)], r=.026); W.padlock(s, 0., Y + .185, 1.0, k=1.5); n.append(s.emit())
    top = lambda x: 1.50 + .16 * T.sm(4., 10., x) + .40 * T.sm(12.5, 17., -x); T.bend(n, lambda x, y, z: (x, y, lerp(T.ground(x, Y) + .02, top(x), z / H)))
    F("Chainlink_East", (X, Y), (X, R), z=lambda x, y: -.3, fine=.5, seed=3, col=col); F("Chainlink_West", (-X, R), (-X, Y), z=lambda x, y: -.3, fine=.5, seed=5, col=col); F("Chainlink_South", (X, R), (-X, R), h=1.85, z=lambda x, y: -.5, fine=.4, seed=4, cloth=False, links=True)
    g = earth_z; at = lambda x, z: (x, -z, g(x, -z)); C = T.lot
    T.digger("Excavator", 7.45, -47.6, C(7.4, -47.6), 0.0); W.dozer("Dozer", at(17.2, 54.0), 0.0, lift=.35); T.loader("Loader", -11.6, -50.2, C(-11.6, -50.2), -80.0)
    b = Shape("Site_Box", angle=30); q = (-22.2, -55.2, C(-22.2, -55.2)); b.box((q[0], q[1], q[2] + 1.55), (12.2, 2.45, 2.55), T.PALE, ch=.03); b.box((q[0], q[1], q[2] + 2.84), (12.3, 2.55, .08), shade(T.PALE, .9), ch=0); [b.box((q[0] + k * 5.6, q[1], q[2] + .15), (.4, 2.2, .35), W.DARK, ch=0) for k in (-1, 0, 1)]; b.emit()
    T.shed("Shed_Grey", -46.2, -74.0, -.45, 0.0)
    L = (.70, .69, .66, 1.); P = lambda n_, x, z, k, r, l: W.pipes(n_, (x, -z, C(x, -z)), 90.0, n=k, r=r, L=l, col=L, chocks=False)
    P("Pipe_Stack", -7.2, 46.6, (4, 3), .33, 1.7); P("Culvert_Stack_0", -4.6, 68.6, (6, 4), .40, 2.4); P("Culvert_Stack_1", -.5, 70.4, (5, 2), .40, 2.4); P("Culvert_Stack_2", -31.0, 48.4, (6, 5), .40, 2.4)
    for i, (x, z, h) in enumerate(((-1.9, 63.2, 6.75), (-25.0, 70.0, 5.95), (-28.6, 57.0, 10.55), (30.0, 60.0, 8.0))): W.flood_pole(f"Site_Pole_{i}", (x, -z, C(x, -z)), 90.0, h=h, col=(.50, .46, .42, 1.))
    s = Shape("Site_Things"); r = random.Random(4)
    for i in range(30): x, y = r.uniform(-36, 36), -r.uniform(43, 72); s.lump((x, y, g(x, y) + .02), r.uniform(.10, .30), shade(G.CLAY, r.uniform(.8, 1.15)), k=.65, seed=i, n=6, m=4)
    [s.rod((-29.8 - 1.1 * i, -50.6, C(-29.8 - 1.1 * i, -50.6) - .1), (-29.8 - 1.1 * i, -50.6, 1.55), .05, W.STEEL, 6) for i in range(9)]; [s.rod((-29.8, -50.6, z), (-38.6, -50.6, z), .045, W.STEEL, 6) for z in (.7, 1.5)]      # a rack of rails past the white box
    for x, z, a, l in ((13.4, 45.4, 5, 'sacks'), (24.6, 47.0, -4, 'blocks'), (-15.2, 45.0, 8, 'boards'), (-25.0, 46.6, 20, 'blocks'), (29.0, 55.0, 80, 'boards')): W.pallet(s, x, -z, g(x, -z), a, l, seed=int(x + 60))
    s.emit()


def main():
    clear_scene(); build_ground(); build_avenue(); build_houses(); build_yards(); build_trees(); build_lot(); T.tower("Water_Tower", *TOWER, -.46); T.van("Van", -7.42, 36.16)
    r = random.Random(12); P = [(x, FENCE_Y + r.uniform(.14, .40)) for x in [r.uniform(-39.5, 39.5) for _ in range(150)] if not -10.6 < x < 4.6]; G.weeds("Weeds_Fence", [(x, y, .03, r.uniform(.5, 1.)) for x, y in P], h=.30, seed=4); T.settle("Weeds_Fence")
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/3d/locales/gallatin_water_tower.glb"))
    print(f"\n[build_gallatin_water_tower] exporting to {out}")
    try:
        import bpy
        n = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}; print("[build_gallatin_water_tower]", len(n), "parts,", sum(n.values()), "triangles:", ", ".join(f"{k} {v}" for k, v in sorted(n.items(), key=lambda q: -q[1])[:30]))
    except ImportError: pass
    export_glb(out)


if __name__ == "__main__":
    main()
