"""meadowlark_circle — Harmony Creek Estates, Texas. vol6's bookends,
re-homed off louisiana_road (2026-09-01).

The prelude (vol6_ch0): "The sprinkler systems on Meadowlark Circle
come on at 6:12 ... lot by lot, traveling east down the block. Number
1402 goes first. Then 1408. Then 1414. Then 1420. Then 1428, which is
the Miller house, where the head on the left corner of the yard has a
hairline crack in the housing and throws water in a thin, surgical
arc that hits the sidewalk at a forty-degree angle and has, over the
past two summers, etched a faint grey stripe into the concrete." The
water tower "at the south end of Gallatin Avenue, behind the NexCorp
lot ... enclosed in a chain-link fence with green privacy screen ...
sixty-two feet tall ... HARMONY CREEK in blue block letters" with the
white NexCorp Residential Solutions van parked beside the fence.
The closing night (ch23): "The cul-de-sacs of the town ... hold. The
Geller porch light at the end of the Caldwell cul-de-sac is on. Don's
silhouette, at eleven-thirty, is at the window." The Monday-night coda
(ch2): "The streetlamps buzz at their subaudible frequency. A black
cat crosses Prairie View. In a white sedan parked at the curb, two
people ... take their shifts on a vigil."

Every "different cul-de-sac" of ch23 renders as this one — the town
is one shape repeated, which is the point of the chapter.

Coordinate frame: Blender Z-up. The street runs east-west along y=0
from past the frame at x=-80 to the bulb at x=+46 (r 9). Lots 1402..1428
line the north side west to east, 18 m apart (1414, the Hendersons, at
x=-2; Miller at 34), houses at y=19.5; three more face them on the south.
The Geller house closes the bulb's east end, facing west.
The water tower stands off to the south-east. glTF export remaps to
Godot (x, z, -y).

DRAFT 5 (2026-12-25): THE SET FOLLOWS THE PAINTINGS. Andy had painted sixteen angles over draft 3 and the boxes of
splat/land_b.py before draft 4's deep houses were in: one-storey brick ranch houses, clapboard gables, a porch on two square
posts, slate roofs, dark oaks. The paintings stay, so every house, road, kerb, lamp, tower, fence, car and tree stands again
where draft 3 and that land had them, in the shape the paint gives it:
  - `_props/deep_ranch.py`: the ranch house on draft 3's outline (measured on the paintings to a few pixels: windows, doors, lamps,
    posts and gutters are in FRONTS below, bushes in BEDS). Inside an outline everything is shallow: paint from two angles meets there.
  - The Miller house has ONE storey here, as every painting of it has. Sam's room is still upstairs in its own set (ch0 "a voice calls
    up the stairs"): draft 4 had built that floor; bring it back only together with new paintings of the house.
  - The crowns of the trees are cut out of the paintings' skies (`splat/crowns.py` -> `_props/deep_ranch_crowns.json`).
  - The NexCorp lot: a mown front, the screened fence, the white van. Draft 4's earthworks, trailer and digger were nowhere in the paint.
  - The dawn (painted) and the other views part ways in VIEW_GROUPS: a dark car on the Millers' drive and the tree-and-waves emblem on
    the tank at dawn; the Corolla, HARMONY CREEK in letters, seams and wear on the ground, Maya's bicycle and Don in the others.
Draft 6 targets: the garage wing that paintings 3 and 9 give 1420 and the Millers (they disagree with 8, 10 and 15); the bulb's
north-east house as painting 14 has it; a crape myrtle or two by the walks; rain puddles for the storm.

DRAFT 4 (2026-12-25): deep houses with garages and upper floors, the NexCorp lot at work, deep cars (`_props/deep_car.py`), sprinkler
heads that are heads (their names, spots and arcs are as they were: SprinklerFX), walks poured in slabs. The street, the walks, the
tower, the heads and the cars' bodies are still draft 4's.

DRAFT 1 (2026-09-01): five north lots + three south, the Miller
cracked head and its etched stripe, sequential sprinkler fans, HOA
mailboxes, streetlamps, the end house with Don's lit window, the
white sedan at the curb, the black cat, the water tower + NexCorp
fence + van, far bands. Draft 2: garage-door variety, the Salinas
driveway car, the creek behind the Albertsons as a far band, rain
puddles for the storm chapter.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_tube, export_glb, join_prefix
from _props.streets import EdgePath, line_path, arc_path, join_paths, make_slab_between, make_flat_polygon, drive_lines, CURB_W, WALK_W, LIP, RAMP, WING
from _props import deep_out as O, deep_site as D
from _props.deep_out import Shape, dim
from _props.deep_car import make_deep_car
from _props import deep_ranch as R
import random

ASPHALT = (0.30, 0.30, 0.32, 1.0)
CONCRETE = (0.62, 0.61, 0.58, 1.0)
LAWN = (0.34, 0.46, 0.26, 1.0)
LAWN_DRY = (0.48, 0.48, 0.30, 1.0)
HOUSE_COLS = [(0.86, 0.82, 0.72, 1.0), (0.74, 0.70, 0.62, 1.0), (0.82, 0.78, 0.70, 1.0),
              (0.68, 0.64, 0.58, 1.0), (0.80, 0.76, 0.66, 1.0), (0.78, 0.72, 0.62, 1.0),
              (0.72, 0.68, 0.60, 1.0), (0.84, 0.80, 0.70, 1.0)]
ROOF = (0.36, 0.30, 0.26, 1.0)
TRIM = (0.92, 0.90, 0.86, 1.0)
GLASS = (0.55, 0.62, 0.70, 0.55)
GLASS_LIT = (0.98, 0.86, 0.58, 0.9)
BULB_LIGHT = (1.0, 0.86, 0.58, 1.0)

BULB_X, BULB_R = 46.0, 9.0
# (2026-11-08, the Deck: "you made the neighborhood too claustrophobic";
# "the lawns are too tiny for texas lawns. texas lawns are sprawling";
# "there is a sprinkler in the middle of the sidewalk. they should be in
# lawns.") DRAFT 3 OF THE PLAN. Lots were 11 m apart with 10 m houses
# (a metre between neighbours) and 3.5 m of grass to the walk, and each
# lawn box ran 1.1 m over the sidewalk, so its sprinkler heads stood ON
# the walk. Now a Gulf-Coast tract lot: 18 m (59 ft) frontage, the house
# set back 10.5 m (34 ft) behind the sidewalk, the lawn the lot's full
# width from the walk's back edge to the house, every head inside it.
# The Henderson lot (1414) keeps its place, so its night scene stands;
# Miller (1428), the bulb and the Geller house move east with the lots.
HOUSE_Y = 19.5          # house centre off the street's centreline (was 12.5)
HOUSE_D = 8.0
WALK_BACK = 5.0         # the sidewalk's back edge (y 3.5 .. 5.0)
LOT_W = 18.0
FRONT_Y = HOUSE_Y - HOUSE_D / 2.0     # 15.5
STREET_X0 = -130.0      # the street runs on west past the frame, under the far tree band


FILLET_R = 6.0          # the curve that joins each straight curb to the bulb
HALF_W = 3.5            # the street's asphalt half-width
EDGE_D = 1.5            # curb face to the walk's back edge (curb 0.20 + walk 1.30)
DRIVE_TOP = 0.07        # flush with the walk (it was 0.03: every drive sank under the walk)
LAWN_TOP = 0.05          # a finger under the walk, with a cut edge between them (it was 1 cm over the dirt)
WING_OUT = 2.6          # the garage wing stands this far out of the house: its front is FRONT_Y, where the houses' fronts were


def _street_geometry():
    """The asphalt's edge, walked counter-clockwise: east along the south
    curb, round a fillet into the bulb, round the bulb, out through the
    north fillet and west along the north curb (pass 421)."""
    R, rf, hw = BULB_R, FILLET_R, HALF_W
    dx = math.sqrt((R + rf) ** 2 - (hw + rf) ** 2)
    xf = BULB_X - dx                                   # where the straight curb starts to turn
    a_t = math.degrees(math.atan2(hw + rf, dx))        # the fillet meets the bulb
    south_fillet = arc_path((xf, -(hw + rf)), rf, 90.0, a_t)
    bulb = arc_path((BULB_X, 0.0), R, -(180.0 - a_t), 180.0 - a_t)
    north_fillet = arc_path((xf, hw + rf), rf, -a_t, -90.0)
    return xf, south_fillet, bulb, north_fillet


XF, _SF, _BULB, _NF = _street_geometry()
EDGE = EdgePath(join_paths(line_path((STREET_X0, -HALF_W), (XF, -HALF_W)), _SF, _BULB, _NF,
                           line_path((XF, HALF_W), (STREET_X0, HALF_W))), out_right=True)


def walk_back_y(x, side):
    """The y of the walk's back edge at x, on the north (+1) or south (-1) side."""
    return EDGE.y_at_x(x, EDGE_D, side * 6.0)


DRIVE_W = 1.6           # half a drive's width at the walk; it widens to the two-car door


def garage_x(tag):
    """the middle of a lot's drive: 3.1 m east of the house's middle on the north side, 3.1 m west of it on the south"""
    n, q = dict(NORTH), dict(SOUTH)
    return n[tag] + 3.1 if tag in n else q[tag] - 3.1


def _lift(name, dz):
    try:
        import bpy
        for v in bpy.data.objects[name].data.vertices:
            v.co.z += dz
    except Exception:
        pass


def s_near(x, y):
    """how far along the street's edge the point nearest (x, y) lies"""
    best = min(range(len(EDGE.pts)), key=lambda i: math.hypot(EDGE.pts[i][0] - x, EDGE.pts[i][1] - y))
    lo, hi = EDGE.s[max(0, best - 1)], EDGE.s[min(len(EDGE.s) - 1, best + 1)]
    return min((lo + (hi - lo) * k / 60.0 for k in range(61)), key=lambda t: math.hypot(EDGE.point_at(t)[0] - x, EDGE.point_at(t)[1] - y))


# the three drives that open on the bulb: (the garage door's middle, the way it faces in degrees)
BULB_LOTS = {}


def _edge_band(S, s0, s1, cols, col, mouths, base=-0.06, step=1.0):
    """one piece of kerb or walk along the street's edge between s0 and s1. cols: [(offset, top, top in a mouth)]"""
    cuts = {s0, s1} | {t for t in EDGE.s if s0 < t < s1} | {q for m in mouths for q in (m[0] - WING, m[0], m[1], m[1] + WING) if s0 < q < s1}
    ss = sorted(cuts)
    P = [EDGE.point_at(t) for t in ss]
    N = EDGE.normals(P) if len(P) > 1 else None

    def g(t):
        k = 0.0
        for a, b in mouths:
            k = max(k, 1.0 if a <= t <= b else (t - a + WING) / WING if a - WING < t < a else (b + WING - t) / WING if b < t < b + WING else 0.0)
        return k
    V, n = [], len(cols) + 2
    for t, p, q in zip(ss, P, N):
        k = g(t)
        V += [(p[0] + q[0] * o, p[1] + q[1] * o, a * (1 - k) + b * k) for o, a, b in cols]
        V += [(p[0] + q[0] * cols[-1][0], p[1] + q[1] * cols[-1][0], base), (p[0] + q[0] * cols[0][0], p[1] + q[1] * cols[0][0], base)]
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(ss) - 1) for j in range(n)]
    F += [list(range(n))[::-1], [(len(ss) - 1) * n + j for j in range(n)]]
    S.solid(V, F, col)


def build_street():
    # the land all round, a frame: under the lots nobody sees it, and the paint would spend a seventh of its texture there
    G, g = Shape(), (0.30, 0.34, 0.22, 1.0)
    for a, b, c, d in ((-350, 350, 32.5, 350), (-350, 350, -350, -32.5), (79.5, 350, -32.5, 32.5), (-350, -129.5, -32.5, 32.5)): G.sheet([(a, c, -.04), (b, c, -.04), (b, d, -.04), (a, d, -.04)], [[0, 1, 2, 3]], g, (0, 0, 1))
    G.sheet([(42.0, -32.5, -.045), (79.5, -32.5, -.045), (79.5, 32.5, -.045), (42.0, 32.5, -.045)], [[0, 1, 2, 3]], g, (0, 0, 1)); G.sheet([(20.5, -32.5, -.045), (42.0, -32.5, -.045), (42.0, -4.0, -.045), (20.5, -4.0, -.045)], [[0, 1, 2, 3]], g, (0, 0, 1))
    G.emit("Ground_Far")
    # (pass 421, the user: "Curbs and driveways look broken or incomplete") the curb and walk are ONE path round the asphalt with
    # a curb cut at every driveway mouth. (draft 4) the walk is poured slabs with a joint every 1.5 m, the gutter pan too
    make_box("Meadowlark_Asphalt", ((STREET_X0 + XF) / 2.0, 0.0, -0.03), (XF - STREET_X0, 2 * HALF_W, 0.06), ASPHALT)
    make_flat_polygon("Meadowlark_Bulb", join_paths(_SF, _BULB, _NF), 0.0, -0.06, ASPHALT)
    mouths = []
    for side, lots in ((+1, NORTH + WEST_N), (-1, SOUTH + WEST_S)):
        for tag, hx in lots:
            gx = garage_x(tag) if tag in dict(NORTH + SOUTH) else hx + side * 3.63
            mouths.append(EDGE.mouth(gx - DRIVE_W, gx + DRIVE_W, side * 4.0))
    for t in BULB_DRIVES.values():
        a = math.radians(t)
        m = s_near(BULB_X + BULB_R * math.cos(a), BULB_R * math.sin(a))
        mouths.append((m - DRIVE_W - .1, m + DRIVE_W + .1))
    kerb, walk, pan = Shape(), Shape(), Shape()
    mid = LIP + (0.07 - LIP) * CURB_W / RAMP
    t = 0.0
    k = 0
    rnd = random.Random(5)
    while t < EDGE.length - 1e-3:
        x = EDGE.point_at(t)[0]
        step = 1.5 if x > -62 else 6.0
        u = min(EDGE.length, t + step)
        near = [m for m in mouths if m[0] - 2 < u and m[1] + 2 > t]
        g = .010 if step < 2 else 0.0
        c = dim(CONCRETE, 1.0 + rnd.uniform(-.045, .045))
        _edge_band(walk, t + g, u - g, [(CURB_W + .008, .07, mid), (RAMP, .07, .07), (CURB_W + WALK_W, .07, .07)], c, near)
        t, k = u, k + 1
    t = 0.0
    while t < EDGE.length - 1e-3:
        x = EDGE.point_at(t)[0]
        u = min(EDGE.length, t + (3.0 if x > -62 else 12.0))
        near = [m for m in mouths if m[0] - 2 < u and m[1] + 2 > t]
        g = .008 if x > -62 else 0.0
        _edge_band(kerb, t + g, u - g, [(0.0, .10, LIP), (.03, .13, LIP + .004), (CURB_W, .13, mid)], (0.56, 0.56, 0.54, 1.0), near)
        _edge_band(pan, t + g, u - g, [(-.42, .004, .004), (-.05, -.012, -.012), (0.0, -.008, -.008)], (0.46, 0.46, 0.45, 1.0), [], base=-.08)
        t = u
    walk.emit("Meadowlark_Walk")
    kerb.emit("Meadowlark_Curb")
    pan.emit("Meadowlark_Gutter")
    # centre-line dashes
    dash = Shape()
    for i in range(int((BULB_X - BULB_R - STREET_X0) / 5.5)):
        x = STREET_X0 + 2.0 + i * 5.5
        dash.box(x - 1.0, x + 1.0, -.06, .06, -.02, .006, (0.80, 0.78, 0.60, 1.0))
    dash.emit("Center_Dash")
    # what is let into a street: two manhole covers with their rings, the storm drain's mouth in the kerb, valve boxes in the walk
    m = Shape()
    for x, y in ((9.0, 1.1), (39.5, -.6)):
        m.lathe(x, y, -.05, [(.42, 0), (.42, .058), (.36, .062), (.355, .050), (.33, .050), (.325, .062), (0, .062)], (0.36, 0.36, 0.37, 1.0), 20)
        for i in range(3):
            for j in (-1, 1): m.box(x - .20 + i * .20 - .05, x - .20 + i * .20 + .05, y + j * .13 - .035, y + j * .13 + .035, .0, .022, (0.28, 0.28, 0.29, 1.0))
    for x, y in ((21.6, -3.5), (-29.0, 3.5)):
        q = 1 if y > 0 else -1
        m.box(x - .75, x + .75, y - .03 * q, y + .02 * q, -.02, .10, (0.10, 0.10, 0.11, 1.0))
        m.box(x - .85, x + .85, y - .01 * q, y + .55 * q, .10, .165, dim(CONCRETE, .94))
        for i in range(6): m.box(x - .55 + i * .20, x - .50 + i * .20, y - .40 * q, y - .06 * q, -.02, .016, (0.24, 0.24, 0.25, 1.0))
    for x, y in ((3.0, 4.55), (21.0, 4.5), (-16.5, 4.6), (2.0, -4.55)):
        m.box(x - .19, x + .19, y - .13, y + .13, .03, .084, dim(CONCRETE, .82)); m.box(x - .15, x + .15, y - .09, y + .09, .03, .092, (0.40, 0.42, 0.42, 1.0))
    m.emit("Wear_Street_Ironwork")
    # the seams a crew has run over the asphalt's cracks: narrow ribbons, wandering, never straight
    T, rnd = Shape(), random.Random(17)

    def seam(x, y, a, L, w=.030):
        P = []
        n = max(3, int(L / .55))
        for i in range(n + 1):
            P.append((x, y))
            a += rnd.uniform(-.38, .38)
            x, y = x + math.cos(a) * L / n, y + math.sin(a) * L / n
        for (p, q) in zip(P, P[1:]):
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            u, v = (q[0] - p[0]) / d, (q[1] - p[1]) / d
            k = w * rnd.uniform(.7, 1.3)
            c = [(p[0] - u * .01 - v * k, p[1] - v * .01 + u * k), (q[0] + u * .01 - v * k, q[1] + v * .01 + u * k), (q[0] + u * .01 + v * k, q[1] + v * .01 - u * k), (p[0] - u * .01 + v * k, p[1] - v * .01 - u * k)]
            if all((abs(m[1]) < 2.95 and m[0] < 38) or math.hypot(m[0] - BULB_X, m[1]) < 8.4 for m in c): T.prism(c, "z", -.02, .005, (0.20, 0.20, 0.21, 1.0))
    road = lambda x, y: (abs(y) < 3.02 and x < 38.2) or math.hypot(x - BULB_X, y) < 8.5
    for i in range(34): seam(-47 + i * 2.55 + rnd.uniform(-.7, .7), rnd.choice((-2.9, -2.9, -.4)), math.pi / 2 + rnd.uniform(-.3, .3), rnd.uniform(3.0, 5.8))
    for i in range(17): seam(-47 + i * 5.0 + rnd.uniform(-1, 1), rnd.choice((-1.75, 1.7, .32)), rnd.uniform(-.06, .06), rnd.uniform(4, 6.5), w=.022)
    for i in range(9):
        a = 2 * math.pi * i / 9 + .2
        seam(BULB_X + 1.0 * math.cos(a), 1.0 * math.sin(a), a, 7.6)
    for i in range(9):
        a = 2 * math.pi * i / 9 + .5
        seam(BULB_X + 5.3 * math.cos(a), 5.3 * math.sin(a), a + math.pi / 2, 3.4, w=.024)
    seam(BULB_X + 2.4, -1.5, math.pi / 2, 4.0); seam(BULB_X - 3.6, -2.0, math.pi / 2 + .3, 5.0)
    O.scatter_tones(T, road, (-48, 55, -9, 9), 2600, .0012, ASPHALT, seed=3, size=(.22, .72), k=(.86, 1.12))
    for i in range(200):                                       # grit and twigs, thickest by the gutter
        x = rnd.uniform(-45, 54)
        y = rnd.choice((-1, 1)) * (3.0 - abs(rnd.gauss(0, 1.1))) if x < 37 else rnd.uniform(-8, 8)
        if not road(x, y): continue
        g = rnd.uniform(.010, .026)
        if i % 5: T.blob((x, y, g * .3), (g, g * rnd.uniform(.6, 1), g * .7), dim(CONCRETE, rnd.uniform(.5, .95)), rnd, .3, 0)
        else:
            a = rnd.uniform(0, 6.28)
            T.tube([(x, y, .008), (x + .07 * math.cos(a), y + .07 * math.sin(a), .014), (x + .15 * math.cos(a + .3), y + .15 * math.sin(a + .3), .008)], .0065, (.30, .23, .17, 1.), 3)
    T.emit("Wear_Street_Seams")
    # streetlamps that buzz at their subaudible frequency
    for li, lx in enumerate((-40.0, -4.0, 30.0)): R.make_cobra_lamp(f"Streetlamp_{li}_Pole", lx, -4.9)
    for li, lx in enumerate((-60.0, -90.0, -105.0, -120.0)): R.make_cobra_lamp(f"Streetlamp_W{li}_Pole", lx, -4.9)
    # the black cat crossing Prairie View
    c = Shape().at(5.0, -1.4, 0.0)
    fur, rnd = (0.06, 0.06, 0.07, 1.0), random.Random(7)
    c.blob((0, 0, .215), (.20, .072, .080), fur, rnd, .04, 2)
    c.blob((-.13, 0, .235), (.085, .070, .085), fur, rnd, .04, 1)
    c.blob((-.255, 0, .315), (.062, .052, .050), fur, rnd, .03, 2)
    for sg in (-1, 1):
        c.lathe(-.250, sg * .030, .345, [(.022, 0), (0, .048)], fur, 5)
        for x, f in ((-.14, .05 * sg), (.13, -.05 * sg)): c.tube([(x, sg * .035, .20), (x + f * .6, sg * .036, .10), (x + f, sg * .036, .012), (x + f - .03, sg * .036, .008)], [.030, .018, .014, .012], fur, 5)
    c.emit("Black_Cat_Body")
    make_tube("Black_Cat_Tail", [(5.17, -1.4, .24), (5.28, -1.4, .27), (5.37, -1.41, .36), (5.39, -1.42, .47)], 0.016, fur, segments=6)


NORTH = [("Lot1402", -38.0), ("Lot1408", -20.0), ("Lot1414", -2.0), ("Lot1420", 16.0), ("Miller", 34.0)]
SOUTH = [("Caldwell", -24.0), ("Salinas", -6.0), ("Kowalski", 12.0)]   # east of Kowalski: the NexCorp lot
WEST_N = [("Block_1396", -56.0), ("Block_1390", -74.0), ("Block_1384", -92.0), ("Block_1378", -110.0)]     # the block runs on past the frame
WEST_S = [("Block_S1", -42.0), ("Block_S2", -60.0), ("Block_S3", -78.0), ("Block_S4", -96.0), ("Block_S5", -114.0)]
GELLER_X = BULB_X + BULB_R + 1.5 + 8.0 + HOUSE_D / 2.0     # past the bulb's walk and its own lawn
GELLER_FRONT = GELLER_X - HOUSE_D / 2.0                     # x 64.5
BULB_DRIVES = {"Bulb_NE": 34.3, "Bulb_SE": -58.9}          # where each drive meets the bulb, degrees

# WHAT THE PAINTINGS HAVE ON EACH FRONT (measured on the wall's plane with splat's spot.py; u to the right as you look at the
# house): windows (u0, u1, sill, head, lit, bars), shutters, door, garage, coach lamps
FRONTS = {
    "Miller": dict(posts=(.70, 3.20), wins=((-4.42, -2.33, .95, 2.32, True, (.414, .776)), (-1.59, .03, .90, 2.28, True, (.5,)), (3.73, 4.40, .70, 2.05, False, ())), shutters=((.08, .48),), door=(1.93, 2.60), lamps=(-2.10, 1.52, 2.95)),
    "Lot1420": dict(wins=((-4.80, -2.65, .97, 2.22, True, (.34, .66)), (-1.50, .38, .97, 2.22, True, (.5,))), shutters=((-2.55, -2.20), (-1.98, -1.58)), door=(1.55, 2.42), garage=(2.62, 4.48), lamps=(1.24, 4.68)),
    "Lot1414": dict(wins=((-4.40, -2.60, .95, 2.24, True, (.5,)), (-2.00, -.30, .95, 2.24, True, (.5,))), door=(.30, 1.10), garage=(1.62, 4.40), lamps=(1.34, 4.68)),
    "Lot1408": dict(wins=((-4.50, -2.70, .95, 2.24, True, (.5,)), (-1.70, .10, .95, 2.24, True, (.5,))), shutters=((-4.92, -4.58), (-2.62, -2.28)), door=(1.50, 2.36), garage=(2.62, 4.48), lamps=(1.10, 4.68)),
    "Lot1402": dict(wins=((-4.40, -2.60, .95, 2.24, False, (.5,)), (-1.80, .00, .95, 2.24, True, (.5,))), door=(1.50, 2.36), garage=(2.62, 4.48), lamps=(1.10, 4.68)),
    "Kowalski": dict(wins=((-3.95, -2.81, .87, 2.26, True, (.5,)), (-1.39, .63, .90, 2.25, True, (.34, .66))), shutters=((-4.39, -4.00), (-2.76, -2.40)), door=(1.48, 2.16), lamps=(1.12, 4.55)),
    "Salinas": dict(wins=((-4.40, -2.60, .95, 2.24, True, (.5,)), (-1.70, .10, .95, 2.24, True, (.5,))), door=(1.50, 2.36), garage=(2.62, 4.48), lamps=(1.10, 4.68)),
    "Caldwell": dict(wins=((-4.40, -2.60, .95, 2.24, True, (.5,)), (-1.70, .10, .95, 2.24, True, (.5,))), shutters=((-4.80, -4.48),), door=(1.50, 2.36), garage=(2.62, 4.48), lamps=(1.10, 4.68)),
}
# the bushes under the windows: (u, how far out of the wall, radius, height)
BEDS = {
    "Miller": ((-5.05, .62, .42, .72), (-4.20, .72, .58, 1.05), (-3.25, .66, .60, 1.12), (-2.10, .68, .66, 1.12), (-1.05, .70, .52, 1.00), (-.10, .66, .52, .95)),
    "Lot1420": ((-4.55, .60, .50, .85), (-3.55, .60, .42, .72), (-2.10, .62, .48, .80), (-1.20, .62, .45, .78), (-.35, .60, .42, .72), (4.62, .60, .42, .85)),
    "Lot1414": ((-4.5, .6, .45, .8), (-3.5, .6, .5, .85), (-2.4, .6, .42, .7), (-1.2, .6, .45, .8), (4.75, .55, .40, .9)),
    "Lot1408": ((-4.5, .6, .45, .8), (-3.2, .6, .5, .85), (-1.6, .6, .42, .7), (-.6, .6, .45, .8), (4.75, .55, .40, .9)),
    "Lot1402": ((-4.5, .6, .45, .8), (-3.2, .6, .5, .85), (-1.2, .6, .45, .8)),
    "Kowalski": ((-4.45, .62, .50, .90), (-3.50, .60, .42, .75), (-1.90, .62, .45, .80), (-1.05, .62, .42, .78), (-.25, .62, .42, .75), (.45, .60, .36, .70)),
    "Salinas": ((-4.5, .6, .5, .9), (-3.5, .6, .45, .8), (-2.2, .6, .45, .8), (-1.0, .6, .45, .8)),
    "Caldwell": ((-4.5, .6, .5, .9), (-3.2, .6, .45, .8), (-1.4, .6, .45, .8)),
}


def _front_frame(cx, cy, z0, front):
    """a house's own frame (u to the right as you look at its front, v out of it, z) -> the world; deep_out._house_frame, here so that the
    audits, which stand in for the kits, can walk the whole builder"""
    t = math.radians({"+X": 0.0, "+Y": 90.0, "-X": 180.0, "-Y": -90.0}.get(front, front))
    c, k = math.cos(t), math.sin(t)
    return lambda p: (cx - k * p[0] + c * p[1], cy + c * p[0] + k * p[1], z0 + p[2])


def _paver(S, pts0, pts1, rows, top, col=CONCRETE, seed=1):
    """a path poured in slabs: pts0 -> pts1 are its two ends (left, right), rows slabs long, a joint between"""
    L = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows - .004
        a, b, c, d = L(pts0[0], pts1[0], t0), L(pts0[1], pts1[1], t0), L(pts0[1], pts1[1], t1), L(pts0[0], pts1[0], t1)
        S.prism([a, b, c, d], "z", -.06, top, col)


def _bed(S, frame, hv, spots, seed, x0=None, x1=None):
    """mulch and bushes along a house's front. The painter laid them on the wall itself (their feet are on its foot line): so they stay close to it"""
    T = S.sub(frame)
    if x0 is None: x0, x1 = min(q[0] - q[2] for q in spots) - .1, max(q[0] + q[2] for q in spots if q[0] < 1.2) + .1
    n = 12
    T.prism([(x0, hv)] + [(x0 + (x1 - x0) * k / n, hv + .62 + .04 * math.sin(k * 1.7 + seed)) for k in range(n + 1)] + [(x1, hv)], "z", -.05, .075, O.MULCH)
    for k, (u, v, r, h) in enumerate(spots):
        R.make_bush(T, u, hv + .33, r * 1.06, h, z0=.02, seed=seed * 17 + k, deep=.31, flowers=6 if (k + seed) % 3 == 1 else 0)


def build_house(tag, hx, side, i):
    """one lot (draft 5): the ranch house of the paintings on the simple set's own outline, its lawn from the walk's cut edge to the
    wall, the drive from the walk to the wall, the bushes under the windows, the mailbox at the walk"""
    f, front = side, "-Y" if side > 0 else "+Y"
    gx = garage_x(tag)
    frame = _front_frame(hx, f * HOUSE_Y, 0.0, front)
    R.make_ranch(tag, hx, f * HOUSE_Y, front, porch=(.5, 3.5), brick=dim(R.BRICK, (.96, 1.04, 1.0, .92)[i % 4]), siding=dim(R.SIDING, (1.0, .94, 1.05)[i % 3]),
                         backs=((-3.6, -2.2, 1.0, 2.2, False), (-.6, 1.3, .30, 2.2, False), (2.6, 3.9, 1.0, 2.2, False)), **{'posts': (.75, 3.25), **FRONTS[tag]})
    n = 12
    xs = [hx - LOT_W / 2.0 + LOT_W * k / n for k in range(n + 1)]
    front_y = f * FRONT_Y
    R.make_lawn(f"{tag}_Lawn", [(x, walk_back_y(x, f) + f * .045) for x in xs], [(x, front_y) for x in xs], LAWN_TOP, LAWN)
    fl, bl = drive_lines(EDGE, gx - DRIVE_W, gx + DRIVE_W, f * (FRONT_Y - .06), f * 6.0)
    make_slab_between(f"{tag}_Driveway", fl, bl, DRIVE_TOP, -.06, CONCRETE)
    Y, rnd = Shape(), random.Random(i * 7 + 3)
    _bed(Y, frame, HOUSE_D / 2, BEDS[tag], i + 1)
    if tag == "Miller":                                        # the two pots by the front door
        for u, v, r in ((.98, .74, .30), (2.93, .55, .27)):
            x, y, _ = frame((u, HOUSE_D / 2 + v, 0))
            Y.lathe(x, y, .24, [(r * .55, 0), (r * .80, .30), (r * .86, .31), (r * .86, .36), (r * .74, .36), (r * .72, .33), (0, .33)], (.30, .24, .21, 1.), 12)
            R.make_bush(Y, x, y, r * 1.15, .62, z0=.52, seed=int(u * 10), flowers=8 if u > 2 else 0)
    Y.emit(f"{tag}_Yard")
    mx = hx + 5.2
    O.make_mailbox(f"{tag}_Mailbox", mx, walk_back_y(mx, f) + f * .10, -90.0 if f > 0 else 90.0, z0=.055, flag=False)
    return frame


def _bulb_house(tag, cx, cy, deg, i, drive):
    """a house of the tract's plan turned to the bulb, its drive straight out to the bulb's walk"""
    frame = _front_frame(cx, cy, 0.0, deg)
    R.make_ranch(tag, cx, cy, deg, w=11.0, plate=2.94, chimney=-3.96, wins=((-4.60, -3.0, .95, 2.24, True, (.5,)), (-2.35, -.75, .95, 2.24, True, (.5,))), door=(.36, 1.20), garage=(2.25, 5.0), lamps=(1.62, 5.22),
                         posts=(-.38, 1.92), porch=(-.62, 2.16), backs=((-3.6, -2.2, 1.0, 2.2, False), (1.6, 3.0, 1.0, 2.2, False)), brick=dim(R.BRICK, 1.03), detail=1, step=False)
    D_ = Shape()
    # its far end follows the walk's back edge, so that nothing of the lawn shows between
    r = BULB_R + CURB_W + WALK_W - .02
    a, b = frame((3.63 - DRIVE_W, 3.96, 0)), frame((3.63 + DRIVE_W, 3.96, 0))
    v = frame((0, 1, 0))
    v = (v[0] - frame((0, 0, 0))[0], v[1] - frame((0, 0, 0))[1])

    def out(p):
        t = drive * .6
        for _ in range(40):
            q = (p[0] + v[0] * t, p[1] + v[1] * t)
            t += (math.hypot(q[0] - BULB_X, q[1]) - r) * .8
        return (p[0] + v[0] * t, p[1] + v[1] * t)
    D_.prism([a[:2], b[:2], out(b), out(a)], "z", -.06, DRIVE_TOP, CONCRETE)
    D_.emit(f"{tag}_Driveway")
    Y = Shape()
    _bed(Y, frame, 4.0, ((-4.9, .6, .48, .85), (-3.6, .6, .45, .8), (-2.6, .6, .42, .75), (-1.5, .6, .45, .8)), i, -5.4, -.9)
    Y.emit(f"{tag}_Yard")
    m = frame((1.03, 4.0 + drive + .2, 0))
    O.make_mailbox(f"{tag}_Mailbox", m[0], m[1], math.degrees(math.atan2(-m[1], BULB_X - m[0])), z0=.05, flag=False)
    return frame


def build_lots():
    # north side: 1402 .. 1428 west to east; Miller is 1428, nearest the bulb
    # (2026-11-08) 18 m lots; 1414 (the Hendersons) keeps x -2
    for i, (tag, hx) in enumerate(NORTH): build_house(tag, hx, +1, i)
    for i, (tag, hx) in enumerate(SOUTH): build_house(tag, hx, -1, 5 + i)
    # the block runs on past the frame: the same house, seen small
    for f, lots in ((1, WEST_N), (-1, WEST_S)):
        for i, (tag, hx) in enumerate(lots):
            S = Shape()
            R.make_ranch(tag, hx, f * HOUSE_Y, "-Y" if f > 0 else "+Y", w=11.0, plate=2.94, wins=((-4.5, -3.0, .95, 2.24, i % 2 == 0, (.5,)), (-2.2, -.7, .95, 2.24, True, (.5,))), door=(.36, 1.20), garage=(2.25, 5.0), lamps=(1.62,),
                         posts=(-.38, 1.92), porch=(-.62, 2.16), chimney=-3.96, detail=1, step=False, S=S, brick=dim(R.BRICK, (1.0, .92, 1.06)[i % 3]))
            gx = hx + f * 3.63
            S.box(gx - 1.6, gx + 1.6, f * 5.0, f * 15.5, -.06, DRIVE_TOP, CONCRETE)
            S.box(hx - LOT_W / 2, hx + LOT_W / 2, f * 5.045, f * 15.5, -.06, LAWN_TOP, LAWN)
            O.make_mailbox("", gx - f * 2.6, f * 5.2, -90.0 * f, z0=.05, flag=False, S=S)
            for k in range(3): O.make_shrub("", hx - f * (4.6 - k * 1.5), f * 14.9, .45, .8, z0=.04, seed=i * 5 + k, detail=0, S=S)
            S.emit(tag)
    # the car Sammy will drive to school, in the Salinas driveway
    # (2026-11-08) on the drive (garage at hx - 3.1), its tail at the walk
    _car("Salinas_Car", -9.1, -7.4, 4.4, (0.72, 0.73, 0.72, 1.0), "suv", "Y", **SUV)
    # the Geller house at the END of the cul-de-sac, facing down the street (west) across the bulb and its own lawn: porch light
    # ON, Don at the lit window. The paintings have the porch in the middle, a window with shutters each side, and a small gable
    # over the one on the left: Don sits at that one (y 2.9)
    fr = _front_frame(GELLER_X, 0.0, 0.0, "-X")
    R.make_ranch("Geller", GELLER_X, 0.0, "-X", posts=(-.92, 1.53), porch=(-1.15, 1.76), door=(-.41, .41), side_lite=(.50, 1.13), lamps=(-.69,), cross=(-4.75, -1.35, 3.95),
                      wins=((-3.57, -2.21, .98, 2.38, True, (.5,)), (2.53, 3.72, 1.00, 2.36, True, (.5,))), shutters=((-4.02, -3.62), (-2.16, -1.80), (2.06, 2.47), (3.78, 4.18)), backs=((-3.6, -2.2, 1.0, 2.2, False), (2.2, 3.6, 1.0, 2.2, False)))
    Y = Shape()
    _bed(Y, fr, 4.0, ((-4.75, .62, .45, .80), (-3.75, .62, .42, .72), (-2.75, .62, .50, .85), (-1.75, .70, .45, .90)), 4, -5.2, -1.2)
    _bed(Y, fr, 4.0, ((2.05, .70, .42, .80), (2.95, .62, .36, .60), (4.40, .66, .55, 1.00)), 6, 1.65, 5.0)
    Y.emit("Geller_Yard")
    lawn_x0 = BULB_X + BULB_R + 1.5
    # the lawns round the bulb: one, from the walk's cut edge out to the back fences
    A = [math.radians(-80.0 + 186.0 * k / 72.0) for k in range(73)]
    r = BULB_R + CURB_W + WALK_W + .045
    far = lambda t: min((34.0 / math.cos(t)) if math.cos(t) > 1e-6 else 3.0 / -math.cos(t) if math.cos(t) < -1e-6 else 1e9, (23.5 if math.sin(t) < 0 else 33.0) / max(1e-6, abs(math.sin(t))))
    R.make_lawn("Geller_Lawn", [(BULB_X + r * math.cos(t), r * math.sin(t)) for t in A], [(BULB_X + far(t) * math.cos(t), far(t) * math.sin(t)) for t in A], LAWN_TOP, LAWN)
    W = Shape()
    _paver(W, ((lawn_x0 - .02, .6), (lawn_x0 - .02, -.6)), ((GELLER_FRONT - 1.8, .6), (GELLER_FRONT - 1.8, -.6)), 5, DRIVE_TOP, seed=2)
    W.emit("Geller_Walk")
    _bulb_house("Bulb_NE", 60.0, 19.0, 234.0, 1, 9.0)
    _bulb_house("Bulb_SE", 63.5, -17.6, 131.0, 2, 9.5)
    # Don, sitting at the window with a small glass of water: before the lit curtain, against the glass (a painted window is shut:
    # there he is only in the night views, which are not painted)
    x, y, dark = GELLER_FRONT - .035, 2.9, (0.10, 0.10, 0.12, 1.0)
    d = Shape()
    d.prism([(y - .26, .99), (y - .27, 1.16), (y - .21, 1.33), (y - .07, 1.40), (y - .06, 1.46), (y + .06, 1.46), (y + .07, 1.40), (y + .21, 1.33), (y + .27, 1.16), (y + .26, .99)], "u", x, x + .02, dark)
    d.emit("Don_Silhouette")
    d = Shape()
    d.prism([(y + .092 * math.cos(t), 1.565 + .118 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(14)]], "u", x, x + .02, dark)
    d.emit("Don_Silhouette_Head")
    d = Shape()                                              # in his raised hand, at the edge of the shape he makes
    d.prism([(y - .24, 1.05), (y - .33, 1.09), (y - .33, 1.13), (y - .24, 1.14)], "u", x, x + .02, dark); d.cyl(x + .01, y - .315, 1.07, 1.175, .030, (0.80, 0.86, 0.90, 0.7), 10)
    d.emit("Don_Water_Glass")


def build_yards():
    """Behind and between the houses: the back lawns, the board fences and the trees where the paintings have them, and past the back
    fences the next streets, one house shape repeated, out to the woods."""
    x0, x1 = -130.0, 21.5
    make_box("North_Back_Lawns", ((x0 + 43.0) / 2.0, 24.2, -.005), (43.0 - x0, 17.4, .10), LAWN)
    make_box("South_Back_Lawns", ((x0 + x1) / 2.0, -24.2, -.005), (x1 - x0, 17.4, .10), LAWN)
    # the open lot east of the Kowalskis' (the NexCorp lot's front): mown grass from the walk's back edge to the screen
    xs = [21.0 + (54.0 - 21.0) * k / 60.0 for k in range(61)]
    edge = lambda x: walk_back_y(x, -1) - .045 if x < 45.0 else -math.sqrt(max(1.0, (BULB_R + CURB_W + WALK_W + .045) ** 2 - (x - BULB_X) ** 2))
    near = [(x, edge(x)) for x in xs if x <= 47.9]
    R.make_lawn("NexCorp_Front_Lawn", near, [(x, -33.0) for x, _ in near], LAWN_TOP, LAWN)
    make_box("NexCorp_East_Lawn", (55.0, -26.4, -.005), (14.2, 5.9, .10), LAWN)
    F = Shape()
    for x in (-29.0, -11.0, 7.0): O.make_board_fence("", (x - 4.0, 20.0), (x + 4.0, 20.0), seed=int(x) + 40, S=F, detail=1)
    O.make_board_fence("", (21.0, 20.0), (29.0, 20.0), seed=65, S=F, detail=1); O.make_board_fence("", (39.2, 20.0), (50.0, 26.0), seed=66, S=F, detail=1)
    for x in (-15.0, 3.0): O.make_board_fence("", (x + 4.0, -20.0), (x - 4.0, -20.0), seed=int(x) + 70, S=F, detail=1)
    O.make_board_fence("", (21.5, -20.0), (17.2, -20.0), seed=71, S=F, detail=1); O.make_board_fence("", (21.5, -33.0), (21.5, -20.0), seed=72, S=F, detail=1)
    F.emit("Side_Fences")
    B = Shape()
    O.make_board_fence("", (-130.0, 33.0), (-40.0, 33.0), seed=1, detail=0, S=B); O.make_board_fence("", (-40.0, 33.0), (80.0, 33.0), seed=2, detail=0, S=B)
    O.make_board_fence("", (80.0, 33.0), (80.0, -23.5), seed=3, detail=0, S=B); O.make_board_fence("", (80.0, -23.5), (62.0, -23.5), seed=4, detail=0, S=B)
    O.make_board_fence("", (-40.0, -33.0), (-130.0, -33.0), seed=5, detail=0, S=B); O.make_board_fence("", (30.0, -33.0), (-40.0, -33.0), seed=6, detail=0, S=B)
    O.make_board_fence("", (74.0, 5.0), (80.0, 5.0), seed=8, detail=0, S=B); O.make_board_fence("", (74.0, -5.0), (80.0, -5.0), seed=9, detail=0, S=B)
    B.emit("Back_Fences")
    T = Shape()
    # the yard trees: the first sixteen where the simple set had them, ten where the lines from two to five paintings cross
    for i, c in enumerate(R.crowns()): R.make_hull_tree(T, *c, seed=300 + i)
    T.emit("Yard_Trees")
    B = Shape()
    for k, (x, y, r, h) in enumerate(YARD_BUSHES): R.make_bush(B, x, y, r, h, z0=.03, seed=90 + k, flowers=5 if k % 3 == 0 else 0)
    B.emit("Yard_Bushes")
    # the next streets: their backs, a storey or two over the fences
    S = Shape()
    rnd = random.Random(4)
    row = [(-118 + i * 18.2, 46 + i % 2, "+Y", i % 4 == 1) for i in range(11)] + [(-116 + i * 18.4, -46 - i % 2, "-Y", i % 4 == 2) for i in range(8)] + [(93, 40 - i * 18, "+X", i % 3 == 1) for i in range(5)]
    for x, y, fr, tall in row:
        zs = ((.95, 2.15), (3.60, 4.80)) if tall else ((.95, 2.15),)
        R.make_ranch("", x, y, fr, w=11.0, plate=5.44 if tall else 2.94, tall=tall, chimney=-3.96, detail=0, pipes=False, S=S, brick=dim(R.BRICK, rnd.uniform(.9, 1.1)), siding=dim(R.SIDING, rnd.uniform(.9, 1.1)),
                     backs=[(a * 11 - .75, a * 11 + .75, z, q, rnd.random() < .25) for z, q in zs for a in (-.34, -.12, .14, .36)])
    S.emit("Next_Streets")


# x, y, radius, height
YARD_BUSHES = ((10.1, 17.3, .85, 2.3), (8.7, 19.0, .60, 1.1), (3.9, 16.8, .62, 1.25), (4.2, 15.7, .42, .85), (21.9, 16.6, .60, 1.15), (21.7, 15.2, .55, 1.0), (39.1, 15.0, .42, .95),
               (6.4, -16.6, .80, 1.9), (7.4, -15.0, .40, .75), (18.4, -17.4, .80, 2.2), (17.9, -15.6, .55, 1.0), (19.8, -18.9, .60, 1.25), (22.3, -20.8, .55, 1.0), (39.6, 21.0, .75, 1.3))


def build_sprinklers():
    """6:12. Lot by lot, traveling east. The spray is PARTICLES (SprinklerFX), spawned at every Sprinkler_Head_* from the arc in
    its name: _a<from>_<to>, degrees counter-clockwise from +X (east) in the builder's frame. Four heads to a lawn west of the
    drive and one east of it (2026-09-24, 2026-11-08): the names, the spots and the arcs stay as they are.
    (draft 4) each head is an impact rotor on its riser, 16 cm out of the grass; it was a six-sided stub 6 cm high."""
    dark, brass = (0.20, 0.21, 0.20, 1.0), (0.66, 0.54, 0.30, 1.0)
    for i, (_tag, hx) in enumerate(NORTH[:4]):
        gx0, gx1 = hx - LOT_W / 2.0 + 0.4, hx + 1.2     # the grass, west of the driveway
        gy0, gy1 = WALK_BACK + 0.15, FRONT_Y - 1.1       # walk to the shrub line
        heads = ((gx0 + 0.5, gy0 + 0.45, 0, 115),        # SW corner: east -> north
                 (gx1 - 0.5, gy0 + 0.45, 65, 180),       # SE corner: north -> west
                 (gx0 + 0.5, gy1 - 0.5, 270, 360),       # NW corner: south -> east
                 ((gx0 + gx1) / 2.0, gy1 - 0.45, 185, 355),   # by the house: toward the street
                 (hx + 6.8, gy0 + 0.45, 0, 180))         # the strip east of the drive
        for k, (sx, sy, a0, a1) in enumerate(heads):
            S = Shape().at(sx, sy, 0.0, math.radians((a0 + a1) / 2.0))
            S.lathe(0, 0, 0, [(.062, -.03), (.062, .058), (.050, .066), (.030, .066), (.030, .155), (.040, .160), (.040, .185), (.022, .200), (0, .205)], [dark, dark, dark, dark, dark, brass, brass, brass, brass], 10)
            S.tube([(.015, 0, .175), (.085, 0, .215)], [.017, .012], brass, 6)
            S.box(-.085, .03, -.012, .012, .205, .222, brass); S.box(-.095, -.070, -.018, .018, .195, .235, brass)
            S.emit(f"Sprinkler_Head_{i}_{k}_a{a0}_{a1}")
    # the Miller head, "on the left corner of the yard" (the west front corner, as you face the house from the street), cracked
    # housing, in the grass, half a metre behind the walk it etches. A gear rotor: the can in the ground with its collar, the
    # riser up out of it, the turret with its nozzle turned to the walk, and THE CRACK, open down the riser from the collar
    mx, my = NORTH[4][1] - LOT_W / 2.0 + 0.9, WALK_BACK + 0.5
    S = Shape().at(mx, my, 0.0, math.radians(-126.0))    # its nozzle looks at the stripe
    S.lathe(0, 0, 0, [(.072, -.04), (.072, .052), (.078, .056), (.078, .076), (.060, .082), (.044, .082), (.042, .205), (.056, .212), (.058, .272), (.050, .286), (.018, .290), (0, .290)], [dark, dark, (.16, .17, .16, 1.), dark, dark, dark, (.16, .17, .16, 1.), dark, (.16, .17, .16, 1.), dark, dark], 20)
    for k in range(12):
        t = 2 * math.pi * k / 12
        S.at(.058 * math.cos(t), .058 * math.sin(t), .215, t).box(-.002, .005, -.005, .005, 0, .052, dark)               # the turret's ribs
    S.tube([(.045, 0, .240), (.074, 0, .250)], [.018, .014], (.30, .31, .30, 1.), 8)
    S.lathe(0, 0, .286, [(.030, 0), (.030, .010), (0, .010)], (.42, .34, .24, 1.), 12)
    S.emit("Miller_Cracked_Head")
    S = Shape().at(mx, my, 0.0, math.radians(-126.0 + 38.0))
    zig = [(-.004, .205), (.003, .180), (-.005, .160), (.004, .138), (-.003, .118), (.004, .098), (0.0, .082)]
    S.tube([(.0425, y, z) for y, z in zig], .0042, (0.05, 0.05, 0.05, 1.0), 4)
    S.tube([(.0425, zig[2][0], zig[2][1]), (.041, .013, .148), (.039, .019, .141)], .0032, (0.05, 0.05, 0.05, 1.0), 4)
    S.emit("Miller_Sprinkler_Crack")
    # what it has made: soft ground round it, a wet place on the walk, and over two summers "a faint grey stripe"
    wob = lambda c, a, b, n, sd: [(c[0] + a * (1 + .10 * math.sin(3 * t + sd) + .06 * math.sin(5 * t + 2 * sd)) * math.cos(t), c[1] + b * (1 + .12 * math.sin(2 * t + sd) + .07 * math.sin(7 * t)) * math.sin(t)) for t in [2 * math.pi * k / n for k in range(n)]]
    S = Shape()
    S.prism(wob((mx, my), .17, .15, 20, 1), "z", .02, LAWN_TOP + .008, (.30, .24, .19, 1.))
    rnd = random.Random(3)
    for k in range(9): S.blob((mx + rnd.uniform(-.17, .17), my + rnd.uniform(-.14, .14), LAWN_TOP + .012), (.014, .012, .009), (.46, .42, .36, 1.), rnd, .2, 0)
    S.emit("Miller_Head_Mud")
    S = Shape(); S.prism(wob((mx - .9, 4.25), .34, .17, 26, 2), "z", .06, .0716, (0.50, 0.52, 0.56, 1.0)); S.emit("Miller_Arc_Splash")
    S = Shape(); S.prism([(mx - .9 + x, 4.25 + y) for x, y in ((-.31, -.030), (-.12, -.052), (.10, -.048), (.31, -.020), (.29, .034), (.08, .052), (-.14, .046), (-.30, .024))], "z", .06, .0730, (0.42, 0.42, 0.41, 1.0)); S.emit("Sidewalk_Etch_Stripe")
    # grass: thick round the cracked head, where the camera kneels
    clear = lambda x, y: math.hypot(x - mx, y - my) > .13
    spots = []
    for _ in range(700):
        a, q = rnd.uniform(0, 6.28), 1.9 * rnd.random() ** .7
        x, y = mx + q * math.cos(a), my + q * math.sin(a)
        if y > WALK_BACK + .06: spots.append((x, y, LAWN_TOP - .006, rnd.uniform(.55, 1.15)))
    O.make_grass_tufts("Wear_Miller_Blades", [q for q in spots if clear(q[0], q[1])], seed=5)
    # the unevenness of the lawns, the dead leaves, the cracks: for the views that are not painted (a painting brings its own)
    B = Shape()
    for tag, hx in NORTH + SOUTH:
        f = 1 if (tag, hx) in NORTH else -1
        gx = garage_x(tag)
        yard = lambda x, y: abs(x - gx) > 2.0 and 5.2 < abs(y) < 14.0 and abs(x - hx) < 8.9 and (tag != "Miller" or abs(y) > walk_back_y(x, 1) + .15)
        O.scatter_tones(B, yard, (hx - 9, hx + 9, *sorted((f * 5, f * 14.2))), 220, LAWN_TOP + .0012, LAWN, seed=int(hx) + 99, size=(.30, .85), k=(.86, 1.12))
    # leaves the oaks have dropped on the walk and in the gutter
    for _ in range(120):
        f = rnd.choice((1, 1, -1))
        x, y = rnd.uniform(-34, 33), f * rnd.choice((rnd.uniform(3.75, 4.95), rnd.uniform(3.15, 3.46), rnd.uniform(4.6, 4.98)))
        z = .073 if abs(y) > 3.7 else -.004
        a, k = rnd.uniform(0, 6.28), rnd.uniform(.022, .042)
        c, s_ = math.cos(a), math.sin(a)
        P = [(x + c * k, y + s_ * k, z + .006), (x - s_ * k * .45, y + c * k * .45, z + .013), (x - c * k, y - s_ * k, z + .005), (x + s_ * k * .45, y - c * k * .45, z + .001)]
        B.sheet(P, [[0, 1, 2, 3]], rnd.choice(((.42, .30, .20, 1.), (.36, .28, .20, 1.), (.46, .38, .24, 1.))), (0, 0, 1))
    # the walks and drives: damp and dry patches, and here and there a slab that has cracked across
    walk = lambda x, y: 3.76 < abs(y) < 4.94 and x < 33
    O.scatter_tones(B, walk, (-46, 33, 3.7, 5.0), 420, .0712, CONCRETE, seed=5, size=(.10, .42), k=(.86, 1.06)); O.scatter_tones(B, walk, (-46, 20, -5.0, -3.7), 300, .0712, CONCRETE, seed=6, size=(.10, .42), k=(.86, 1.06))
    for tag, hx in NORTH + SOUTH:
        f, gx = (1 if (tag, hx) in NORTH else -1), garage_x(tag)
        O.scatter_tones(B, lambda x, y: abs(x - gx) < 1.5, (gx - 1.6, gx + 1.6, *sorted((f * 5.3, f * 15.0))), 60, DRIVE_TOP + .0012, CONCRETE, seed=int(gx), size=(.12, .5), k=(.88, 1.06))
    for k in range(16):
        x, f = -40 + k * 4.6 + rnd.uniform(-1.5, 1.5), 1 if k % 3 else -1
        y0, y1 = f * 3.76, f * 4.93
        P = [(x + rnd.uniform(-.09, .09) + .12 * j * (1 if k % 2 else -1), y0 + (y1 - y0) * j / 5) for j in range(6)]
        for p, q in zip(P, P[1:]): B.prism([(p[0] - .006, p[1]), (p[0] + .006, p[1]), (q[0] + .005, q[1]), (q[0] - .005, q[1])], "z", .06, .0722, (.30, .29, .28, 1.))
    B.emit("Wear_Lawns")


def _car(prefix, cx, cy, length, col, kind, along, wide=1.0, steps=((0, 0), (3, 3))):
    """a deep car brought to the outline of the simple one that was painted over: `wide` across (it stands along Y), `steps` (height as built, height wanted)"""
    from _props.deep_car import _lerp
    S = Shape().sub(lambda p: (cx + (p[0] - cx) * wide, p[1], DRIVE_TOP + _lerp(steps, p[2] - DRIVE_TOP)))
    make_deep_car(prefix, cx, cy, length, col, kind=kind, along=along, z0=DRIVE_TOP, S=S)
    S.emit(prefix + "_Body")


SUV = dict(wide=.94, steps=((0, 0), (.40, .37), (1.10, .98), (1.72, 1.50), (1.90, 1.62)))
PICKUP = dict(wide=.95, steps=((0, 0), (.60, .60), (1.16, 1.30), (1.86, 1.72), (2.0, 1.84)))


def build_vigil():
    """The white sedan at the curb in the bulb — the reporter and the
    sunburned man, cold coffee from the same thermos."""
    # At the CURB of the bulb (2026-09-07 · it stood 4.4 m into the
    # asphalt — "cars don't park in the middle of streets"): the south
    # side of the bulb, running along X, nose toward the street.
    from _props.vehicles import bulb_park
    sx, sy = bulb_park(BULB_X, 0.0, BULB_R, 250.0, "X")
    make_deep_car("White_Sedan", sx, sy, 4.3, (0.90, 0.90, 0.88, 1.0), along="X")
    S = Shape().at(sx - .25, sy + .42, 1.478)                   # on the roof, over the window it is passed through
    S.lathe(0, 0, 0, [(.045, 0), (.045, .20), (.038, .215), (.038, .23), (.042, .232), (.040, .285), (0, .29)], [(0.32, 0.34, 0.36, 1.0)] * 3 + [O.GALV] * 4, 12)
    S.emit("Vigil_Thermos")


TOWER = (46.0, -38.0)
NEX_X0, NEX_X1, NEX_Y0, NEX_Y1 = 23.5, 62.5, -52.0, -29.0      # the fenced lot


def build_water_tower():
    """Sixty-two feet, HARMONY CREEK in blue block letters, four raked columns under a drum with a bowl bottom."""
    tx, ty = TOWER
    make_box("Tower_Lot_Pad", (tx, ty, -0.02), (17.0, 17.0, 0.10), (0.46, 0.46, 0.46, 1.0))
    # (pass 434, the user: "Tank not connected to leg supports") four raked columns, as the town towers are built: from footings at
    # r 6.0 up to the tank's equator (the drum's foot, r 5.0 at z 15.6), into the drum just under the catwalk, with two rings of
    # struts and an X of tie rods in each bay
    steel, S = (0.72, 0.74, 0.76, 1.0), Shape()
    R0, Z0, R1, Z1 = 6.0, 0.30, 5.05, 15.78

    def leg_at(a, z):
        r = R0 + (R1 - R0) * (z - Z0) / (Z1 - Z0)
        return (tx + r * math.cos(a), ty + r * math.sin(a), z)
    angs = [li * math.pi / 2.0 + math.pi / 4.0 for li in range(4)]
    for a in angs:
        S.tube([leg_at(a, Z0), leg_at(a, Z1)], 0.26, steel, 12)
        x, y, _ = leg_at(a, Z0)
        T = S.at(x, y, 0, a)
        T.box(-.75, .75, -.75, .75, -.2, .34, CONCRETE); T.box(-.42, .42, -.42, .42, .34, .40, dim(steel, .8))
        for u in (-.32, .32):
            for v in (-.32, .32): T.cyl(u, v, .40, .50, .045, dim(steel, .7), 6)
        for k in range(4): T.sub(lambda p, k=k: (p[0] * math.cos(k * math.pi / 2) - p[1] * math.sin(k * math.pi / 2), p[0] * math.sin(k * math.pi / 2) + p[1] * math.cos(k * math.pi / 2), p[2])).prism([(.22, .40), (.42, .40), (.24, .85)], "v", -.02, .02, dim(steel, .9))
    S.emit("Water_Tower_Leg")
    S = Shape()
    levels = (Z0 + 0.9, 5.4, 10.6, 15.0)
    for li, a in enumerate(angs):
        b = angs[(li + 1) % 4]
        for z in levels[1:3]: S.tube([leg_at(a, z), leg_at(b, z)], 0.10, steel, 8)
        for bi in range(3):
            za, zb = levels[bi], levels[bi + 1]
            S.tube([leg_at(a, za), leg_at(b, zb)], 0.065, steel, 6); S.tube([leg_at(b, za), leg_at(a, zb)], 0.065, steel, 6)
            m = [(p + q) / 2 for p, q in zip(leg_at(a, za), leg_at(b, zb))]
            S.blob(tuple(m), (.16, .16, .16), steel, random.Random(1), 0, 1)
    S.emit("Water_Tower_Brace")
    S = Shape()
    S.lathe(tx, ty, 0.0, [(1.0, -.2), (1.0, .30), (.62, .32), (.55, .7), (.55, 12.6), (.9, 13.2)], steel, 18)
    a = math.radians(200.0)                                     # the ladder up the riser and out to the catwalk, in its hoops
    T = S.at(tx, ty, 0, a)
    for v in (-.22, .22): T.tube([(.78, v, .3), (.78, v, 12.4), (5.35, v, 14.6), (5.35, v, 16.9)], .030, dim(steel, .85), 5)
    for k in range(40): T.tube([(.78, -.22, .6 + k * .3), (.78, .22, .6 + k * .3)], .018, dim(steel, .85), 4)
    S.emit("Water_Tower_Riser")
    white = (0.86, 0.87, 0.86, 1.0)
    S = Shape()
    S.lathe(tx, ty, 13.0, [(0.0, 0.0), (1.3, .06), (2.6, .42), (3.7, 1.10), (4.5, 1.85), (4.9, 2.40), (5.0, 2.80), (5.0, 6.4)], white, 40)
    for z in (15.72, 19.36): S.lathe(tx, ty, z, [(4.95, 0), (5.07, .02), (5.07, .10), (4.95, .12)], dim(white, .92), 40)
    S.emit("Water_Tower_Tank")
    S = Shape(); S.lathe(tx, ty, 19.4, [(5.12, 0.0), (5.16, 0.12), (4.9, .42), (4.2, .84), (3.2, 1.20), (2.0, 1.46), (.9, 1.60), (0.0, 1.65)], (0.80, 0.82, 0.82, 1.0), 40)
    S.box(tx - .45, tx + .45, ty + 1.2, ty + 2.1, 20.6, 21.05, dim(white, .9)); S.emit("Water_Tower_Cap")
    S = Shape(); S.lathe(tx, ty, 21.0, [(0.28, 0.0), (0.28, .06), (0.10, .14), (0.08, .95), (.16, .97), (.16, 1.16), (0.0, 1.22)], [O.GALV, O.GALV, O.GALV, O.GALV, (.72, .16, .14, 1.), (.72, .16, .14, 1.), (.72, .16, .14, 1.)], 10); S.emit("Water_Tower_Finial")
    # HARMONY CREEK, in two lines where the street reads it, and round the other side
    S, blue = Shape(), (0.18, 0.32, 0.60, 1.0)
    for deg in (118.0, 298.0):
        D.letters_round(S, "HARMONY", tx, ty, 5.0, 18.22, 1.02, math.radians(deg), blue)
        D.letters_round(S, "CREEK", tx, ty, 5.0, 16.98, 1.02, math.radians(deg), blue)
    S.emit("Wear_Water_Tower_Band")
    # the dawn paintings have no letters: a blue tree over two waves, at one place on the tank (four of them, measured: 147 to 164 degrees)
    S, a0 = Shape(), math.radians(154.0)
    on = lambda u, z, r=5.022: (tx + r * math.cos(a0 + u / 5.0), ty + r * math.sin(a0 + u / 5.0), z)

    def patch(P):
        n, out_ = len(P), (math.cos(a0), math.sin(a0), 0)
        S.sheet([on(*p) for p in P], [list(range(n))], blue, out_)
    for u, z, r in ((0, 18.20, .58), (-.52, 17.92, .42), (.52, 17.92, .42), (-.26, 18.52, .36), (.28, 18.50, .36)): patch([(u + r * math.cos(t), z + r * .86 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(14)]])
    patch([(-.12, 17.0), (.12, 17.0), (.07, 17.8), (-.07, 17.8)])
    for z, w in ((16.86, 1.35), (16.50, 1.15), (16.16, .85)):
        for k in range(12):
            u0, u1 = -w + 2 * w * k / 12, -w + 2 * w * (k + 1) / 12
            h = lambda u: z + .10 * math.sin(u * 5.2)
            patch([(u0, h(u0) - .075), (u1, h(u1) - .075), (u1, h(u1) + .075), (u0, h(u0) + .075)])
    S.emit("Dawn_Water_Tower_Emblem")
    S = Shape(); S.lathe(tx, ty, 15.8, [(5.0, 0.0), (5.85, 0.0), (5.85, 0.08), (5.0, 0.08)], (0.50, 0.52, 0.54, 1.0), 40)
    for k in range(16):
        a = 2 * math.pi * k / 16
        S.tube([(tx + 5.0 * math.cos(a), ty + 5.0 * math.sin(a), 15.1), (tx + 5.75 * math.cos(a), ty + 5.75 * math.sin(a), 15.8)], .045, dim(steel, .9), 5)
    S.emit("Water_Tower_Catwalk")
    S = Shape()
    ring = lambda r, z: [(tx + r * math.cos(2 * math.pi * k / 40), ty + r * math.sin(2 * math.pi * k / 40), z) for k in range(41)]
    for z, r in ((16.96, .055), (16.42, .045)): S.tube(ring(5.78, z), r, (0.50, 0.52, 0.54, 1.0), 5)
    for k in range(24):
        a = 2 * math.pi * k / 24
        S.tube([(tx + 5.78 * math.cos(a), ty + 5.78 * math.sin(a), 15.86), (tx + 5.78 * math.cos(a), ty + 5.78 * math.sin(a), 16.96)], .045, (0.50, 0.52, 0.54, 1.0), 5)
    S.emit("Water_Tower_Rail")


def build_nexcorp_lot():
    """THE NEXCORP LOT ("behind the NexCorp lot, which is currently enclosed in a chain-link fence with green privacy screen"). Draft 5:
    the paintings have a mown lot from the walk to the fence, a white van before the fence, the tower behind it, and nothing else:
    the cleared earth, the heaps and the machines of draft 4 are gone. The paint makes boards of the screen; unpainted it is the
    text's: chain link with green cloth."""
    tx, ty = TOWER
    S = Shape()
    D.make_screen_fence("", (tx, ty + 9.0), (tx - 16.0, ty + 9.0), gate=(5.0, 9.4), seed=1, S=S, screen_side="R")
    D.make_screen_fence("", (tx - 16.0, ty + 9.0), (tx - 16.0, ty - 7.0), seed=2, S=S, screen_side="R")
    S.emit("NexCorp_Fence")
    S = Shape().sub(lambda p: (p[0], p[1], p[2] * .86))
    D.make_panel_van("NexCorp_Van_Body", tx - 12.5, ty + 12.0, "Y", S=S)
    S.emit("NexCorp_Van_Body")
    make_box("Tower_Lot_Ground", (tx, ty - 4.0, -.04), (33.0, 26.0, .06), (.44, .42, .36, 1.))


def build_horizon():
    """The woods the tract was cut out of: a near line behind the next streets, a far one."""
    S = Shape()
    for k, (p, q, h) in enumerate((((-160, 64), (114, 64), 9.0), ((112, 80), (112, -80), 9.5), ((114, -66), (-160, -66), 9.2), ((-158, -80), (-158, 80), 9.5))): R.make_woods(S, p, q, h, seed=1 + k)
    S.emit("FarTrees_Near")
    S = Shape()
    C = ((0.36, 0.41, 0.36, 1.0), (0.33, 0.38, 0.34, 1.0))
    for k, (p, q) in enumerate((((-200, 108), (172, 108)), ((158, 125), (158, -125)), ((172, -112), (-200, -112)), ((-200, -125), (-200, 125)))): R.make_woods(S, p, q, 15.0, deep=14, seed=10 + k, cols=C, step=4.0)
    S.emit("FarTrees_Far")


def build_henderson_2026_09():
    """TWO HOUSES DOWN (vol6 ch5_garage 14+, ch5_miller_drive; re-homed
    off henderson_porch_front 2026-09-03). The Henderson house is lot
    1414. "Ben arrives first. He is in his truck. He parks at the curb.
    He does not pull into the driveway ... Sam arrives second. She is
    in the Corolla. She parks behind Ben's truck. Maya arrives third.
    She is on her bike ... She chains the bike to the light post at
    the end of the driveway." Then Miller: "He stops. He puts the
    patrol vehicle in park. He does not get out." — and from the
    garage, "its single open vent at the top of the door," the
    distorted Telecaster.
    """
    # Every street car at a CURB through curb_park (2026-09-07 Deck,
    # twice: "cars don't park in the middle of streets"). The road runs
    # along X at y 0, half-width 3.5; +1 is the north curb.
    from _props.vehicles import curb_park
    bt = curb_park(0.0, 3.5, "X", +1, -4.2)
    make_deep_car("Ben_Truck", bt[0], bt[1] - 0.10, 5.6, (0.22, 0.34, 0.24, 1.0), kind="pickup")
    co = curb_park(0.0, 3.5, "X", +1, -13.0)
    make_deep_car("Corolla", co[0], co[1], 4.3, (0.60, 0.64, 0.68, 1.0))   # (pass 602) vehicle_cab.COROLLA: one paint for Sam's car
    pv = curb_park(0.0, 3.5, "X", -1, 5.0)
    make_deep_car("Patrol_Vehicle", pv[0], pv[1] + 0.04, 4.9, (0.92, 0.92, 0.90, 1.0), kind="suv", light_bar=True)
    make_box("Patrol_Door_Stripe", (5.05, pv[1] + 0.04 + 0.92, 0.74), (2.2, 0.03, 0.24), (0.16, 0.22, 0.40, 1.0))   # on the flank toward the street
    # the light post at the end of the Henderson driveway, on the sidewalk edge
    make_cyl("Henderson_Light_Post", (3.4, 5.3, 1.57), 0.06, 3.14, (0.30, 0.30, 0.32, 1.0), segments=10)   # from the ground
    L = Shape().at(3.4, 5.3, 0.0)                         # a square post with a collar, the lens under a flat cap
    L.box(-.10, .10, -.10, .10, -.1, .16, O.IRON); L.box(-.075, .075, -.075, .075, .16, 3.06, O.IRON)
    L.box(-.12, .12, -.12, .12, 3.06, 3.24, (0.96, 0.92, 0.78, 1.0)); L.box(-.17, .17, -.17, .17, 3.24, 3.33, O.IRON)
    L.emit("Henderson_Light_Post_Head")
    # Maya's bike, chained to the post, wet.
    # (pass 507) "Maya arrives third. She is on her bike" (ch5 n26-28): its
    # insert framed two black twelve-sided discs and four red sticks. A
    # bicycle: tyres and rims round the hubs, spokes, the diamond frame
    # (top, down and seat tubes, paired chain- and seat-stays, the fork), the
    # seatpost and saddle, stem, bars and grips, the chainring, cranks and
    # pedals. One object (join_prefix) — the street's draw calls stay put.
    import math as _m
    BX = 3.8
    RED = (0.62, 0.22, 0.24, 1.0)
    TYRE = (0.12, 0.12, 0.13, 1.0)
    STEEL = (0.62, 0.63, 0.66, 1.0)
    def _ring(name, cy, cz, r, tr, col, n=24):
        pts = [(BX, cy + r * _m.cos(2 * _m.pi * k / n), cz + r * _m.sin(2 * _m.pi * k / n)) for k in range(n + 1)]
        make_tube(name, pts, tr, col, segments=6)
    for wi, wy in enumerate((5.0, 6.05)):
        _ring(f"Maya_Bike_Tyre_{wi}", wy, 0.33, 0.305, 0.026, TYRE)
        _ring(f"Maya_Bike_Rim_{wi}", wy, 0.33, 0.272, 0.009, STEEL)
        make_cyl(f"Maya_Bike_Hub_{wi}", (BX, wy, 0.33), 0.022, 0.09, STEEL, axis="X", segments=10)
        for k in range(12):
            a = 2 * _m.pi * k / 12
            make_tube(f"Maya_Bike_Spoke_{wi}_{k}", [(BX, wy + 0.02 * _m.cos(a), 0.33 + 0.02 * _m.sin(a)),
                                                    (BX, wy + 0.268 * _m.cos(a), 0.33 + 0.268 * _m.sin(a))], 0.0025, STEEL, segments=3)
    R, BB, ST, HT, HB, F = (5.0, 0.33), (5.42, 0.30), (5.30, 0.86), (5.86, 0.86), (5.90, 0.64), (6.05, 0.33)
    def _tube(name, a, b, r=0.016, x=BX):
        make_tube(name, [(x, a[0], a[1]), (x, b[0], b[1])], r, RED, segments=8)
    _tube("Maya_Bike_Top_Tube", ST, HT)
    _tube("Maya_Bike_Down_Tube", HB, BB, r=0.019)
    _tube("Maya_Bike_Seat_Tube", BB, ST)
    _tube("Maya_Bike_Head_Tube", HB, HT, r=0.02)
    for sx, nm in ((-0.04, "L"), (0.04, "R")):
        _tube(f"Maya_Bike_Chainstay_{nm}", R, BB, r=0.010, x=BX + sx)
        _tube(f"Maya_Bike_Seatstay_{nm}", R, ST, r=0.009, x=BX + sx)
        _tube(f"Maya_Bike_Fork_{nm}", HB, F, r=0.011, x=BX + sx)
    make_tube("Maya_Bike_Seatpost", [(BX, 5.30, 0.86), (BX, 5.28, 0.94)], 0.012, STEEL, segments=8)
    make_box("Maya_Bike_Seat", (BX, 5.265, 0.955), (0.09, 0.22, 0.04), (0.14, 0.14, 0.15, 1.0))
    make_tube("Maya_Bike_Stem", [(BX, 5.86, 0.86), (BX, 5.88, 0.97)], 0.012, STEEL, segments=8)
    make_tube("Maya_Bike_Bars", [(BX - 0.22, 5.93, 0.99), (BX - 0.08, 5.90, 0.975), (BX + 0.08, 5.90, 0.975), (BX + 0.22, 5.93, 0.99)], 0.011, STEEL, segments=8)
    for sx, nm in ((-0.20, "L"), (0.20, "R")):
        make_cyl(f"Maya_Bike_Grip_{nm}", (BX + sx, 5.925, 0.988), 0.016, 0.09, (0.14, 0.14, 0.15, 1.0), axis="X", segments=8)
    make_cyl("Maya_Bike_Chainring", (BX + 0.045, BB[0], BB[1]), 0.085, 0.008, STEEL, axis="X", segments=16)
    for sx, sgn, nm in ((0.06, 1, "R"), (-0.06, -1, "L")):
        tip = (BB[0] + 0.10 * sgn, BB[1] - 0.12 * sgn)
        make_tube(f"Maya_Bike_Crank_{nm}", [(BX + sx, BB[0], BB[1]), (BX + sx, tip[0], tip[1])], 0.009, STEEL, segments=4)
        make_box(f"Maya_Bike_Pedal_{nm}", (BX + sx + 0.04 * (1 if sx > 0 else -1), tip[0], tip[1]), (0.08, 0.06, 0.02), (0.20, 0.20, 0.22, 1.0))
    join_prefix("Maya_Bike")
    _lift("Maya_Bike", LAWN_TOP)                          # it stands on the grass
    make_box("Bike_Chain", (3.6, 5.30, 0.75), (0.34, 0.02, 0.02), (0.36, 0.36, 0.38, 1.0))
    # the garage door's single open vent at the top, the Telecaster light in it
    make_box("Henderson_Garage_Vent", (1.1, FRONT_Y - 0.065, 2.30), (0.60, 0.01, 0.10), (0.98, 0.86, 0.58, 1.0))   # on the garage header (2026-09-22: 4 cm off it)
    make_box("Henderson_Vent_Slats", (1.1, FRONT_Y - 0.073, 2.30), (0.56, 0.002, 0.08), (0.72, 0.62, 0.42, 1.0))
    # rain has mostly stopped: a puddle at the foot of the drive
    P_ = Shape()
    P_.prism([(1.5 + (.85 + .14 * math.sin(3 * t) + .08 * math.sin(5 * t + 1)) * math.cos(t), 6.25 + (.42 + .06 * math.sin(4 * t)) * math.sin(t)) for t in [2 * math.pi * k / 22 for k in range(22)]], "z", DRIVE_TOP - .01, DRIVE_TOP + .002, (0.34, 0.36, 0.40, 1.0))
    P_.emit("Driveway_Puddle")


def build_home_cars_2026_11():
    """THE CARS AT HOME (2026-11-09, the user, of the opening shot: "all the
    cars need to be off the street, in their parking lots."). The prelude's
    street — Sunday, 06:12, the sprinklers — showed Ben's truck, the Corolla
    and the patrol vehicle at the Hendersons' curb and the vigil's white
    sedan in the bulb: the cars of a rainy night in chapter 5 and of the
    chapter 2 vigil, parked in every view of the street because the set had
    one state. Each now belongs to the views its text puts it in (VIEW_GROUPS
    below), and at dawn the cars are where their owners left them:
      the Miller drive   the Corolla ("The Corolla starts in the driveway",
                         ch11 / ch17; "his own daughter's Corolla", ch5)
      the Henderson drive  Jim's truck ("the driveway is where Jesse's
                         father parks", ch5; "His father's truck is in the
                         driveway", ch14)
      the Kowalski drive Ben's truck (his, ch5: "He is in his truck")
      1408, 1420         a neighbour's car each
    Nose in to the garage, 1.2 m off the door. Draft 2: the Chief's vehicle
    ("back in his truck in his own driveway", ch4 — the drive holds one car
    behind another only by blocking the walk); a Caldwell and a 1402 car for
    the views that look west; a second car in the two-car households.
    """
    n, t = garage_x, DRIVE_TOP
    # (draft 5) at dawn the paintings have a big dark car on the Millers' drive; the storm keeps the text's Corolla there
    _car("Dawn_Miller_Suv", n("Miller"), 10.60, 4.3, (0.13, 0.13, 0.15, 1.0), "suv", "Y", **SUV)
    make_deep_car("Home_Corolla", n("Miller"), 10.60, 4.3, (0.60, 0.64, 0.68, 1.0), along="Y", z0=t)
    _car("Home_Jim_Truck", n("Lot1414"), 10.30, 5.6, (0.17, 0.18, 0.21, 1.0), "pickup", "Y", **PICKUP)
    _car("Home_1408_Car", n("Lot1408"), 10.50, 4.5, (0.46, 0.16, 0.14, 1.0), "suv", "Y", **SUV)
    _car("Home_1420_Car", n("Lot1420"), 10.70, 4.1, (0.42, 0.42, 0.44, 1.0), "suv", "Y", **SUV)
    _car("Home_Ben_Truck", n("Kowalski"), -10.30, 5.6, (0.34, 0.38, 0.32, 1.0), "pickup", "-Y", wide=.96, steps=((0, 0), (1.16, 1.16), (1.86, 1.76), (2.0, 1.9)))
    make_deep_car("Home_1402_Car", n("Lot1402"), 10.80, 4.5, (0.34, 0.36, 0.40, 1.0), along="Y", z0=t)
    _car("Home_Caldwell_Suv", n("Caldwell"), -10.60, 4.5, (0.40, 0.41, 0.43, 1.0), "suv", "-Y", **SUV)


# WHICH VIEW A CAR BELONGS TO (and, draft 4, Maya's bike and the puddle of the same wet night: the Sunday dawn of the
# prelude had them, eight weeks early). A group's parts hang under an empty named
# `<Group>__<preset>[__<preset>…]`; Background3D drops a tagged node (and so
# its group) for every preset it does not name (the Kwik Stop's Peugeot does
# the same). Names stay under Blender's 63 characters.
#   the curb at the Hendersons' — ch5's rainy night and its states (pass 627: not
#     the night street, whose chapters never park Ben or Sam there)
#   the vigil's white sedan — the night views, and ch4's storm (its
#     `insert sedan`); not the Sunday-dawn prelude
#   the cars at home — the dawn street and the storm
VIEW_GROUPS = (
    # (pass 619) a group name: the curb is in three views now (+ meadowlark_circle_henderson_ben,
    # ch5's "Ben arrives first", which strips the Corolla) and three names overran 63 characters
    ("Curb5__mc_curb", ("Ben_Truck", "Corolla", "Patrol_", "Maya_Bike", "Bike_Chain", "Driveway_Puddle")),
    ("Vigil__meadowlark_circle_night__meadowlark_circle_storm", ("White_Sedan", "Vigil_Thermos")),
    ("Don__meadowlark_circle_night__meadowlark_circle_storm", ("Don_",)),
    # what every view but the painted dawn has: the letters on the tank, the seams in the asphalt, the unevenness of the lawns. Four tags
    # overran 63 characters: the same meshes hang under two names
    ("Wear__mc_curb__meadowlark_circle_day__meadowlark_circle_night", ("Wear_",)),
    ("Wear__meadowlark_circle_storm", "copy of the one before"),
    ("StormHome__meadowlark_circle_storm", ("Home_Corolla",)),
    ("DawnHome__meadowlark_circle", ("Dawn_",)),
    ("AtHome__meadowlark_circle__meadowlark_circle_storm", ("Home_",)),
)


def _group_tagged(groups):
    """Parent each group's parts under its tagged empty (Blender only; the
    audits' recorder has no scene, and records the parts as they are)."""
    try:
        import bpy
        held = []
        for empty_name, prefixes in groups:
            empty = bpy.data.objects.new(empty_name, None)
            bpy.context.scene.collection.objects.link(empty)
            if isinstance(prefixes, str):
                for obj in held:
                    twin = obj.copy()
                    bpy.context.scene.collection.objects.link(twin)
                    twin.parent = empty
                continue
            held = [o for o in bpy.data.objects if o is not empty and o.parent is None and o.name.startswith(prefixes)]
            for obj in list(bpy.data.objects):
                if obj is not empty and obj.parent is None and obj.name.startswith(prefixes):
                    obj.parent = empty
    except Exception:
        pass


def main():
    clear_scene()
    build_street()
    build_lots()
    build_yards()
    build_sprinklers()
    build_vigil()
    build_water_tower()
    build_nexcorp_lot()
    build_henderson_2026_09()
    build_home_cars_2026_11()
    build_horizon()
    _group_tagged(VIEW_GROUPS)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/meadowlark_circle.glb"))
    print(f"\n[build_meadowlark_circle] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
