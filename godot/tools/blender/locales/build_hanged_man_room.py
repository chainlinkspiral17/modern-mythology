"""The one-bedroom of discardment — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep22_hanged_man.json:
  7  "two week old fruit in a bowl speckled inside and out with this
      avocado-colored mold. Even t-shirts lay about in corner piles textured of
      crepe paper the Christmas noon after, holed discolored."
  8  "His room a place of discardment, here and there scattered about hard and
      soft plastic wrapper containers"
  9  "Here he is in the corner of a one bedroom, headphones on, blocked out,
      locked in"              13 "content to sit and watch the days go by"
  15 "His taste in music awful barren these days"
Laid out after the painting the scene shows (vol5_prelude_ep22_hanged_man.jpg):
the bedroom through its doorway on the left, the open shelf, the stool with the
bowl, the green armchair in the corner with the headphones on it, the curtained
window on brick. Room x -3.2..3.2, y 0..6.0, 2.8 m high; bedroom north of it.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.furniture import make_bed, make_sofa
from _props.stage_kit import *

WALL, FLOOR, CEIL, TRIM, WOOD, WOOD_DK = (0.60, 0.58, 0.53, 1), (0.40, 0.29, 0.21, 1), (0.70, 0.68, 0.63, 1), (0.66, 0.63, 0.57, 1), (0.42, 0.30, 0.20, 1), (0.28, 0.20, 0.14, 1)
GREEN, SHIRTS = (0.30, 0.34, 0.26, 1), [(0.24, 0.26, 0.30, 1), (0.52, 0.50, 0.46, 1), (0.36, 0.24, 0.24, 1), (0.30, 0.34, 0.36, 1), (0.60, 0.56, 0.48, 1)]
X, D, H = 3.2, 6.0, 2.8


def plastic(name, x, y, kind, yaw=0.0, z=0.0):
    """one thing that was thrown away: a tub, a clamshell, a bottle, a bag, a cup"""
    if kind == 0: make_rot_box(f"{name}_Tub", (x, y, z + .045), (.22, .16, .09), (0.74, 0.80, 0.84, .55), yaw=yaw); make_rot_box(f"{name}_Lid", (x + .05, y + .06, z + .098), (.24, .18, .014), (0.70, 0.76, 0.82, 1), yaw=yaw + .4)
    elif kind == 1: make_rot_box(f"{name}_Clam", (x, y, z + .03), (.22, .22, .06), (0.86, 0.85, 0.80, 1), yaw=yaw); c, s = math.cos(yaw), math.sin(yaw); make_rot_box(f"{name}_ClamLid", (x - s * .13, y + c * .13, z + .12), (.22, .03, .22), (0.86, 0.85, 0.80, 1), yaw=yaw, roll=-.35)
    elif kind == 2: make_cyl(f"{name}_Bottle", (x, y, z + .035), .034, .20, (0.70, 0.78, 0.82, .55), axis="X" if yaw < 1 else "Y", segments=10); make_cyl(f"{name}_Cap", (x + (.12 if yaw < 1 else 0), y + (0 if yaw < 1 else .12), z + .035), .014, .05, (0.24, 0.34, 0.56, 1), axis="X" if yaw < 1 else "Y", segments=8)
    elif kind == 3: ball(f"{name}_Bag", x, y, z + .07, .13, (0.80, 0.80, 0.78, 1), squash=.6, noise=.25, seed=int(x * 10) % 17)
    else: make_lathe(f"{name}_Cup", (x, y, z), [(0, 0), (.032, 0), (.045, .12), (.040, .12), (.028, .01), (0, .01)], (0.72, 0.30, 0.24, 1), segments=12)


def main():
    clear_scene()
    win = [(4.35, .72, 2.35, 1.5)]
    room("Room", -X, X, 0, D, H, WALL, FLOOR, CEIL, {"N": [(-2.15, 0, 2.1, .95)], "E": win, "S": [(-1.9, 0, 2.1, .9)], "W": [(2.6, .85, 2.3, 1.2)]}, base=TRIM, boards=.11, seam=(.27, .19, .14, 1))
    window("Win_E", "E", X, 4.35, .72, 2.35, 1.5, TRIM, cols=1, rows=2); window("Win_W", "W", -X, 2.6, .85, 2.3, 1.2, TRIM, cols=1, rows=2)
    CURT = (0.62, 0.56, 0.44, 1); curtain("Curtain_E_N", "E", X, 4.75, 5.35, .10, 2.52, CURT, folds=7, depth=.06); curtain("Curtain_E_S", "E", X, 3.35, 3.65, .10, 2.52, CURT, folds=4, depth=.06); flat("Curtain_Rod", "E", X, 3.2, 5.5, .08, .11, 2.52, 2.55, WOOD_DK)
    curtain("Curtain_W", "W", -X, 1.95, 3.25, .80, 2.45, (0.36, 0.36, 0.34, 1), folds=11, depth=.05); door("Hall_Door", "S", 0, -1.9, (0.50, 0.47, 0.42, 1), w=.9, h=2.1)
    for i, (u0, u1) in enumerate(((-2.72, -2.625), (-1.675, -1.58))): flat(f"Bed_Doorway_{i}", "N", D, u0, u1, 0, .03, 0, 2.2, TRIM)
    flat("Bed_Doorway_T", "N", D, -2.72, -1.58, 0, .03, 2.1, 2.2, TRIM)
    # the bedroom beyond: a bed nobody has made, clothes, a dark window
    room("Bedroom", -X, 1.4, D + .2, D + 4.2, H, shade(WALL, .92), FLOOR, CEIL, {"N": [(-1.0, .85, 2.3, 1.4)], "S": [(-2.15, 0, 2.1, .95)]}, base=TRIM, boards=.11, seam=(.27, .19, .14, 1), t=.1)
    window("Win_Bed", "N", D + 4.2, -1.0, .85, 2.3, 1.4, TRIM, cols=1, rows=2, t=.1); curtain("Curtain_Bed", "N", D + 4.2, -1.8, -.75, .7, 2.45, (0.30, 0.32, 0.36, 1), folds=8)
    make_bed("Bed", -1.95, 8.95, head="+Y", w=1.7, d=2.2, frame_col=WOOD_DK, blanket_col=(0.30, 0.34, 0.42, 1), sheet_col=(0.54, 0.56, 0.58, 1), pillow_col=(0.60, 0.61, 0.62, 1), mattress_col=(0.6, 0.6, 0.58, 1), made=False); make_soft_box("Bed_Blanket_Fall", (-1.55, 8.0, .60), (1.35, .85, .22), (0.32, 0.36, 0.44, 1), yaw=.25, round=.7, puff=.4); heap("Bedroom_Clothes", .4, 7.1, .5, .35, SHIRTS, seed=3)
    bx("Bedroom_Dresser", .35, 1.35, 9.3, 9.95, 0, .95, WOOD_DK); [bx(f"Bedroom_Drawer_{i}", .33, .35, 9.34, 9.91, .08 + .29 * i, .33 + .29 * i, WOOD) for i in range(3)]
    # the open shelf by the doorway, half empty: records, a stereo, dead leaves
    S = lambda nm, *a: flat(nm, "N", D, *a)
    for u in (-1.30, -.10): [S(f"Shelf_Post_{u}{d}", u - .025, u + .025, d, d + .05, 0, 2.25, WOOD_DK) for d in (.02, .36)]
    for i, z in enumerate((.12, .58, 1.06, 1.54, 2.02)): S(f"Shelf_Board_{i}", -1.34, -.06, .0, .42, z, z + .03, WOOD_DK)
    rnd = random.Random(4); u = -1.24
    while u < -.35: w = rnd.uniform(.008, .016) * 2; S(f"Shelf_Records_Stock_{u:.3f}", u, u + w - .003, .06, .37, .15, .15 + .31, rnd.choice(SPINES), ) ; u += w
    S("Shelf_Stereo", -1.18, -.72, .06, .38, .61, .75, (0.18, 0.18, 0.20, 1)); S("Shelf_Turntable", -.62, -.20, .04, .40, .61, .70, (0.24, 0.22, 0.20, 1)); make_cyl("Shelf_Platter", (-.41, D - .22, .71), .15, .02, (0.10, 0.10, 0.11, 1), segments=20); books("Shelf_Books", -1.22, -.55, D - .32, D - .06, 1.09, 5, "X", .27, .8); [S(f"Shelf_Flat_Stock_{i}", -.46, -.18, .08, .30, 1.09 + .035 * i, 1.12 + .035 * i, SPINES[i]) for i in range(4)]; plant("Shelf_Plant", -.75, D - .22, 1.57, .42, .24, leaf=(0.36, 0.36, 0.20, 1), trail=True, seed=3); bx("Shelf_Box", -1.22, -.82, D - .36, D - .06, 2.05, 2.24, (0.46, 0.36, 0.26, 1))
    # the stool and its bowl of old fruit
    round_table_wood("Fruit_Stool", .15, 4.75, .40, .62); bowl("Fruit_Bowl", .15, 4.75, .62, (0.72, 0.68, 0.60, 1), .24, .12)
    for i, (a, r, c, q) in enumerate(((0.3, .09, (0.40, 0.42, 0.24, 1), .055), (1.9, .10, (0.52, 0.38, 0.20, 1), .06), (3.4, .09, (0.36, 0.40, 0.24, 1), .055), (4.9, .10, (0.44, 0.26, 0.16, 1), .055), (0, 0, (0.46, 0.44, 0.24, 1), .06))): ball(f"Fruit_{i}", .15 + math.cos(a) * r, 4.75 + math.sin(a) * r, .715 + (.03 if i == 4 else 0), q, c, noise=.10, seed=i)
    make_tube("Fruit_Banana", [(.02, 4.70, .765), (.10, 4.63, .80), (.22, 4.62, .795), (.30, 4.68, .76)], .024, (0.26, 0.20, 0.12, 1), segments=7)
    # the corner he lives in: the armchair, the headphones on the seat, a shirt over the back
    armchair("Armchair", 1.95, 5.05, -.45, GREEN, WOOD, w=.78)
    c, s = math.cos(-.45), math.sin(-.45); P = lambda u, v, z: (1.95 + u * c - v * s, 5.05 + u * s + v * c, z)
    make_tube("Headphones_Band", [P(-.11, -.10, .50), P(-.09, -.06, .60), P(0, -.03, .635), P(.09, -.06, .60), P(.11, -.10, .50)], .013, (0.10, 0.10, 0.11, 1)); [make_soft_box(f"Headphones_Cup_{k:+d}", P(k * .115, -.11, .50), (.045, .10, .10), (0.12, 0.12, 0.13, 1), yaw=-.45, round=.5) for k in (-1, 1)]; make_tube("Headphones_Cord", [P(-.11, -.12, .49), P(-.2, -.36, .47), P(-.35, -.55, .02), P(-1.2, -.3, .012), P(-2.0, .35, .012)], .006, (0.10, 0.10, 0.11, 1), segments=5)
    make_soft_box("Armchair_Shirt", P(-.20, .40, .93), (.36, .26, .16), SHIRTS[0], yaw=-.3, round=.6, puff=.2); make_soft_box("Armchair_Shirt_Drop", P(-.22, .30, .74), (.30, .07, .36), SHIRTS[0], yaw=-.45, round=.5)
    # corner piles, and everything that came in a wrapper
    heap("Shirts_A", .95, 5.35, .48, .55, SHIRTS, seed=1, n=11); heap("Shirts_B", 2.65, 3.1, .45, .32, SHIRTS[1:], seed=2); heap("Shirts_C", -2.7, .75, .46, .45, SHIRTS, seed=5, n=10); heap("Shirts_D", 2.65, .8, .5, .4, SHIRTS[2:] + SHIRTS[:1], seed=8)
    for i, (x, y, k, a) in enumerate(((-.30, 4.35, 3, 0), (-.05, 4.15, 2, 0), (.42, 4.15, 0, .4), (.75, 4.6, 4, 0), (2.55, 4.35, 0, 1.2), (2.80, 4.0, 2, 2), (2.35, 3.85, 3, 0), (1.45, 4.05, 1, .6), (-1.1, 2.0, 1, 2.2), (-.6, 1.3, 4, 0), (1.9, 1.6, 2, 0), (.9, .7, 3, 0), (-2.7, 3.15, 0, 1.3), (-2.1, 4.3, 2, 2), (-2.05, 5.2, 4, 0), (2.7, 1.7, 1, 4), (.2, 2.9, 4, 0), (-1.75, 3.4, 3, 0), (1.05, 2.3, 0, 2.0))): plastic(f"Waste_{i}", x, y, k, a)
    make_rot_box("Paper_Sack", (2.62, 5.55, .17), (.28, .20, .34), (0.54, 0.42, 0.28, 1), yaw=.4)
    rug("Rug", -1.5, 1.7, 1.1, 3.9, (0.56, 0.50, 0.42, 1), (0.44, 0.38, 0.32, 1))
    # the rest of the room: a low table, a sagging sofa against the west wall, the kitchenette by the door
    table("Low_Table", .15, 2.3, 1.1, .6, .40, WOOD_DK); [plastic(f"Table_Waste_{i}", -.18 + .30 * i, 2.25 + .08 * (i % 2), k, .3 * i, .40) for i, k in enumerate((1, 4, 0))]
    bx("Kitchen_Base", .9, 2.6, 0, .60, 0, .88, (0.56, 0.54, 0.48, 1)); bx("Kitchen_Top", .86, 2.64, 0, .64, .88, .92, (0.40, 0.38, 0.36, 1)); [bx(f"Kitchen_Door_{i}", .95 + .56 * i, 1.47 + .56 * i, .60, .62, .12, .80, (0.62, 0.60, 0.54, 1)) for i in range(3)]; bx("Kitchen_Upper", .9, 2.6, 0, .33, 1.5, 2.15, (0.56, 0.54, 0.48, 1)); bx("Kitchen_Sink", 1.1, 1.6, .12, .52, .905, .925, (0.60, 0.62, 0.64, 1)); make_tube("Kitchen_Tap", [(1.35, .08, .92), (1.35, .08, 1.14), (1.35, .22, 1.16), (1.35, .26, 1.08)], .012, (0.7, 0.7, 0.7, 1)); [make_cyl(f"Kitchen_Plate_{i}", (1.36, .34, .93 + .014 * i), .11, .012, (0.78, 0.76, 0.70, 1), segments=16) for i in range(6)]; [plastic(f"Kitchen_Waste_{i}", 1.85 + .26 * i, .32, k, .2 * i, .92) for i, k in enumerate((4, 1, 4))]
    bx("Fridge", -.05, .65, 0, .66, 0, 1.65, (0.76, 0.75, 0.70, 1)); bx("Fridge_Split", -.05, .65, .655, .675, 1.12, 1.135, (0.4, 0.4, 0.4, 1)); rod("Fridge_Handle", (.02, .70, .85), (.02, .70, 1.08), .012, (0.6, 0.6, 0.6, 1)); [rod(f"Fridge_Handle_Post_{z}", (.02, .66, z), (.02, .70, z), .01, (0.6, 0.6, 0.6, 1)) for z in (.87, 1.06)]
    make_sofa("Sofa", -2.72, 4.35, back="-X", w=1.7, d=.86, seats=2, color=(0.34, 0.33, 0.36, 1), throw=SHIRTS[4]); floor_lamp("Floor_Lamp", -2.85, 5.55, 1.6, (0.62, 0.56, 0.44, 1), WOOD_DK)
    frame("Photo_N", "N", D, .55, 1.95, .36, .46, WOOD_DK, (0.36, 0.38, 0.40, 1)); frame("Photo_N2", "N", D, 1.15, 2.12, .30, .22, WOOD_DK, (0.34, 0.36, 0.38, 1)); frame("Poster_W", "W", -X, 4.6, 1.7, .6, .85, WOOD_DK, (0.40, 0.36, 0.34, 1)); flat("Poster_Pale", "E", X, 2.0, 2.5, 0, .008, 1.3, 2.0, shade(WALL, 1.12))
    make_cyl("Ceiling_Lamp", (0, 3.0, H - .06), .17, .12, (0.84, 0.80, 0.68, 1), segments=20); radiator("Radiator", "E", X, 3.8, 4.7, (0.62, 0.60, 0.55, 1), .58)
    # outside: brick across the way
    skyline("Across_E", X + 13, X + 15, -24, 34, seed=11, hmin=14, hmax=22, col=(0.52, 0.34, 0.28, 1), z=-9, step=8, along="Y", lit=(0.34, 0.36, 0.38, 1)); skyline("Across_W", -X - 20, -X - 16, -24, 34, seed=12, hmin=12, hmax=20, col=(0.46, 0.36, 0.32, 1), z=-9, step=8, along="Y"); skyline("Across_N", -26, 26, D + 20, D + 22, seed=13, hmin=12, hmax=20, col=(0.44, 0.34, 0.30, 1), z=-9, step=8); bx("Street", -60, 60, -40, 60, -9.3, -9.1, (0.30, 0.30, 0.31, 1))
    out("hanged_man_room", gamma=.8)


def round_table_wood(name, x, y, r, h):
    make_cyl(f"{name}_Top", (x, y, h - .02), r, .04, WOOD, segments=24)
    for k in range(4): a = k * math.pi / 2 + .5; rod(f"{name}_Leg_{k}", (x + math.cos(a) * r * .55, y + math.sin(a) * r * .55, h - .03), (x + math.cos(a) * r * .85, y + math.sin(a) * r * .85, 0), .022, WOOD)
    make_tube(f"{name}_Ring", [(x + math.cos(t * math.tau / 20) * r * .72, y + math.sin(t * math.tau / 20) * r * .72, h * .42) for t in range(21)], .012, WOOD)


if __name__ == "__main__": main()
