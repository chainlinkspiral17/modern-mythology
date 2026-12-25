"""The House of Glass — vol 2 ch 12 (the screenplay pages), draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol2_ch12x_loose_pages.json:
  node 26 "EXT. THE HOUSE OF GLASS"
  node 27 "An apartment building, modern and stylish, but not very big. Attractive
          people in the foreground talk, point, and walk inside. It quickly becomes
          apparent this is a piece of marketing."
  node 30 "INT. THE HOUSE OF GLASS"   node 31 "A generic white room."
  node 36 "The House of Glass is your new home. There are ten cameras in every room."
  node 39 "INT. PENNY'S ROOM"
  node 40 "Boxes fill the room, opened and unopened. Penny sighs, picks up the remote
          and turns on the television."
  node 43 "Shooting through camera views. Situated high and low"
  node 44 "We push through a hallway of an apartment building, doors line each side,
          staggered. Empty."
The look follows the three paintings (vol2_glass_apartment_ext_day.jpg,
vol2_white_room.jpg, vol2_glass_apartment_monitors.jpg). Every room built has its ten
cameras, high and low; they are counted by camera_ball(). The people and the wall of
monitor pictures are not built.

THE FRONT, x -22..20, y -16..22: three storeys, the glass doors at (4.6, 0), the lobby
behind them; the sea is north-west. Its forecourt is y -14..0.
THE WHITE ROOM at x 100..112, y 0..14, 4.2 m high, two strips of skylight.
THE HALLWAY at x 200..202.2, y 0..30, with Penny's room behind the first door on the
east side (x 202.4..207.4, y 4..10).
NEXT (draft 2): a room for a tenant who has lived there a while; the manager's desk.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import *

CONC, PAVE, SLAT, METAL, WHITE, DK = (0.60, 0.59, 0.57, 1), (0.66, 0.64, 0.60, 1), (0.56, 0.40, 0.26, 1), (0.22, 0.22, 0.23, 1), (0.90, 0.90, 0.89, 1), (0.10, 0.10, 0.11, 1)


def camera_ball(name, x, y, z, up=True, d=None):
    """one of the ten: a white mount, a black dome, a small lens looking into the room"""
    s = -1 if up else 1
    if d is None:
        make_cyl(f"{name}_Mount", (x, y, z + s * .02), .085, .04, WHITE, segments=16); make_blob(f"{name}_Dome", (x, y, z + s * .055), .065, DK, noise=0, squash=1.0, rings=8, segments=14); make_cyl(f"{name}_Lens", (x, y, z + s * .122), .022, .012, (0.34, 0.40, 0.50, 1), segments=10)
    else:                                                    # on a wall: d is the way it looks (x, y)
        make_cyl(f"{name}_Mount", (x + d[0] * .02, y + d[1] * .02, z), .07, .04, WHITE, axis="X" if d[0] else "Y", segments=16); rod(f"{name}_Neck", (x, y, z), (x + d[0] * .10, y + d[1] * .10, z), .02, WHITE); make_blob(f"{name}_Dome", (x + d[0] * .13, y + d[1] * .13, z), .06, DK, noise=0, squash=1.0, rings=8, segments=14); make_cyl(f"{name}_Lens", (x + d[0] * .19, y + d[1] * .19, z), .022, .014, (0.34, 0.40, 0.50, 1), axis="X" if d[0] else "Y", segments=10)


def ten(name, x0, x1, y0, y1, h):
    """ten cameras in a room: the four high corners, two on the ceiling, four low on the walls"""
    n = 0
    for x in (x0 + .22, x1 - .22):
        for y in (y0 + .22, y1 - .22): camera_ball(f"{name}_Cam{n}", x, y, h); n += 1
    for f in (.35, .68): camera_ball(f"{name}_Cam{n}", x0 + .5 * (x1 - x0), y0 + f * (y1 - y0), h); n += 1
    for x, y, d in ((x0, y0 + .22 * (y1 - y0), (1, 0)), (x1, y0 + .80 * (y1 - y0), (-1, 0)), (x0 + .82 * (x1 - x0), y1, (0, -1)), (x0 + .15 * (x1 - x0), y0, (0, 1))): camera_ball(f"{name}_Cam{n}", x, y, .46, d=d); n += 1
    assert n == 10


def planter(name, x0, x1, y0, y1, h, seed=0):
    bx(f"{name}_Box", x0, x1, y0, y1, 0, h, CONC); bx(f"{name}_Soil", x0 + .12, x1 - .12, y0 + .12, y1 - .12, h, h + .02, (0.24, 0.18, 0.14, 1)); rnd = random.Random(seed)
    for i in range(max(3, int((x1 - x0) * (y1 - y0) * 1.6))): x, y = rnd.uniform(x0 + .3, x1 - .3), rnd.uniform(y0 + .25, y1 - .25); (grass(f"{name}_Grass_{i}", x, y, h, rnd.uniform(.5, .9), .30, shade((0.62, 0.56, 0.34, 1), rnd.uniform(.8, 1.2)), 12, i + seed) if i % 3 else ball(f"{name}_Shrub_{i}", x, y, h + .28, rnd.uniform(.32, .46), shade((0.26, 0.38, 0.20, 1), rnd.uniform(.85, 1.2)), squash=.8, noise=.2, seed=i + seed))


def balcony(name, x0, x1, y0, y1, z):
    bx(f"{name}_Slab", x0, x1, y0, y1, z - .28, z, CONC); bx(f"{name}_Under", x0 + .1, x1 - .1, y0 + .1, y1, z - .31, z - .28, SLAT)
    for nm, a in (("S", (x0 + .05, x1 - .05, y0 + .04, y0 + .06)), ("W", (x0 + .04, x0 + .06, y0 + .05, y1)), ("E", (x1 - .06, x1 - .04, y0 + .05, y1))): bx(f"{name}_Glass_{nm}", *a, z + .06, z + 1.02, (0.60, 0.72, 0.78, .28)); bx(f"{name}_Cap_{nm}", a[0] - .02, a[1] + .02, a[2] - .02, a[3] + .02, z + 1.02, z + 1.07, METAL)
    n = int((x1 - x0) / 1.4); [rod(f"{name}_Post_{i}", (x0 + .05 + (x1 - x0 - .1) * i / n, y0 + .05, z), (x0 + .05 + (x1 - x0 - .1) * i / n, y0 + .05, z + 1.04), .018, METAL, 6) for i in range(n + 1)]; plant(f"{name}_Plant", x0 + .5, y0 + .5, z, 1.0, .35, pot=CONC, seed=len(name)); plant(f"{name}_PlantB", x1 - .5, y0 + .45, z, .8, .3, pot=(0.32, 0.32, 0.33, 1), seed=len(name) + 3)


def glazed(name, x0, x1, y, z0, z1, n, door=None):
    """a wall of glass in dark metal, along x"""
    w = (x1 - x0) / n
    for i in range(n + 1): bx(f"{name}_Mull_{i}", x0 + w * i - .035, x0 + w * i + .035, y - .06, y + .06, z0, z1, METAL)
    for nm, z in (("B", z0), ("T", z1 - .08)): bx(f"{name}_Rail_{nm}", x0, x1, y - .06, y + .06, z, z + .08, METAL)
    for i in range(n): bx(f"{name}_Pane_{i}", x0 + w * i + .035, x0 + w * (i + 1) - .035, y - .01, y + .01, z0 + .08, z1 - .08, GLASS) if i != door else None


def front():
    bx("Pavement", -26, 24, -15, 0, -.4, 0, PAVE); [bx(f"Pave_JointX_Stock_{i}", -26 + 1.5 * i - .008, -26 + 1.5 * i + .008, -15, 0, 0, .003, shade(PAVE, .72)) for i in range(34)]; [bx(f"Pave_JointY_Stock_{i}", -26, 24, -15 + 1.5 * i - .008, -15 + 1.5 * i + .008, 0, .003, shade(PAVE, .72)) for i in range(11)]
    H = 3.5
    # the shell: lobby floor, floors above, solid concrete at the east end, slatted fins between the bays
    bx("Slab_0", -9, 16, 0, 15, -.35, .02, (0.70, 0.67, 0.62, 1)); [bx(f"Slab_{i}", -9.3 + (0 if i < 3 else .3), 16, -.3, 15, H * i - .35, H * i, CONC) for i in (1, 2, 3)]; bx("Roof_Cap", -9.6, 16.3, -.9, 15.2, H * 3, H * 3 + .30, METAL)
    bx("East_Block", 10.6, 18.5, -2.2, 15, 0, 10.9, CONC); [bx(f"East_Joint_Stock_{i}", 10.59, 18.51, -2.21, 15, 1.35 * i, 1.35 * i + .012, shade(CONC, .75)) for i in range(1, 8)]; bx("Back_Wall", -9, 16, 14.8, 15, 0, 10.5, CONC); bx("West_Wall_Low", -9.2, -9, 6, 15, 0, 10.5, CONC)
    for f in (0, 1, 2):
        z0, z1 = H * f + .0, H * (f + 1) - .35
        if f == 0: glazed("Front_0W", -9, 2.6, 0, z0, z1, 6); glazed("Front_0E", 7.0, 10.6, 0, z0, z1, 2); glazed("Door_Over", 2.6, 7.0, 0, 2.62, z1, 2)
        else: glazed(f"Front_{f}", -9, 10.6, 0, z0, z1, 10)
        for i in range(3): W = -9.1; bx(f"West_{f}_Mull_{i}", W - .06, W + .06, 3 * i - .035, 3 * i + .035, z0, z1, METAL)
        bx(f"West_{f}_Glass", -9.11, -9.09, 0, 6, z0 + .05, z1 - .05, GLASS)
        if f: # rooms up there: a back wall, a curtain, a lamp, a plant
            bx(f"Room_{f}_Back", -9, 10.6, 5.0, 5.1, z0, z1, (0.78, 0.74, 0.68, 1)); [bx(f"Room_{f}_Div_{i}", x - .06, x + .06, .1, 5, z0, z1, (0.80, 0.77, 0.72, 1)) for i, x in enumerate((-2.4, 4.2))]; [curtain(f"Room_{f}_Curtain_{i}", "S", 0, x, x + 1.3, z0 + .05, z1 - .1, (0.86, 0.84, 0.78, 1), folds=7, out=.15) for i, x in enumerate((-8.8, -2.2, 4.4, 9.1))]; [table_lamp(f"Room_{f}_Lamp_{i}", x, 3.4, z0 + .55, .55) for i, x in enumerate((-6, 1.0, 7.4))]; [bx(f"Room_{f}_Chest_{i}", x - .5, x + .5, 3.1, 3.7, z0, z0 + .55, SLAT) for i, x in enumerate((-6, 1.0, 7.4))]
    for k, (x0, x1) in enumerate(((1.1, 2.5), (7.1, 8.0))):   # the slatted timber fins, ground to roof
        for i in range(int((x1 - x0) / .16)): bx(f"Fin_{k}_Stock_{i}", x0 + .16 * i, x0 + .16 * i + .07, -.42, -.12, 0, 10.5, shade(SLAT, .9 + .1 * (i % 3)))
        [bx(f"Fin_{k}_Rail_{f}", x0, x1, -.14, -.08, H * f + 1.6, H * f + 1.7, METAL) for f in range(3)]
    balcony("BalcA", -8.4, -2.6, -2.6, -.06, H); balcony("BalcB", -10.6, -5.0, -2.2, -.06, 2 * H); balcony("BalcC", -2.0, .8, -1.9, -.06, 2 * H); balcony("BalcD", 3.0, 6.8, -1.6, -.06, 2 * H)
    # the way in: a canopy, a pair of tall glass doors standing open, the house number left off
    bx("Canopy", .8, 10.6, -3.6, 0, 3.02, 3.34, METAL); bx("Canopy_Soffit", 1.0, 10.5, -3.45, -.05, 2.98, 3.02, SLAT); [make_cyl(f"Canopy_Light_{i}", (1.9 + 1.6 * i, -1.8, 2.97), .085, .03, (1.0, .92, .74, 1), segments=14) for i in range(6)]
    for k, x in ((-1, 3.55), (1, 6.05)): a = 1.35 * k; c, s = math.cos(a), math.sin(a); make_rot_box(f"Door_{k:+d}_Glass", (x + (-k) * 0 + .0, -.55, 1.32), (.02, 1.10, 2.5), GLASS); [bx(f"Door_{k:+d}_{nm}", x - .035, x + .035, *q, METAL) for nm, q in (("A", (-1.12, -1.05, .02, 2.6)), ("B", (-.05, .02, .02, 2.6)), ("T", (-1.12, .02, 2.54, 2.6)), ("F", (-1.12, .02, .02, .12)))]; rod(f"Door_{k:+d}_Pull", (x - k * .07, -.95, .8), (x - k * .07, -.95, 1.9), .022, STEEL, 8)
    glazed("Door_SideL", 2.6, 3.5, 0, 0, 2.62, 1); glazed("Door_SideR", 6.1, 7.0, 0, 0, 2.62, 1); bx("Door_Mat", 3.7, 5.9, -.9, 1.2, .02, .035, DK)
    # the lobby: a ring of light, a sofa and chairs, a counter, plants, lift doors, its ten cameras
    bx("Lobby_Back", -9, 10.6, 8.6, 8.75, 0, H - .35, (0.86, 0.83, 0.77, 1)); [bx(f"Lobby_Slat_Stock_{i}", -3 + .22 * i, -2.9 + .22 * i, 8.5, 8.6, 0, H - .35, SLAT) for i in range(26)]; make_tube("Lobby_Ring", [(4.6 + 1.0 * math.cos(t), 4.2 + 1.0 * math.sin(t), 2.55) for t in [math.tau * i / 32 for i in range(33)]], .045, (1.0, .93, .78, 1), segments=8); [rod(f"Lobby_Ring_Wire_{i}", (4.6 + math.cos(i * 2.1), 4.2 + math.sin(i * 2.1), 2.55), (4.6, 4.2, 3.14), .006, DK, 5) for i in range(3)]
    make_soft_box("Lobby_Sofa_Seat", (1.2, 6.6, .32), (2.5, .95, .36), (0.62, 0.58, 0.52, 1), round=.2); make_soft_box("Lobby_Sofa_Back", (1.2, 7.05, .62), (2.5, .24, .56), (0.62, 0.58, 0.52, 1), round=.25); [make_soft_box(f"Lobby_Sofa_Arm_{k}", (1.2 + k * 1.32, 6.65, .42), (.24, .95, .46), (0.58, 0.54, 0.48, 1), round=.25) for k in (-1, 1)]; round_table("Lobby_Table", 1.2, 5.2, .55, .40, SLAT, METAL); armchair("Lobby_ChairA", -.6, 4.4, 2.4, (0.30, 0.36, 0.40, 1), SLAT); armchair("Lobby_ChairB", 2.9, 4.2, -2.4, (0.30, 0.36, 0.40, 1), SLAT); rug("Lobby_Rug", -1.6, 4.0, 3.4, 7.6, (0.78, 0.75, 0.68, 1), z=.02)
    bx("Lobby_Counter", 7.4, 10.0, 6.2, 7.0, 0, 1.08, SLAT); bx("Lobby_CounterTop", 7.3, 10.1, 6.1, 7.1, 1.08, 1.14, WHITE); bx("Lobby_Screen", 8.6, 9.1, 6.6, 6.64, 1.18, 1.52, DK); bx("Lobby_ScreenFoot", 8.8, 8.9, 6.55, 6.7, 1.14, 1.2, DK); [bx(f"Lobby_Lift_{k}", 5.6 + .62 * k, 6.18 + .62 * k, 8.54, 8.6, 0, 2.3, STEEL) for k in (0, 1)]; bx("Lobby_LiftFrame", 5.45, 6.95, 8.56, 8.62, 0, 2.45, METAL); plant("Lobby_PlantA", 6.6, 1.6, .02, 2.0, .7, pot=CONC, seed=2); plant("Lobby_PlantB", -3.4, 7.4, .02, 1.8, .65, pot=CONC, seed=5); plant("Lobby_PlantC", 9.7, 2.0, .02, 1.7, .6, pot=CONC, seed=8)
    ten("Lobby", -9, 10.6, .1, 8.5, H - .35)
    planter("Planter_A", -9.6, -1.6, -4.6, -2.8, .85, 1); planter("Planter_B", 11.2, 17.6, -5.2, -2.4, 1.1, 2); planter("Planter_C", -1.2, .6, -4.2, -.9, .7, 3); planter("Planter_D", -26, -13, -5, -1.0, .6, 4); planter("Planter_E", 8.2, 10.4, -4.6, -3.7, .55, 6)
    for i, (x, y, h, z) in enumerate(((-6.6, -3.7, 4.0, .8), (-.3, -2.4, 3.4, .7), (13.6, -3.8, 4.6, 1.1), (16.4, -3.6, 4.0, 1.1), (-18.5, -3, 4.4, .6))): tree(f"Young_Tree_{i}", x, y, h, 1.15, z, (0.44, 0.50, 0.24, 1), seed=i)
    [bx(f"Bench_{i}", x, x + 2.2, -9.0, -8.45, .40, .47, SLAT) for i, x in enumerate((-7.5, 9.0))]; [bx(f"Bench_{i}_Foot_{k}", x + .2 + 1.5 * k, x + .5 + 1.5 * k, -8.95, -8.5, 0, .40, CONC) for i, x in enumerate((-7.5, 9.0)) for k in (0, 1)]
    # what one buys the flat for: roofs, firs, headland, sea and stacks to the west and north-west
    bx("Ground_Far", -300, 300, -120, 60, -9, -.42, (0.36, 0.40, 0.24, 1)) ; bx("Drive", -40, 60, -24, -17, -.42, -.10, (0.32, 0.32, 0.33, 1)); bx("Verge", -40, 60, -17, -15, -.42, -.03, (0.34, 0.42, 0.22, 1)); bx("Sea", -900, 300, 58, 900, -40, -34, (0.44, 0.56, 0.64, 1))
    bx("Sea_W", -900, -128, -300, 58, -40, -12.5, (0.44, 0.56, 0.64, 1)); bx("Slope_W", -132, -26.0, -60, 60, -34, -7.0, (0.32, 0.38, 0.22, 1)); hed = [bush(f"Hedge_{i}", -25.4, -15 + 1.2 * i, .6, .55, col=(0.26, 0.36, 0.18, 1), seed=i) for i in range(28)]
    rnd = random.Random(4)
    for i in range(22): x, y = -40 - 13 * (i % 6) - rnd.uniform(0, 3), -24 + 9 * (i // 2 % 8) + rnd.uniform(-2, 2); bx(f"Village_{i}", x - 4, x + 4, y - 3, y + 3, -9, -3.2 - .5 * (i % 6), (0.60, 0.56, 0.50, 1)); loft(f"Village_{i}_Roof", [[(q, y - 3.5, -3.2 - .5 * (i % 6)), (q, y, -1.5 - .5 * (i % 6)), (q, y + 3.5, -3.2 - .5 * (i % 6))] for q in (x - 4.4, x + 4.4)], (0.38, 0.32, 0.30, 1))
    for i in range(52): x, y = -28 - rnd.uniform(0, 60), rnd.uniform(-40, 56); fir(f"Fir_{i}", x, y, -7.2, rnd.uniform(4.5, 8.5) + (4 if y > 20 else 0), rnd.uniform(1.5, 2.4), seed=i, col=(0.18, 0.28, 0.19, 1))
    for i in range(7): make_blob(f"Headland_{i}", (-190 + 44 * i, 150 + 26 * abs(i - 3), -34), 60 - 5 * i, (0.28, 0.35, 0.28, 1), noise=.12, seed=i, squash=.72, rings=7, segments=12)
    [make_blob(f"SeaStack_{i}", (-230 + 36 * i, 120 + 17 * (i % 2), -35), 15 - 3 * i, (0.34, 0.35, 0.34, 1), noise=.22, seed=i, squash=1.3) for i in range(4)]; [fir(f"BackFir_{i}", 24 + 4.0 * i, 4 + 4 * (i % 4), -.4, 12 + i % 5, 2.6, seed=i + 60) for i in range(9)]


def white_room():
    x0, x1, y0, y1, h = 100, 112, 0, 14, 4.2; W = (0.93, 0.93, 0.93, 1)
    room("White", x0, x1, y0, y1, h, W, (0.86, 0.87, 0.88, 1), (0.95, 0.95, 0.95, 1), {"S": [(106, 0, 2.3, 1.1)]}, ceiling=False, t=.3)
    for i, (a, b) in enumerate(((0, 4.0), (6.4, 9.2), (10.3, 14))): bx(f"White_Ceiling_{i}", x0 - .3, x1 + .3, a, b, h, h + .3, W)
    for i, (a, b) in enumerate(((4.0, 6.4), (9.2, 10.3))): bx(f"White_Sky_{i}", x0 + 2.4, x1 - 2.4, a, b, h + .24, h + .30, (1, 1, 1, 1)); [bx(f"White_SkySide_{i}{k}", *q, a, b, h, h + .3, W) for k, q in enumerate(((x0 - .3, x0 + 2.4), (x1 - 2.4, x1 + .3)))]
    for nm, a in (("W", (x0 + .02, x0 + .10, .1, y1 - .1)), ("E", (x1 - .10, x1 - .02, .1, y1 - .1)), ("N", (x0 + .1, x1 - .1, y1 - .10, y1 - .02))): bx(f"White_Cove_{nm}", *a, h - .16, h - .12, (1, 1, 1, 1)); bx(f"White_CoveLip_{nm}", *a, h - .22, h - .16, (0.84, 0.84, 0.85, 1))
    for i in range(1, 5): bx(f"White_FloorJoint_{i}", x0, x1, 2.8 * i - .005, 2.8 * i + .005, 0, .002, (0.76, 0.77, 0.78, 1)); bx(f"White_WallJointW_{i}", x0, x0 + .004, 2.8 * i - .006, 2.8 * i + .006, 0, h - .3, (0.80, 0.80, 0.81, 1)); bx(f"White_WallJointE_{i}", x1 - .004, x1, 2.8 * i - .006, 2.8 * i + .006, 0, h - .3, (0.80, 0.80, 0.81, 1))
    for i in range(1, 5): bx(f"White_WallJointN_{i}", x0 + 2.4 * i - .006, x0 + 2.4 * i + .006, y1 - .004, y1, 0, h - .3, (0.80, 0.80, 0.81, 1))
    door("White_Door", "S", y0, 106, W, w=1.1, h=2.3, frame=(0.82, 0.82, 0.83, 1), t=.3, panels=False, knob=STEEL); ten("White", x0, x1, y0, y1, h)


def hallway():
    x0, x1, y0, y1, h = 200.0, 202.2, 0.0, 30.0, 2.75; W, C = (0.52, 0.52, 0.52, 1), (0.30, 0.31, 0.33, 1); east = [5.0, 11.4, 17.8, 24.2]; west = [2.2, 8.6, 15.0, 21.4, 27.6]
    room("Hall", x0, x1, y0, y1, h, W, C, (0.62, 0.62, 0.61, 1), {"E": [(y, 0, 2.12, .95) for y in east], "W": [(y, 0, 2.12, .95) for y in west], "N": [(201.1, .75, 2.25, 1.3)], "S": [(201.1, 0, 2.2, 1.2)]}, base=(0.24, 0.22, 0.21, 1), t=.2)
    D = (0.22, 0.17, 0.14, 1)
    for i, y in enumerate(west): door(f"HallDoor_W{i}", "W", x0, y, D, w=.95, h=2.12, frame=(0.16, 0.13, 0.11, 1), t=.2, panels=False, knob=STEEL); bx(f"HallDoor_W{i}_Mat", x0 + .02, x0 + .48, y - .4, y + .4, 0, .015, shade(C, 1.4 if i != 1 else 1.9)); make_cyl(f"HallDoor_W{i}_Eye", (x0 - .045, y, 1.55), .014, .02, STEEL, axis="X", segments=8)
    for i, y in enumerate(east):
        if i: door(f"HallDoor_E{i}", "E", x1, y, D, w=.95, h=2.12, frame=(0.16, 0.13, 0.11, 1), t=.2, panels=False, knob=STEEL); bx(f"HallDoor_E{i}_Mat", x1 - .48, x1 - .02, y - .4, y + .4, 0, .015, shade(C, 1.4))
    for nm, y in (("L", east[0] - .475 - .07), ("R", east[0] + .455)): bx(f"PennyDoor_Frame_{nm}", x1 - .03, x1 + .26, y, y + .09, 0, 2.21, (0.16, 0.13, 0.11, 1))
    bx("PennyDoor_Frame_T", x1 - .03, x1 + .26, east[0] - .475, east[0] + .475, 2.10, 2.21, (0.16, 0.13, 0.11, 1)); make_rot_box("PennyDoor_Leaf", (x1 + .66, east[0] - .56, 1.07), (.93, .05, 2.1), D, yaw=-.08); [make_rot_box(f"PennyDoor_Lever_{k}", (x1 + 1.02, east[0] - .56 + k * .06, 1.02), (.12, .02, .025), STEEL, yaw=-.08) for k in (-1, 1)]
    for i in range(10):
        s = -1 if i % 2 else 1; y = 3.6 + 2.85 * i; X = x0 if s < 0 else x1
        if any(abs(y - q) < .75 for q in (west if s < 0 else east)): y += 1.1
        make_soft_box(f"Hall_Sconce_{i}", (X - s * .07, y, 1.78), (.10, .13, .46), (1.0, .93, .76, 1), round=.2); bx(f"Hall_Sconce_{i}_Plate", *sorted((X, X - s * .03)), y - .08, y + .08, 1.5, 2.06, STEEL)
    for i, (s, y) in enumerate(((-1, 5.4), (1, 8.4), (-1, 12.0), (1, 14.6), (-1, 18.2), (1, 21.0))): frame(f"Hall_Print_{i}", "W" if s < 0 else "E", x0 if s < 0 else x1, y, 1.55, .5, .7, DK, ((0.40, 0.40, 0.42, 1), (0.60, 0.58, 0.54, 1), (0.30, 0.32, 0.36, 1))[i % 3])
    for i in range(9): make_cyl(f"Hall_Downlight_{i}", (201.1, 2 + 3.3 * i, h - .012), .075, .022, (1.0, .95, .82, 1), segments=14)
    window("Hall_Window", "N", y1, 201.1, .75, 2.25, 1.3, METAL, 2, 2); skyline("Hall_City", 180, 224, 62, 80, seed=3, hmin=4, hmax=16, col=(0.20, 0.20, 0.25, 1), z=-9, lit=(1.0, .82, .5, 1)); bx("Hall_Bay", 120, 290, 31, 62, -10, -8.6, (0.16, 0.19, 0.24, 1)); door("Hall_End", "S", y0, 201.1, METAL, w=1.2, h=2.2, frame=METAL, panels=False, knob=STEEL)
    bx("Carpet_Edge_W", x0, x0 + .16, y0, y1, 0, .006, shade(C, .7)); bx("Carpet_Edge_E", x1 - .16, x1, y0, y1, 0, .006, shade(C, .7)); ten("Hall", x0, x1, y0, y1, h)


def pennys_room():
    """boxes fill it, opened and unopened; a mattress, a television on a crate, the remote"""
    x0, x1, y0, y1, h = 202.44, 207.8, 3.6, 10.2, 2.75; W = (0.78, 0.76, 0.72, 1); K = [(0.62, 0.46, 0.30, 1), (0.66, 0.50, 0.33, 1), (0.56, 0.41, 0.27, 1)]
    room("Penny", x0, x1, y0, y1, h, W, (0.48, 0.36, 0.25, 1), (0.82, 0.81, 0.78, 1), {"E": [(7.2, .6, 2.3, 2.6)]}, base=(0.88, 0.87, 0.84, 1), t=.18, boards=.16, skip="W"); wall("Penny_Wall_W", "W", x0, x1, 5.6, y1, h, W, (), .04); bx("Penny_Wall_WS", x0 - .04, x0, y0, 4.42, 0, h, W); bx("Penny_Wall_WT", x0 - .04, x0, 4.42, 5.6, 2.21, h, W)
    window("Penny_Window", "E", x1, 7.2, .6, 2.3, 2.6, WHITE, 3, 1, t=.18); rnd = random.Random(9)
    def box(k, x, y, z, w, d, hh, yaw, opened=False):
        c = K[k % 3]; B = lambda nm, u, v, zz, s, cc, **q: make_rot_box(f"Box_{k}_{nm}", (x + u * math.cos(yaw) - v * math.sin(yaw), y + u * math.sin(yaw) + v * math.cos(yaw), z + zz), s, cc, yaw=yaw, **q)
        if not opened: B("Body", 0, 0, hh / 2, (w, d, hh), c); B("Tape", 0, 0, hh + .001, (w + .004, .055, .006), shade(c, 1.35)); [B(f"TapeEnd{q}", q * (w / 2 + .002), 0, hh * .86, (.006, .055, hh * .28), shade(c, 1.35)) for q in (-1, 1)]; B("Mark", 0, -d / 2 - .002, hh * .5, (w * .4, .006, hh * .16), DK)
        else:
            for q in (-1, 1): B(f"SideX{q}", q * (w / 2 - .01), 0, hh / 2, (.02, d, hh), c); B(f"SideY{q}", 0, q * (d / 2 - .01), hh / 2, (w - .04, .02, hh), shade(c, .92)); B(f"FlapY{q}", 0, q * (d / 2 + .10), hh + .02, (w, .22, .012), shade(c, 1.1)); B(f"FlapX{q}", q * (w / 2 + .09), 0, hh - .05, (.012, d, .20), shade(c, 1.05), pitch=q * .7)
            B("Floor", 0, 0, .012, (w - .03, d - .03, .02), c); [make_blob(f"Box_{k}_Inside_{q}", (x + .10 * math.cos(q * 2.3), y + .08 * math.sin(q * 2.3), z + hh * .72), .13, SPINES[(k * 3 + q) % 10], noise=.25, seed=k + q, squash=.6) for q in range(4)]
    L = [(207.2, 4.2, 0, .62, .46, .46, .1, 0), (207.25, 4.25, .46, .55, .42, .38, -.12, 0), (206.5, 4.15, 0, .52, .46, .52, .04, 0), (207.2, 5.1, 0, .60, .50, .42, -.2, 1), (203.0, 9.7, 0, .60, .50, .55, .1, 0), (203.05, 9.68, .55, .52, .46, .40, -.06, 0), (203.1, 9.7, .95, .46, .40, .32, .2, 0), (203.75, 9.75, 0, .55, .46, .48, -.05, 0), (203.8, 9.7, .48, .50, .40, .36, .12, 1), (204.6, 9.7, 0, .60, .50, .40, .02, 1), (203.0, 8.7, 0, .55, .55, .50, -.15, 1), (202.95, 7.8, 0, .50, .46, .46, .08, 0), (203.0, 7.75, .46, .46, .42, .36, .3, 0), (205.0, 4.1, 0, .58, .46, .44, -.08, 0), (205.05, 4.12, .44, .50, .40, .32, .15, 0), (204.2, 5.9, 0, .60, .48, .40, .5, 1), (205.3, 6.2, 0, .46, .40, .34, -.6, 1), (204.4, 7.4, 0, .50, .42, .38, .2, 0)]
    for k, a in enumerate(L): box(k, *a[:7], opened=bool(a[7]))
    make_soft_box("Penny_Mattress", (206.6, 9.05, .13), (1.95, 1.35, .24), (0.86, 0.84, 0.80, 1), round=.2); heap("Penny_Blanket", 206.9, 9.1, .62, .34, [(0.40, 0.46, 0.56, 1), (0.46, 0.52, 0.62, 1)], seed=2, z=.24, n=8); make_soft_box("Penny_Pillow", (205.95, 9.25, .33), (.42, .62, .15), WHITE, yaw=.2, round=.5); make_soft_box("Penny_FloorCushion", (204.9, 8.3, .09), (.6, .6, .16), (0.66, 0.30, 0.26, 1), yaw=.3, round=.4); make_rot_box("Remote", (204.82, 7.85, .02), (.05, .17, .022), DK, yaw=.5); [make_rot_box(f"Remote_Keys_{i}", (204.82 - .02 * i * math.sin(.5), 7.85 + .03 * (i - 1), .034), (.03, .012, .004), (0.6, 0.6, 0.62, 1), yaw=.5) for i in range(3)]
    bx("TV_Crate", 205.75, 206.75, 5.55, 6.0, 0, .44, SLAT) ; make_soft_box("TV_Case", (206.25, 5.72, .73), (.78, .44, .56), (0.16, 0.16, 0.17, 1), round=.12); bx("TV_Screen", 205.94, 206.56, 5.945, 5.965, .52, .94, (0.66, 0.76, 0.86, 1)); [make_cyl(f"TV_Knob_{i}", (206.60 - .0, 5.95, .60 + .08 * i), .016, .02, STEEL, axis="Y", segments=8) for i in range(2)]; make_tube("TV_Cable", [(206.25, 5.5, .6), (206.6, 5.3, .05), (207.3, 5.6, .02), (207.75, 5.6, .30)], .010, DK)
    make_cyl("Penny_Bulb_Rose", (205.0, 7.0, h - .02), .06, .04, WHITE, segments=12); rod("Penny_Bulb_Flex", (205, 7, h), (205, 7, h - .45), .008, DK, 5); ball("Penny_Bulb", 205, 7, h - .50, .055, (1.0, .94, .76, 1)); ten("Penny", x0, x1, y0, y1, h)


def main():
    clear_scene(); front(); white_room(); hallway(); pennys_room(); out("house_of_glass", gamma=.8)


if __name__ == "__main__": main()
