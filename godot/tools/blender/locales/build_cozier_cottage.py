"""The Cozier Cottage at Christmas — vol 2 ch 4, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol2_ch4_lighthouse.json:
  node 9  "the sound was coming from the woods on the other side of the road."
  node 10 "The sign outside named it the "The Cozier Cottage". A large Christmas
          tree was seen inside through the large front windows."
  node 11 "The edges of everything were festooned in white lights, most of which
          simulated tall candles, dripping fake plastic wax."
  node 12 "It was dark … but a lighthouse beacon burnt out across the night"
  node 14 "The expanse of several manicured acres stretched out in most every
          direction. There were carefully placed rows to walk along and everywhere I
          looked, something was in bloom"
  node 17 "Jo took our family photograph with a Polaroid camera and pasted it into an
          album she kept by a register. She had us sign in and then ushered us into a
          sitting room, where hot cocoa and cookies were waiting."
  node 19 "a night walk along the trail leading up to the lighthouse."
The look follows the painting (vol2_bed_breakfast_christmas.jpg): white boards, a
bay window with the tree in it, a porch, candles along every edge. The lighthouse
itself is build_oregon_lighthouse.py; here it stands far up the trail, small.

The house x -7..7, y 0..10, floor z .75; the bay on the front (south) at x -5.6..-1;
the porch x .2..7. The road is at y -17..-11, the woods south of it. The hall is
x .4..3.4 with the register and the album; the sitting room is x -7..0.2 behind the
bay: tree, fire, cocoa and cookies on the low table. The garden's rows go east and
north; the trail leaves at the north-east.
NEXT (draft 2): upstairs; the minivan on the drive if a scene wants it.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

BOARD, TRIM, ROOF, LAWN, WAX, FLAME, GREEN, STONE = (0.80, 0.79, 0.74, 1), (0.90, 0.89, 0.84, 1), (0.24, 0.23, 0.25, 1), (0.20, 0.26, 0.15, 1), (0.94, 0.92, 0.84, 1), (1.0, .82, .44, 1), (0.10, 0.22, 0.13, 1), (0.42, 0.40, 0.38, 1)
Z, H = .75, 2.95                                          # the floor, the rooms' height
BAY = [(-5.7, 0.0), (-4.9, -1.5), (-1.7, -1.5), (-.9, 0.0)]
C = None; T = 1.0


def candles(name, a, b, step=.42, h=.20):
    """tall plastic candles on a line, each with its lit bulb and a drip"""
    global C; L = math.dist(a, b); n = max(1, int(L / step))
    for i in range(n): t = (i + .5) / n; p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; C.cone(p[0], p[1], p[2], .022, h, WAX, 6, r1=.018); C.cone(p[0] + .015, p[1], p[2], .030, .05, WAX, 5, r1=.015); C.cone(p[0], p[1], p[2] + h, .020, .07, FLAME, 6)


def icicles(a, b, step=.24):
    """small white lights hung along an edge"""
    L = math.dist(a, b); n = max(1, int(L / step))
    for i in range(n): t = (i + .5) / n; p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; C.box(p[0], p[1], p[2] - .10 - .06 * (i % 3), .035, .035, .05, FLAME)


def house():
    P = (0.62, 0.60, 0.48, 1); holesS = [(-3.3, .0, 2.75, 4.6), (1.9, 0, 2.15, 1.0), (5.0, .75, 2.25, 1.7)]
    room("House", -7, 7, 0, 10, H, P, (0.38, 0.25, 0.16, 1), (0.84, 0.82, 0.76, 1), {"S": holesS, "E": [(3.0, .8, 2.3, 1.3), (7.5, .8, 2.3, 1.3)], "W": [(7.6, .8, 2.3, 1.3)], "N": [(1.9, 0, 2.15, 1.0)]}, base=TRIM, t=.25, z=Z, boards=.14, ext=BOARD)
    for nm, s, at, c, w, z0, z1 in (("S5", "S", 0, 5.0, 1.7, .75, 2.25), ("E3", "E", 7, 3.0, 1.3, .8, 2.3), ("E7", "E", 7, 7.5, 1.3, .8, 2.3), ("W7", "W", -7, 7.6, 1.3, .8, 2.3)):
        window(f"Win_{nm}", s, at, c, Z + z0, Z + z1, w, TRIM, 2, 2, t=.25); o = {"S": (c, -.27), "E": (7.27, c), "W": (-7.27, c)}[s]
        if s == "S": bx(f"Win_{nm}_Out", c - w / 2 - .14, c + w / 2 + .14, -.33, -.25, Z + z1, Z + z1 + .16, TRIM); [bx(f"Win_{nm}_OutJ{k}", c + k * (w / 2 + .07) - .07, c + k * (w / 2 + .07) + .07, -.31, -.25, Z + z0, Z + z1, TRIM) for k in (-1, 1)]; candles("c", (c - w / 2, -.30, Z + z0), (c + w / 2, -.30, Z + z0), .3); bx(f"Win_{nm}_OutSill", c - w / 2 - .16, c + w / 2 + .16, -.40, -.25, Z + z0 - .08, Z + z0, TRIM)
        else: k = 1 if s == "E" else -1; bx(f"Win_{nm}_Out", *sorted((k * 7.25, k * 7.33)), c - w / 2 - .14, c + w / 2 + .14, Z + z1, Z + z1 + .16, TRIM); bx(f"Win_{nm}_OutSill", *sorted((k * 7.25, k * 7.42)), c - w / 2 - .16, c + w / 2 + .16, Z + z0 - .08, Z + z0, TRIM); candles("c", (k * 7.36, c - w / 2, Z + z0), (k * 7.36, c + w / 2, Z + z0), .3)
    boards_ = lambda nm, side, at, u0, u1, z0, z1, holes=(): [flat(f"{nm}_Stock_{i}", {"S": "N", "E": "W", "W": "E", "N": "S"}[side], at, a, b, 0, .02 + .012 * (i % 2), z0 + .18 * i + .01, z0 + .18 * i + .18, shade(BOARD, 1.0 if i % 2 else .93), chamfer=0.0) for i in range(int((z1 - z0) / .18)) for a, b in cut(u0, u1, z0 + .18 * i, holes)]
    def cut(u0, u1, z, holes):
        e = -1.0 + (z + .18 - (Z + H + .12) - .50) * 6 / 4.75      # under the slope of the roof
        if u0 == -.25 and e > u0: u0, u1 = e, 10.0 - e
        u, r = u0, []
        for c, a, b, w in sorted(holes):
            if a - .2 < z < b + .1: r.append((u, c - w / 2 - .14)); u = c + w / 2 + .14
        return [q for q in r + [(u, u1)] if q[1] - q[0] > .05]
    boards_("BoardsS", "S", -.25, -7.25, 7.25, Z - .1, Z + 3.1, [(-3.3, 0, Z + 3.2, 4.8), (1.9, Z, Z + 2.15, 1.1), (5.0, Z + .75, Z + 2.25, 1.7)]); boards_("BoardsE", "E", 7.25, -.25, 10.25, Z - .1, Z + 5.9, [(3.0, Z + .8, Z + 2.3, 1.3), (7.5, Z + .8, Z + 2.3, 1.3), (5.0, Z + 3.7, Z + 5.1, 1.2)]); boards_("BoardsW", "W", -7.25, -.25, 10.25, Z - .1, Z + 5.9, [(7.6, Z + .8, Z + 2.3, 1.3), (5.0, Z + 3.7, Z + 5.1, 1.2)])
    bx("Footing", -7.35, 7.35, -.35, 10.35, -.4, Z - .1, STONE)
    # the upper storey under steep roofs: a long gable with two dormers and the bay's own gable
    zt = Z + H + .12; bx("Upper", -7.25, 7.25, -.25, 10.25, zt, zt + 1.0, BOARD)
    loft("Roof_Main", [[(x, -1.0, zt + .55), (x, 5.0, zt + 5.3), (x, 11.0, zt + .55), (x, 11.0, zt + .80), (x, 5.0, zt + 5.6), (x, -1.0, zt + .80)] for x in (-7.8, 7.8)], ROOF)
    for k in (-1, 1): loft(f"Gable_Wall_{k:+d}", [[(k * q, -.25, zt + .98), (k * q, 10.25, zt + .98), (k * q, 5.0, zt + 5.2)] for q in (7.0, 7.25)], BOARD); [beam(f"Gable_Board_{k:+d}{j:+d}", (k * 7.84, 5.0 + j * 6.0, zt + .62), (k * 7.84, 5.0, zt + 5.40), .08, .28, TRIM) for j in (-1, 1)]; bx(f"Gable_Win_{k:+d}", *sorted((k * 7.22, k * 7.28)), 4.4, 5.6, Z + 3.7, Z + 5.1, (1.0, .84, .52, 1)); bx(f"Gable_WinBar_{k:+d}", *sorted((k * 7.24, k * 7.31)), 4.96, 5.04, Z + 3.7, Z + 5.1, TRIM); bx(f"Gable_WinT_{k:+d}", *sorted((k * 7.22, k * 7.34)), 4.25, 5.75, Z + 5.1, Z + 5.25, TRIM); bx(f"Gable_WinB_{k:+d}", *sorted((k * 7.22, k * 7.38)), 4.25, 5.75, Z + 3.58, Z + 3.7, TRIM)
    def dormer(nm, x, w, y0, z0, h, rise, up=0.0):
        bx(f"{nm}_Body", x - w / 2, x + w / 2, y0, 4.6, z0, z0 + h, BOARD); loft(f"{nm}_Front", [[(x - w / 2, y, z0 + h), (x + w / 2, y, z0 + h), (x, y, z0 + h + rise)] for y in (y0, y0 + .2)], BOARD); loft(f"{nm}_Roof", [[(x - w / 2 - .45, y, z0 + h - .40), (x, y, z0 + h + rise - .02), (x + w / 2 + .45, y, z0 + h - .40), (x + w / 2 + .45, y, z0 + h - .18), (x, y, z0 + h + rise + .25), (x - w / 2 - .45, y, z0 + h - .18)] for y in (y0 - .45, 4.9)], ROOF)
        c = z0 + h * .52 + up; bx(f"{nm}_Win", x - .55, x + .55, y0 - .05, y0 + .02, c - .7, c + .7, (1.0, .84, .52, 1)); bx(f"{nm}_WinV", x - .03, x + .03, y0 - .08, y0, c - .7, c + .7, TRIM); bx(f"{nm}_WinH", x - .55, x + .55, y0 - .08, y0, c - .03, c + .03, TRIM); [bx(f"{nm}_WinJ{k}", x + k * .62 - .07, x + k * .62 + .07, y0 - .09, y0, c - .7, c + .7, TRIM) for k in (-1, 1)]; [bx(f"{nm}_WinS{k}", x - .75, x + .75, y0 - .12, y0, c + k * .77 - .07, c + k * .77 + .07, TRIM) for k in (-1, 1)]
        for k in (-1, 1): p, q = (x + k * (w / 2 + .45), y0 - .48, z0 + h - .28), (x, y0 - .48, z0 + h + rise + .14); beam(f"{nm}_Barge_{k:+d}", p, q, .06, .24, TRIM); icicles(p, q); candles("c", (p[0], p[1] + .04, p[2] + .12), (q[0], q[1] + .04, q[2] + .10), .42)
    dormer("BayGable", -3.3, 4.9, -.30, zt + .1, 2.0, 2.3, .95); dormer("Dormer", 3.9, 2.0, .7, zt + 1.5, 1.6, 1.15)
    icicles((-7.7, -1.05, zt + .62), (-6.0, -1.05, zt + .62)); icicles((-.5, -1.05, zt + .62), (7.8, -1.05, zt + .62)); candles("c", (-.4, -1.0, zt + .80), (7.7, -1.0, zt + .80)); candles("c", (7.8, 5, zt + 5.6), (-7.8, 5, zt + 5.6), .5)
    for k in (-1, 1): [icicles((k * 7.86, 5 + j * 6, zt + .7), (k * 7.86, 5, zt + 5.4)) for j in (-1, 1)]
    bx("Chimney", -7.9, -7.2, 3.6, 5.0, -.3, zt + 6.6, (0.44, 0.26, 0.20, 1)); bx("Chimney_Cap", -8.0, -7.1, 3.5, 5.1, zt + 6.6, zt + 6.8, STONE)


def bay():
    """the big front windows: three sides of glass from a low sill, a roof over them, the rail of candles"""
    fl = [(x, y) for x, y in BAY]; make_prism_ = lambda nm, z0, z1, g, c: loft(nm, [[(x + (g if x > -3.3 else -g) * (0.55 if y < -1 else 1), y - g if y < -1 else y + .02, z) for x, y in fl] for z in (z0, z1)], c)
    make_prism_("Bay_Foot", -.4, Z - .1, .05, STONE); make_prism_("Bay_Floor", Z - .1, Z, .05, (0.38, 0.25, 0.16, 1)); make_prism_("Bay_Ceiling", Z + 2.75, Z + 3.05, .06, TRIM)
    for i, (a, b) in enumerate(zip(BAY, BAY[1:])):
        L = math.dist(a, b); yw = math.atan2(b[1] - a[1], b[0] - a[0]); mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = 3 if i == 1 else 1; q = lambda nm, u, z0, z1, w, t, c: make_rot_box(f"Bay_{i}_{nm}", (mid[0] + math.cos(yw) * u, mid[1] + math.sin(yw) * u, (z0 + z1) / 2), (w, t, z1 - z0), c, yaw=yw)
        q("Panel", 0, Z, Z + .55, L, .16, TRIM); q("Sill", 0, Z + .55, Z + .62, L + .06, .26, TRIM); q("Head", 0, Z + 2.62, Z + 2.78, L, .16, TRIM); q("Transom", 0, Z + 2.05, Z + 2.11, L, .10, TRIM); q("Glass", 0, Z + .62, Z + 2.62, L - .04, .02, GLASS)
        for k in range(n + 1): u = -L / 2 + L * k / n; q(f"Mullion_{k}", u, Z + .55, Z + 2.75, .13 if k in (0, n) else .09, .15, TRIM)
        candles("c", (a[0] + .1, a[1] - .06, Z + .62), (b[0] - .1, b[1] - .06, Z + .62), .30, .17); icicles((a[0], a[1] - .14, Z + 3.0), (b[0], b[1] - .14, Z + 3.0), .2)
    loft("Bay_Roof", [[(-5.95, .0, Z + 3.05), (-5.05, -1.75, Z + 3.05), (-1.55, -1.75, Z + 3.05), (-.65, 0, Z + 3.05)], [(-5.2, .0, Z + 3.75), (-4.7, -.35, Z + 3.75), (-1.9, -.35, Z + 3.75), (-1.4, 0, Z + 3.75)]], ROOF)


def porch():
    """the porch along the right-hand front, its posts wound with green, the steps, the red door with its wreath"""
    bx("Porch_Floor", -.6, 7.4, -2.6, -.26, Z - .16, Z - .02, (0.50, 0.46, 0.42, 1)); bx("Porch_Skirt", -.6, 7.4, -2.6, -2.5, -.3, Z - .16, TRIM); bx("Porch_SkirtE", 7.3, 7.4, -2.6, -.26, -.3, Z - .16, TRIM); bx("Porch_SkirtW", -.6, -.5, -2.6, -.26, -.3, Z - .16, TRIM); bx("Porch_Beam", -.6, 7.4, -2.55, -2.35, Z + 2.45, Z + 2.7, TRIM); loft("Porch_Roof", [[(x, -3.0, Z + 2.65), (x, -.26, Z + 3.35), (x, -.26, Z + 3.5), (x, -3.0, Z + 2.8)] for x in (-.9, 7.7)], ROOF); bx("Porch_Ceiling", -.6, 7.4, -2.4, -.26, Z + 2.62, Z + 2.68, TRIM)
    icicles((-.9, -3.04, Z + 2.7), (7.7, -3.04, Z + 2.7), .2); candles("c", (-.85, -2.95, Z + 2.82), (7.65, -2.95, Z + 2.82), .38)
    posts = (-.45, .85, 2.95, 5.1, 7.25)
    for i, x in enumerate(posts): make_cyl(f"Porch_Post_{i}", (x, -2.45, Z + 1.2), .085, 2.5, TRIM, segments=12); make_tube(f"Porch_Garland_{i}", [(x + .13 * math.cos(t * .9), -2.45 + .13 * math.sin(t * .9), Z + .1 + t * .118) for t in range(20)], .055, GREEN, segments=6); [C.box(x + .19 * math.cos(t * 1.8), -2.45 + .19 * math.sin(t * 1.8), Z + .2 + .19 * t, .03, .03, .04, FLAME) for t in range(12)]
    for i, (a, b) in enumerate(((posts[0], posts[1]), (posts[2], posts[3]), (posts[3], posts[4]))):
        for z in (.16, .92): bx(f"Porch_Rail_{i}_{z}", a, b, -2.49, -2.41, Z + z, Z + z + .07, TRIM)
        n = int((b - a) / .14); r = Batch(f"Porch_Balusters_{i}"); [r.box(a + (k + .5) * (b - a) / n, -2.45, Z + .2, .04, .04, .74, TRIM) for k in range(n)]; r.done(); candles("c", (a + .1, -2.45, Z + .99), (b - .1, -2.45, Z + .99), .32); make_tube(f"Porch_Swag_{i}", catenary((a + .1, -2.47, Z + 2.4), (b - .1, -2.47, Z + 2.4), .28), .06, GREEN, segments=6)
    for i in range(4): bx(f"Step_{i}", .95, 2.85, -3.0 - .34 * i, -2.6 - .34 * i, -.3, Z - .20 - .17 * i, STONE)
    for k in (.8, 3.0): beam(f"Step_Wall_{k}", (k, -2.6, .55), (k, -4.1, .10), .22, .55, STONE); candles("c", (k, -2.8, .80), (k, -3.9, .46), .4, .24)
    door("FrontDoor", "S", 0, 1.9, (0.40, 0.12, 0.10, 1), w=1.0, h=2.1, frame=TRIM, z=Z, t=.25); door("BackDoor", "N", 10, 1.9, TRIM, w=1.0, h=2.1, frame=TRIM, z=Z, t=.25); bx("FrontDoor_Out", 1.4, 2.4, -.28, -.20, Z, Z + 2.1, (0.40, 0.12, 0.10, 1)); [bx(f"FrontDoor_OutP{i}", 1.52 + .46 * (i % 2), 1.86 + .46 * (i % 2), -.30, -.28, Z + (.2 if i < 2 else 1.2), Z + (.95 if i < 2 else 1.9), (0.32, 0.09, 0.08, 1)) for i in range(4)]; [bx(f"FrontDoor_Casing_{k}", 1.9 + k * .58 - .08, 1.9 + k * .58 + .08, -.34, -.25, Z, Z + 2.3, TRIM) for k in (-1, 1)]; bx("FrontDoor_Head", 1.2, 2.6, -.36, -.25, Z + 2.14, Z + 2.34, TRIM)
    make_tube("Wreath", [(1.9 + .24 * math.cos(t * math.tau / 20), -.36, Z + 1.55 + .24 * math.sin(t * math.tau / 20)) for t in range(21)], .07, GREEN, segments=8); ball("Wreath_Bow", 1.9, -.43, Z + 1.30, .08, (0.72, 0.12, 0.10, 1), squash=.8); [C.box(1.9 + .26 * math.cos(t), -.44, Z + 1.55 + .26 * math.sin(t), .03, .03, .03, FLAME) for t in range(8)]
    for k in (.55, 3.25): make_cyl(f"PorchLamp_{k}", (k, -.42, Z + 1.75), .075, .26, FLAME, segments=8); make_taper_cyl(f"PorchLamp_{k}_Cap", (k, -.42, Z + 1.95), .11, .02, .12, BLACK, segments=8); rod(f"PorchLamp_{k}_Arm", (k, -.26, Z + 1.6), (k, -.42, Z + 1.62), .02, BLACK)
    from _props.furniture import make_chair
    make_chair("PorchChair_A", 4.1, -1.3, yaw=3.0, wood=TRIM, z0=Z); make_chair("PorchChair_B", 6.1, -1.2, yaw=3.3, wood=TRIM, z0=Z)


def inside():
    """the hall with its register, and the sitting room"""
    W = (0.62, 0.60, 0.48, 1); bx("Wall_Hall_W_a", .15, .30, 0, 3.4, Z, Z + H, W); bx("Wall_Hall_W_b", .15, .30, 5.4, 10, Z, Z + H, W); bx("Wall_Hall_W_c", .15, .30, 3.4, 5.4, Z + 2.25, Z + H, W); [bx(f"Hall_Casing_{k}", .10, .35, y - .06, y + .06, Z, Z + 2.33, TRIM) for k, y in enumerate((3.4, 5.4))]; bx("Hall_Casing_T", .10, .35, 3.34, 5.46, Z + 2.25, Z + 2.37, TRIM); bx("Wall_Hall_E", 3.55, 3.7, 0, 10, Z, Z + H, W); bx("Wall_Back", -7, .15, 8.6, 8.75, Z, Z + H, W)
    # hall: stair going up, a desk with the register, the album and the camera beside it
    b = Batch("Stair"); [b.box(3.0, 9.3 - .28 * i, Z, 1.05, .30, .19 * (i + 1), (0.40, 0.27, 0.17, 1) if i % 2 else (0.44, 0.30, 0.19, 1)) for i in range(15)]; b.done(); beam("Stair_Rail", (2.44, 9.3, Z + 1.0), (2.44, 5.3, Z + 3.7), .07, .06, (0.30, 0.18, 0.11, 1)); [rod(f"Stair_Baluster_{i}", (2.46, 9.3 - .28 * i, Z + .19 * (i + 1)), (2.46, 9.3 - .28 * i, min(Z + H, Z + 1.0 + .19 * i)), .018, TRIM) for i in range(11)]; make_lathe("Stair_Newel", (2.44, 9.5, Z), [(0, 0), (.08, 0), (.08, .3), (.05, .4), (.05, .9), (.09, 1.0), (.09, 1.1), (0, 1.18)], (0.30, 0.18, 0.11, 1))
    D = (0.34, 0.21, 0.13, 1); table("RegisterDesk", 1.15, 2.4, .62, 1.55, .88, D, leg=.07, z=Z, yaw=0); [bx(f"RegisterDesk_Drawer_{k}", 1.45, 1.475, 2.4 + k * .48 - .21, 2.4 + k * .48 + .21, Z + .68, Z + .80, shade(D, 1.2)) for k in (-1, 0, 1)]
    make_rot_box("Register", (1.15, 2.05, Z + .90), (.34, .46, .035), (0.88, 0.85, 0.76, 1), yaw=.12); make_rot_box("Register_Gutter", (1.15, 2.05, Z + .92), (.34, .012, .006), (0.50, 0.46, 0.40, 1), yaw=.12); rod("Register_Pen", (1.30, 1.90, Z + .925), (1.24, 2.05, Z + .94), .006, BLACK); make_rot_box("Album", (1.13, 2.68, Z + .91), (.36, .52, .055), (0.50, 0.16, 0.14, 1), yaw=-.1); make_rot_box("Album_Pages", (1.13, 2.68, Z + .945), (.33, .49, .02), (0.16, 0.15, 0.15, 1), yaw=-.1); [make_rot_box(f"Album_Print_{i}", (1.05 + .16 * (i // 2), 2.56 + .24 * (i % 2), Z + .958), (.10, .09, .006), (0.92, 0.90, 0.86, 1), yaw=-.1 + .06 * i) for i in range(4)]
    make_soft_box("Polaroid_Body", (1.18, 3.02, Z + .95), (.15, .13, .13), (0.14, 0.14, 0.15, 1), round=.2); make_cyl("Polaroid_Lens", (1.27, 3.02, Z + .94), .035, .05, BLACK, axis="X", segments=12); make_rot_box("Polaroid_Stripe", (1.255, 3.02, Z + .995), (.01, .11, .02), (0.86, 0.50, 0.20, 1)); table_lamp("DeskLamp", 1.0, 1.72, Z + .88, .46); frame("Hall_Picture_A", "W", .30, 1.1, Z + 1.6, .5, .62, D, (0.40, 0.46, 0.44, 1)); frame("Hall_Picture_B", "W", .30, 2.4, Z + 1.7, .8, .55, D, (0.36, 0.42, 0.50, 1)); rug("Hall_Rug", 1.3, 2.6, .6, 4.6, (0.44, 0.16, 0.14, 1), z=Z)
    # the sitting room: tree in the bay, the fire, sofa and chairs, cocoa and cookies
    tx, ty = -3.3, -.45; make_cyl("Tree_Bucket", (tx, ty, Z + .20), .24, .40, (0.46, 0.14, 0.12, 1), segments=16); rod("Tree_Trunk", (tx, ty, Z + .3), (tx, ty, Z + 2.4), .05, (0.28, 0.20, 0.14, 1), 8); rnd = random.Random(2)
    for i in range(6): f = i / 6; make_taper_cyl(f"Tree_Tier_{i}", (tx, ty, Z + .62 + 1.72 * f + .20), .80 * (1 - f) + .16, .10 * (1 - f) + .02, .52, shade((0.12, 0.26, 0.15, 1), 1 + .08 * (i % 2)), segments=14)
    o = Batch("Tree_Ornaments")
    for i in range(110): f = i / 110; r = .84 * (1 - f) + .06; a = i * 2.399; X, Y, zz = tx + math.cos(a) * r, ty + math.sin(a) * r, Z + .56 + 1.95 * f; (o.box(X, Y, zz, .035, .035, .05, FLAME) if i % 3 else o.bush(X, Y, zz - .04, .045, .085, ((0.70, 0.14, 0.12, 1), (0.84, 0.66, 0.26, 1), (0.30, 0.42, 0.60, 1))[i // 3 % 3], 8))
    o.cone(tx, ty, Z + 2.42, .10, .20, (1.0, .88, .50, 1), 5); [o.box(tx + .55 * math.cos(i * 1.1), ty + .35 + .4 * abs(math.sin(i * 1.1)), Z, .26 + .06 * (i % 2), .22, .14 + .05 * (i % 3), ((0.62, 0.14, 0.12, 1), (0.16, 0.34, 0.24, 1), (0.76, 0.66, 0.44, 1))[i % 3], yaw=i * .5) for i in range(7)]; o.done()
    rug("Sitting_Rug", -5.6, -1.2, 2.2, 6.2, (0.46, 0.22, 0.18, 1), (0.24, 0.26, 0.24, 1), z=Z)
    B = (0.46, 0.27, 0.21, 1); bx("Fire_Breast", -7, -6.45, 3.2, 5.4, Z, Z + H, B); bx("Fire_Mouth", -6.46, -6.42, 3.75, 4.85, Z + .08, Z + .85, BLACK); [bx(f"Fire_Jamb_{k}", -6.45, -6.30, 4.3 + k * .72 - .16, 4.3 + k * .72 + .16, Z, Z + 1.18, TRIM) for k in (-1, 1)]; bx("Fire_Lintel", -6.45, -6.30, 3.42, 5.18, Z + .90, Z + 1.18, TRIM); bx("Fire_Mantel", -6.48, -6.15, 3.2, 5.4, Z + 1.18, Z + 1.26, TRIM); bx("Fire_Hearth", -6.45, -5.9, 3.3, 5.3, Z, Z + .06, STONE)
    for i in range(3): rod(f"Fire_Log_{i}", (-6.34, 4.0 + .05 * i, Z + .16 + .10 * (i == 1)), (-6.34 + .03 * i, 4.65 - .04 * i, Z + .18 + .08 * (i == 1)), .055, (0.24, 0.17, 0.12, 1), 8); make_taper_cyl(f"Fire_Flame_{i}", (-6.33, 4.12 + .18 * i, Z + .42), .10, .01, .36 + .08 * (i == 1), (1.0, .56, .18, 1), segments=7)
    make_tube("Mantel_Garland", catenary((-6.2, 3.2, Z + 1.30), (-6.2, 5.4, Z + 1.30), .06), .07, GREEN, segments=6); candles("c", (-6.25, 3.4, Z + 1.27), (-6.25, 5.2, Z + 1.27), .3, .24); [make_soft_box(f"Stocking_{i}", (-6.13, 3.75 + .37 * i, Z + .98), (.07, .15, .30), (0.64, 0.14, 0.12, 1) if i % 2 else (0.86, 0.82, 0.72, 1), round=.3) for i in range(4)]; frame("Mantel_Picture", "W", -6.45, 4.3, Z + 2.0, 1.2, .8, (0.56, 0.44, 0.22, 1), (0.30, 0.38, 0.46, 1))
    S = (0.40, 0.44, 0.34, 1); make_soft_box("Sofa_Base", (-3.2, 6.3, Z + .30), (2.2, .9, .34), S, round=.2); [make_soft_box(f"Sofa_Seat_{k}", (-3.2 + k * .52, 6.22, Z + .50), (1.0, .72, .18), shade(S, 1.1), round=.3) for k in (-1, 1)]; make_soft_box("Sofa_Back", (-3.2, 6.68, Z + .72), (2.2, .24, .62), S, round=.25); [make_soft_box(f"Sofa_Arm_{k}", (-3.2 + k * 1.16, 6.28, Z + .46), (.24, .95, .52), S, round=.3) for k in (-1, 1)]; make_soft_box("Sofa_Cushion", (-4.0, 6.42, Z + .74), (.42, .18, .40), (0.62, 0.18, 0.14, 1), yaw=.2, round=.5); [bx(f"Sofa_Foot_{i}", -3.2 + a - .04, -3.2 + a + .04, 6.3 + c - .04, 6.3 + c + .04, Z, Z + .14, D) for i, (a, c) in enumerate(((-1.0, -.38), (1.0, -.38), (-1.0, .38), (1.0, .38)))]
    [placed(lambda n=n: armchair(n, 0, 0, 0, (0.50, 0.22, 0.18, 1), D), (x, y, Z), yaw=a) for n, x, y, a in (("ChairA", -5.1, 2.9, 2.5), ("ChairB", -1.3, 3.2, -2.4))]
    table("LowTable", -3.2, 4.4, 1.25, .72, .44, D, leg=.06, z=Z); make_cyl("Cookies_Plate", (-3.15, 4.42, Z + .45), .17, .018, (0.90, 0.88, 0.82, 1), segments=20); [make_cyl(f"Cookie_{i}", (-3.15 + .10 * math.cos(i * 1.05) * (i < 6), 4.42 + .10 * math.sin(i * 1.05) * (i < 6), Z + .468 + (.014 if i > 5 else 0)), .042, .014, (0.62, 0.42, 0.22, 1), segments=10) for i in range(8)]
    for i, (x, y) in enumerate(((-3.6, 4.25), (-3.55, 4.6), (-2.78, 4.22), (-2.74, 4.62))): make_lathe(f"Cocoa_{i}", (x, y, Z + .44), [(0, 0), (.034, 0), (.040, .09), (.034, .09), (.030, .075), (0, .075)], (0.86, 0.84, 0.78, 1) if i % 2 else (0.30, 0.44, 0.40, 1), segments=12); make_cyl(f"Cocoa_{i}_Top", (x, y, Z + .522), .032, .012, (0.34, 0.20, 0.13, 1), segments=12); make_tube(f"Cocoa_{i}_Handle", [(x + .036, y, Z + .515), (x + .065, y, Z + .50), (x + .062, y, Z + .465), (x + .036, y, Z + .46)], .007, (0.86, 0.84, 0.78, 1), segments=5)
    bookcase("Bookcase", "N", 8.6, -6.4, -4.6, Z + 2.1, D, shelves=5, z0=Z, seed=3); frame("Sitting_Picture", "N", 8.6, -2.6, Z + 1.75, 1.3, .9, D, (0.34, 0.42, 0.50, 1)); placed(lambda: floor_lamp("SittingLamp", 0, 0), (-1.0, 7.4, Z))
    table("SideTable", -5.95, 6.6, .5, .5, .58, D, leg=.05, z=Z); table_lamp("SideLamp", -5.95, 6.6, Z + .58, .5)
    [curtain(f"BayCurtain_{k}", "S", 0, *u, Z + .05, Z + 2.68, (0.50, 0.16, 0.14, 1), folds=5, out=.06) for k, u in enumerate(((-6.05, -5.62), (-.98, -.55)))]


def garden():
    rnd = random.Random(12); LILY = (0.94, 0.93, 0.88, 1)
    bx("Lawn", -60, 60, -10.6, 90, -.5, 0, LAWN); bx("Road", -200, 200, -17.4, -10.8, -.5, -.04, (0.20, 0.20, 0.22, 1)); bx("Woods_Floor", -120, 120, -90, -17.4, -.5, .02, (0.16, 0.17, 0.11, 1)); bx("Drive", 9.5, 14.0, -11, 6, -.4, .03, (0.30, 0.29, 0.28, 1)); bx("Field_Far", -200, 200, 90, 260, -.6, -.1, LAWN)
    path = [(1.9, -4.3), (1.9, -7.0), (3.4, -8.6), (9.4, -8.8)]
    for i in range(24):
        L = [math.dist(a, b) for a, b in zip(path, path[1:])]; d = sum(L) * (i + .5) / 24; k = 0
        while d > L[k]: d -= L[k]; k += 1
        t = d / L[k]; x, y = path[k][0] + (path[k + 1][0] - path[k][0]) * t, path[k][1] + (path[k + 1][1] - path[k][1]) * t; make_rot_box(f"Path_Flag_{i}", (x, y, .02), (1.15, .60, .07) if k == 1 or k == 0 else (.60, 1.15, .07), shade(STONE, 1.0 + .12 * (i % 3)), yaw=.05 * math.sin(i * 3))
    # the low stone wall by the road and its beds; lilies in flower, clipped bushes, frost on everything
    for i in range(34): x = -14.5 + .70 * i; (make_rot_box(f"GardenWall_{i}", (x, -9.4 + .12 * math.sin(i), .24), (.74, .42 + .06 * (i % 3), .56 + .06 * (i % 2)), shade(STONE, .85 + .09 * (i % 4)), yaw=.05 * math.sin(i * 2)) if x < 8.8 else None)
    f = Batch("Lilies"); lv = Batch("Lily_Leaves")
    for i in range(150):
        x, y = rnd.uniform(-14, .8), rnd.uniform(-8.8, -5.6)
        if math.hypot(x + 8.4, y + 7.4) < .8: continue
        h = rnd.uniform(.45, .85); lv.cone(x, y, 0, .10, h * .9, shade((0.20, 0.32, 0.18, 1), rnd.uniform(.8, 1.3)), 4, yaw=i); [f.cone(x + .09 * math.cos(q * 2.1 + i), y + .09 * math.sin(q * 2.1 + i), h * .82 + .05 * q, .015, .13, LILY, 6, r1=.085) for q in range(3)]
    f.done(); lv.done()
    for i, (x, y, r, h) in enumerate(((-1.4, -4.2, .75, 1.1), (-.3, -3.5, .55, .9), (-3.2, -3.4, .7, .9), (-5.0, -3.0, .8, 1.1), (-6.8, -2.0, .8, 1.3), (4.2, -3.9, .8, 1.0), (5.6, -3.7, .7, .9), (7.2, -3.6, .8, 1.2), (4.6, -5.4, .6, .7), (6.2, -5.6, .65, .7), (-8.6, -1, 1.0, 1.6), (8.4, -1.2, .8, 1.4))): bush(f"Bush_{i}", x, y, r, h, col=(0.15, 0.23, 0.13, 1), seed=i); [C.box(x + r * .8 * math.cos(k * 1.3), y + r * .8 * math.sin(k * 1.3), h * (.45 + .4 * ((k * 3) % 5) / 5), .03, .03, .04, FLAME) for k in range(5)]
    # the rows to walk along: long beds, each in bloom for the season, east and behind the house
    r = Batch("Garden_Rows"); COL = [(0.86, 0.84, 0.80, 1), (0.66, 0.24, 0.34, 1), (0.60, 0.42, 0.62, 1), (0.84, 0.70, 0.34, 1), (0.72, 0.16, 0.14, 1)]
    for j in range(9):
        y = -4 + 3.4 * j; r.box(29, y, 0, 28, 1.3, .12, (0.22, 0.17, 0.12, 1)); r.box(29, y - .72, 0, 28, .10, .20, STONE); r.box(29, y + .72, 0, 28, .10, .20, STONE); r.box(29, y + 1.7, 0, 28, 1.1, .03, (0.48, 0.44, 0.38, 1))
        for i in range(66): x = 15.4 + .42 * i; h = .35 + .25 * ((i * 7 + j * 3) % 5) / 5; r.bush(x, y + .25 * math.sin(i * 1.7), .08, .24, h, shade((0.18, 0.27, 0.15, 1), .85 + .1 * (i % 4)), 6); r.box(x + .06, y + .25 * math.sin(i * 1.7) - .06, h + .04, .13, .13, .07, COL[(j + i // 9) % 5], yaw=i)
    for j in range(8):
        x = -14 + 4 * j; r.box(x, 30, 0, 1.3, 26, .12, (0.22, 0.17, 0.12, 1)); r.box(x + 1.9, 30, 0, 1.1, 26, .03, (0.48, 0.44, 0.38, 1))
        for i in range(50): y = 17.5 + .5 * i; h = .4 + .3 * ((i * 5 + j) % 4) / 4; r.bush(x + .2 * math.sin(i * 1.9), y, .08, .28, h, (0.17, 0.26, 0.15, 1), 6); r.box(x + .2 * math.sin(i * 1.9), y, h + .05, .15, .15, .08, COL[(j + i // 8) % 5], yaw=i)
    r.done()
    for i in range(11): x = 15 + 2.8 * i; make_lathe(f"Topiary_{i}", (x, 27.4, 0), [(0, 0), (.5, .0), (.62, .5), (.42, 1.4), (.1, 2.2), (0, 2.3)], GREEN, segments=10); [C.box(x + .5 * math.cos(k * 2.4) * (1 - k / 9), 27.4 + .5 * math.sin(k * 2.4) * (1 - k / 9), .4 + .2 * k, .035, .035, .045, FLAME) for k in range(9)]
    for i in range(7): p = (14.8 + .15 * i, -5 + 5.2 * i); make_lathe(f"PathLight_{i}", (*p, 0), [(0, 0), (.05, 0), (.04, .5), (.10, .52), (.10, .66), (.14, .68), (0, .78)], BLACK, segments=8); C.cone(*p, .53, .085, .12, FLAME, 8, r1=.085)
    # the sign on its post by the road; its words are left to the game
    sx, sy = -8.4, -7.4; [beam(f"Sign_Post_{k}", (sx + k * .95, sy, -.2), (sx + k * .95, sy, 2.7), .14, .14, TRIM) for k in (-1, 1)]; beam("Sign_Beam", (sx - 1.15, sy, 2.62), (sx + 1.15, sy, 2.62), .12, .14, TRIM); bx("Sign_Board", sx - .74, sx + .74, sy - .035, sy + .035, 1.30, 2.32, (0.10, 0.18, 0.14, 1)); [bx(f"Sign_Edge_{i}", *a, sy - .05, sy + .05, *b, (0.74, 0.60, 0.28, 1)) for i, (a, b) in enumerate((((sx - .76, sx + .76), (2.28, 2.34)), ((sx - .76, sx + .76), (1.28, 1.34)), ((sx - .78, sx - .72), (1.28, 2.34)), ((sx + .72, sx + .78), (1.28, 2.34))))]; [rod(f"Sign_Chain_{k}", (sx + k * .6, sy, 2.32), (sx + k * .6, sy, 2.56), .012, BLACK) for k in (-1, 1)]; make_cyl("Sign_Lamp", (sx, sy - .22, 2.52), .09, .10, FLAME, segments=10); rod("Sign_LampArm", (sx, sy, 2.60), (sx, sy - .22, 2.58), .015, BLACK); candles("c", (sx - 1.1, sy, 2.69), (sx + 1.1, sy, 2.69), .3)
    for i, (x, y, h, q) in enumerate(((-12, 1, 13, 2.8), (-14.5, 7, 15, 3.0), (-11.5, 12, 14, 2.8), (-17, -3, 12, 2.6), (-18, 14, 16, 3.2), (12, 14, 13, 2.6), (48, 10, 15, 3), (50, -2, 14, 3), (47, 24, 16, 3.2), (-24, 4, 16, 3.2), (-22, 22, 15, 3.0))): fir(f"Fir_{i}", x, y, 0, h, q, seed=i)
    for i in range(44): fir(f"Woods_{i}", -46 + 2.15 * i + rnd.uniform(-.6, .6), -20.5 - 4.2 * (i % 3) - rnd.uniform(0, 2), 0, rnd.uniform(11, 17), rnd.uniform(2.4, 3.2), seed=i + 70, col=(0.12, 0.18, 0.13, 1))
    for i in range(30): bush(f"WoodsBrush_{i}", -40 + 2.8 * i, -18.6 - .6 * (i % 2), .8, .9, col=(0.13, 0.18, 0.11, 1), seed=i)
    # the headland, the trail going up it, the light
    def hill(x, y): d = math.hypot((x - 62) / 42, (y - 92) / 40); return 17 * max(0, 1 - d * d) - .4
    painted_ground("Headland", 14, 112, 50, 136, 2.0, hill, lambda x, y, z: (0.46, 0.42, 0.34, 1) if abs(x - (22 + .82 * (y - 40) + 4 * math.sin(y * .12))) < 1.4 and z > 0 else shade((0.16, 0.21, 0.13, 1), .9 + .2 * abs(math.sin(x * .7) * math.sin(y * .5))), skirt=4)
    for i in range(12): a = i / 11; x, y = 17 + 2 * a, 24 + 27 * a; make_rot_box(f"Trail_{i}", (x + 1.5 * math.sin(i), y, .02), (1.3, 2.5, .05), (0.42, 0.38, 0.30, 1), yaw=.1)
    X, Y, zz = 62, 92, hill(62, 92); make_taper_cyl("Lighthouse_Tower", (X, Y, zz + 7), 2.1, 1.35, 14.4, (0.78, 0.76, 0.72, 1), segments=18); make_cyl("Lighthouse_Gallery", (X, Y, zz + 14.3), 1.9, .25, BLACK, segments=18); make_cyl("Lighthouse_Lamp", (X, Y, zz + 15.3), 1.05, 1.8, (1.0, .96, .80, 1), segments=14); make_taper_cyl("Lighthouse_Cap", (X, Y, zz + 16.8), 1.35, .1, 1.2, BLACK, segments=14); [rod(f"Lighthouse_Rail_{i}", (X + 1.8 * math.cos(i * .52), Y + 1.8 * math.sin(i * .52), zz + 14.4), (X + 1.8 * math.cos(i * .52), Y + 1.8 * math.sin(i * .52), zz + 15.4), .04, BLACK) for i in range(12)]
    for i in range(26): x, y = rnd.uniform(24, 100), rnd.uniform(56, 120); (fir(f"HeadFir_{i}", x, y, hill(x, y) - .3, rnd.uniform(7, 12), 2.2, seed=i + 130) if math.hypot(x - X, y - Y) > 9 and abs(x - (22 + .82 * (y - 40))) > 4 else None)


def main():
    global C
    clear_scene(); C = Batch("Candles_all"); house(); bay(); porch(); inside(); garden(); C.done(); out("cozier_cottage", gamma=.58)


if __name__ == "__main__": main()
