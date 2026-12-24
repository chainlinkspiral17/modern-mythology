"""Clinton's porch on a suburban street — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep07_backyard_dogs.json:
  6  "CLINTON, a precise and well-groomed suburban idler, takes a beer from the
      cooler and sits down on his porch. BREAKER … takes a seat next to Clinton."
  7  "this fine afternoon"        15 "a late afternoon picnic"
  13 "Neighbors had a row of it but they’re all done now."
  27 "a fine enough afternoon"    51 "They clink cans."
and the scene's own shot names: cooler, neighbors, street, chairs.
Laid out after the painting the scene shows (vol5_prelude_ep07_backyard_dogs.jpg):
the house on the left, two cushioned chairs with the cooler between them, a white
rail, steps down to a clipped lawn, the quiet street, the neighbours' white tent.
Porch x -4.8..4.8, y 0..3.0, deck at z 0.70; the house stands north of it.
The airport hotel at the end of the same scene is a place of its own (not built).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_prism, make_blob, make_gable
from _props.buildings import make_ranch_house
from _props.vehicles import make_car
from _props.stage_kit import *

SIDING, WHITE, DECK, IRON, CUSH, SHUT, LAWN = (0.88, 0.84, 0.74, 1), (0.94, 0.93, 0.90, 1), (0.66, 0.58, 0.48, 1), (0.24, 0.24, 0.26, 1), (0.82, 0.78, 0.70, 1), (0.26, 0.34, 0.34, 1), (0.42, 0.54, 0.24, 1)
PX0, PX1, PY1, Z = -4.8, 4.8, 3.0, .70; SX0, SX1 = 1.5, 3.3


def rail(name, a, b):
    """white pickets between two points of the deck's edge"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L / .125)
    beam(f"{name}_Top", (*a, Z + .90), (*b, Z + .90), .11, .05, WHITE); beam(f"{name}_Bottom", (*a, Z + .12), (*b, Z + .12), .06, .05, WHITE)
    for i in range(n): t = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; make_box(f"{name}_Stock_{i}", (x, y, Z + .51), (.035, .035, .76), WHITE)


def deck_chair(name, x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, Z + z)
    for u in (-.34, .34): make_tube(f"{name}_Side_{u:+.1f}", [P(u, -.42, .015), P(u, -.36, .56), P(u, .10, .60), P(u, .36, .56), P(u, .44, .015)], .018, IRON); make_tube(f"{name}_Back_{u:+.1f}", [P(u * .92, .24, .30), P(u * .92, .46, .95)], .016, IRON)
    for v, z in ((-.34, .27), (.26, .27)): rod(f"{name}_Bar_{v}", P(-.34, v, z), P(.34, v, z), .016, IRON)
    rod(f"{name}_TopBar", P(-.31, .46, .95), P(.31, .46, .95), .016, IRON); make_soft_box(f"{name}_Cushion", P(0, -.04, .37), (.62, .66, .16), CUSH, yaw=yaw, round=.3, puff=.1)
    for k in range(3): make_soft_box(f"{name}_BackCushion_{k}", P(0, .27 + .075 * k, .56 + .19 * k), (.60, .15, .22), CUSH, yaw=yaw, round=.4)
    make_soft_box(f"{name}_Pillow", P(.08, .14, .60), (.38, .13, .30), (0.52, 0.60, 0.68, 1), yaw=yaw + .1, round=.5, puff=.2)


def main():
    clear_scene()
    # the house: siding, windows with shutters, the front door, a gable roof that runs out over the porch
    hx0, hx1, h = -7.4, 7.4, 3.0
    holes = [(-3.0, .75, 2.35, 1.5), (.55, 0, 2.15, 1.0), (3.3, .75, 2.35, 1.5)]
    room("House", hx0, hx1, PY1 + .2, 11.0, h, (0.84, 0.80, 0.72, 1), (0.52, 0.40, 0.28, 1), (0.92, 0.91, 0.88, 1), {"S": holes, "W": [], "E": [(7, .9, 2.3, 1.4)]}, z=Z, ext=SIDING)
    for k in range(17): 
        z = Z + .10 + .17 * k
        for i, (a, b) in enumerate(((hx0 - .2, -3.95), (-2.05, -.05), (1.15, 2.35), (4.25, hx1 + .2)) if Z + .7 < z < Z + 2.4 else ((hx0 - .2, -.05), (1.15, hx1 + .2)) if z < Z + 2.2 else ((hx0 - .2, hx1 + .2),)): bx(f"Siding_Stock_{k}_{i}", a, b, PY1 - .018, PY1 + .002, z, z + .022, shade(SIDING, .82), chamfer=0)
    bx("Foundation", hx0 - .2, hx1 + .2, PY1, 11.2, -.05, Z - .1, (0.56, 0.54, 0.50, 1))
    for i, (c, a, b, w) in enumerate((holes[0], holes[2])):      # seen from outside: casing and shutters on the porch side
        window(f"House_Win_{i}", "S", PY1 + .2, c, Z + a, Z + b, w, WHITE, cols=2, rows=2, casing=.08)
        for nm, u0, u1, z0, z1 in (("L", c - w / 2 - .10, c - w / 2, a - .1, b + .1), ("R", c + w / 2, c + w / 2 + .10, a - .1, b + .1), ("T", c - w / 2, c + w / 2, b, b + .1), ("B", c - w / 2 - .14, c + w / 2 + .14, a - .1, a)): bx(f"House_Win_{i}_Out_{nm}", u0, u1, PY1 - .05, PY1, Z + z0, Z + z1, WHITE)
        for k in (-1, 1): u = c + k * (w / 2 + .31); bx(f"Shutter_{i}{k:+d}", u - .19, u + .19, PY1 - .05, PY1 - .005, Z + a - .06, Z + b + .06, SHUT); [bx(f"Shutter_{i}{k:+d}_Slat_Stock_{q}", u - .14, u + .14, PY1 - .066, PY1 - .05, Z + a + .06 + .1 * q, Z + a + .11 + .1 * q, shade(SHUT, 1.25), chamfer=0) for q in range(15)]
        curtain(f"House_Curtain_{i}", "S", PY1 + .2, c - .75, c - .35, Z + .65, Z + 2.45, WHITE, folds=4)
    for nm, a in (("L", (-.05, .05)), ("R", (1.05, 1.15)), ("T", (-.05, 1.15))): bx(f"Front_Door_Out_{nm}", *a, PY1 - .05, PY1, Z + (2.15 if nm == "T" else 0), Z + 2.25, WHITE)
    bx("Front_Door", .05, 1.05, PY1 + .05, PY1 + .10, Z, Z + 2.15, (0.44, 0.20, 0.16, 1)); [bx(f"Front_Door_Panel_{i}", u, u + .36, PY1 + .035, PY1 + .05, Z + a, Z + b, (0.52, 0.25, 0.20, 1)) for i, (u, a, b) in enumerate(((.13, .2, .95), (.61, .2, .95), (.13, 1.1, 1.95), (.61, 1.1, 1.95)))]; ball("Front_Door_Knob", .95, PY1 + .02, Z + 1.0, .035, (0.72, 0.60, 0.32, 1)); bx("Door_Mat", .15, .95, 2.15, 2.75, Z, Z + .02, (0.40, 0.32, 0.22, 1))
    for u in (-.42, 1.52): bx(f"Porch_Light_{u}", u - .06, u + .06, PY1 - .15, PY1, Z + 1.75, Z + 2.0, (0.30, 0.28, 0.26, 1))
    # the deck, its posts, its rail, its roof
    n = int((PX1 - PX0) / .14)
    bx("Porch_Deck", PX0, PX1, 0, PY1, Z - .10, Z - .003, shade(DECK, .8)); [bx(f"Porch_Board_Stock_{i}", PX0 + .14 * i + .004, PX0 + .14 * (i + 1) - .004, -.04, PY1, Z - .003, Z, shade(DECK, 1 + .06 * ((i * 5) % 3 - 1)), chamfer=0) for i in range(n)]
    bx("Porch_Fascia", PX0, PX1, -.05, 0, Z - .28, Z - .003, WHITE); bx("Porch_Fascia_W", PX0 - .05, PX0, -.05, PY1, Z - .28, Z - .003, WHITE); bx("Porch_Fascia_E", PX1, PX1 + .05, -.05, PY1, Z - .28, Z - .003, WHITE)
    for i in range(40): bx(f"Porch_Lattice_Stock_{i}", PX0 + .24 * i, PX0 + .24 * i + .05, -.02, .01, -.05, Z - .28, WHITE)
    bx("Porch_Under", PX0 + .05, PX1 - .05, .06, PY1, -.05, Z - .1, (0.30, 0.27, 0.22, 1))
    posts = [PX0 + .12, -1.65, SX0 - .12, SX1 + .12, PX1 - .12]
    for i, x in enumerate(posts):
        make_box(f"Porch_Post_{i}", (x, .12, Z + 1.35), (.17, .17, 2.70), WHITE); make_box(f"Porch_Post_{i}_Base", (x, .12, Z + .52), (.26, .26, 1.04), WHITE); make_box(f"Porch_Post_{i}_Cap", (x, .12, Z + 1.06), (.32, .32, .05), WHITE); make_box(f"Porch_Post_{i}_Head", (x, .12, Z + 2.66), (.26, .26, .08), WHITE)
    rail("Rail_S1", (posts[0] + .13, .12), (posts[1] - .13, .12)); rail("Rail_S2", (posts[1] + .13, .12), (posts[2] - .13, .12)); rail("Rail_S3", (posts[3] + .13, .12), (posts[4] - .13, .12)); rail("Rail_W", (PX0 + .12, .25), (PX0 + .12, PY1)); rail("Rail_E", (PX1 - .12, .25), (PX1 - .12, PY1))
    bx("Porch_Beam", PX0, PX1, .02, .22, Z + 2.70, Z + 2.95, WHITE); bx("Porch_Ceiling", PX0 - .2, PX1 + .2, -.35, PY1, Z + 2.95, Z + 3.02, (0.80, 0.86, 0.88, 1)); [bx(f"Porch_Ceiling_Seam_Stock_{i}", PX0 - .2 + .2 * i, PX0 - .19 + .2 * i, -.35, PY1, Z + 2.945, Z + 2.95, (0.66, 0.72, 0.74, 1), chamfer=0) for i in range(50)]
    make_prism("Roof", (0, 0, 0), [(-.75, Z + 3.02), (11.7, Z + 3.02), (11.7, Z + 3.14), (5.6, Z + 6.1), (-.75, Z + 3.18)], 15.8, (0.34, 0.32, 0.32, 1), axis="X"); bx("Soffit", -7.85, 7.85, -.72, PY1, Z + 2.99, Z + 3.015, WHITE); bx("Gutter", -7.9, 7.9, -.86, -.74, Z + 3.0, Z + 3.12, WHITE)
    bx("Chimney", -5.4, -4.5, 6.6, 7.4, Z + 3.0, Z + 7.0, (0.56, 0.34, 0.26, 1))
    # the steps and the walk
    for i in range(4): bx(f"Step_{i}", SX0, SX1, -.30 * (i + 1) - .04, -.30 * i - .02, -.05, Z - .175 * (i + 1) + 0.0, shade(DECK, 1.0 if i % 2 else .92))
    for x in (SX0 + .02, SX1 - .02):
        beam(f"Step_Rail_{x:.1f}", (x, 0, Z + .90), (x, -1.32, .92), .09, .05, WHITE); make_box(f"Step_Newel_{x:.1f}", (x, -1.34, .47), (.13, .13, 1.0), WHITE); make_box(f"Step_Newel_Cap_{x:.1f}", (x, -1.34, .99), (.17, .17, .05), WHITE); [make_box(f"Step_Picket_Stock_{x:.1f}_{i}", (x, -.10 - .13 * i, Z + .42 - .076 * i), (.03, .03, .86), WHITE) for i in range(9)]
    # the two chairs, the cooler between them, cans on the arm and the rail
    deck_chair("Chair_Clinton", -3.35, 1.45, 1.05); deck_chair("Chair_Breaker", -1.45, 1.95, .25)
    make_soft_box("Cooler_Body", (-2.45, 2.15, Z + .20), (.62, .40, .38), (0.24, 0.42, 0.62, 1), round=.12); make_soft_box("Cooler_Rim", (-2.45, 2.15, Z + .41), (.65, .43, .06), WHITE, round=.15); make_rot_box("Cooler_Lid", (-2.45, 2.40, Z + .58), (.65, .05, .38), WHITE, roll=-.35); bx("Cooler_Ice", -2.72, -2.18, 1.98, 2.32, Z + .42, Z + .445, (0.80, 0.86, 0.90, 1))
    for i in range(6): make_cyl(f"Cooler_Can_{i}", (-2.66 + .105 * i, 2.08 + .11 * (i % 2), Z + .475), .031, .10, (0.80, 0.66, 0.26, 1) if i % 2 else (0.78, 0.80, 0.82, 1), segments=10)
    make_cyl("Can_Floor", (-2.95, 1.0, Z + .06), .032, .12, (0.80, 0.66, 0.26, 1), segments=10); make_cyl("Can_Rail", (-3.0, .12, Z + .985), .032, .12, (0.78, 0.80, 0.82, 1), segments=10)
    make_cyl("Side_Table_Top", (-.55, 2.2, Z + .48), .24, .03, IRON, segments=18); make_cyl("Side_Table_Post", (-.55, 2.2, Z + .24), .02, .48, IRON, segments=8); make_cyl("Side_Table_Foot", (-.55, 2.2, Z + .01), .17, .02, IRON, segments=16); make_rot_box("Side_Table_Paper", (-.55, 2.2, Z + .505), (.28, .20, .02), (0.86, 0.84, 0.78, 1), yaw=.4)
    deck_chair("Chair_East", 4.05, 2.1, -.5); plant("Porch_Fern", -4.35, 2.45, Z, .8, .38, seed=2); plant("Porch_Pot", 1.75, 2.55, Z, .7, .28, seed=5); plant("Porch_Hanging", 0.0, .55, Z + 1.95, .45, .30, trail=True, seed=7); [rod(f"Porch_Hanging_Chain_{k}", (math.cos(k * 2.094) * .12, .55 + math.sin(k * 2.094) * .12, Z + 2.15), (0, .55, Z + 2.95), .006, IRON, 4) for k in range(3)]
    # lawn, beds, trees, the walk, the street, the houses over the way, the neighbours to the east
    def h(x, y): return -.05 - max(0, min(1, (-y - 5) / 8)) * .25 + .02 * math.sin(x * .7) * math.sin(y * .6)
    painted_ground("Lawn", -60, 60, -15, 45, 1.0, h, lambda x, y, z: shade(LAWN, .96 + .06 * math.sin(x * 1.3) * math.sin(y * .9)), skirt=.6)
    bx("Front_Walk", SX0 + .2, SX1 - .2, -13.4, -1.25, -.30, -.018, (0.70, 0.68, 0.62, 1)); bx("Sidewalk", -60, 60, -14.9, -13.3, -.45, -.24, (0.70, 0.68, 0.62, 1)); bx("Verge", -60, 60, -17.1, -14.9, -.6, -.29, LAWN); bx("Kerb", -60, 60, -17.3, -17.1, -.6, -.27, (0.66, 0.64, 0.60, 1)); bx("Street", -60, 60, -26.3, -17.3, -.6, -.40, (0.42, 0.41, 0.42, 1)); bx("Kerb_Far", -60, 60, -26.5, -26.3, -.6, -.27, (0.66, 0.64, 0.60, 1)); bx("Lawn_Far", -60, 60, -62, -26.5, -.7, -.29, shade(LAWN, .95)); bx("Sidewalk_Far", -60, 60, -30.2, -28.7, -.6, -.27, (0.70, 0.68, 0.62, 1))
    bx("Drive", -11.6, -8.4, -17.2, 6, -.45, -.02, (0.62, 0.60, 0.56, 1)); make_car("Clinton_Car", -10.0, 1.0, 4.6, (0.34, 0.38, 0.44, 1), along="Y", z0=-.02)
    for i, (x, r) in enumerate(((-6.6, .55), (-4.4, .5), (-3.2, .55), (-2.0, .48), (-.8, .55), (.5, .5), (4.4, .55), (5.6, .6), (6.8, .5))): bush(f"Bed_Bush_{i}", x, -.75 + .1 * (i % 2), r, .75 + .12 * (i % 3), -.08, (0.32, 0.44, 0.22, 1), i)
    for i in range(14): x = -6.8 + 1.0 * i; (SX0 - .4 < x < SX1 + .4) or ball(f"Bed_Flower_{i}", x, -1.35, .10, .16, [(0.92, 0.90, 0.84, 1), (0.80, 0.42, 0.40, 1)][i % 2], noise=.2, seed=i)
    for i, (x, y, hh, r) in enumerate(((8.6, -7.4, 6.5, 2.4), (-5.6, -9.6, 7.5, 2.9), (13.5, 3.4, 8, 3), (-14.5, -7, 8, 3), (24, -8, 7, 2.6), (-24, -10, 8, 3), (4.0, -15.9, 6.2, 2.1), (18, -15.9, 6.2, 2.1), (-9.5, -15.9, 6.2, 2.1), (-22, -15.9, 6.4, 2.2))): tree(f"Yard_Tree_{i}", x, y, hh, r, z=h(x, y) if y > -14 else -.3, col=(0.44, 0.52, 0.24, 1), seed=i)
    for i, (x, w, r, g) in enumerate(((-34, (0.70, 0.62, 0.52, 1), (0.36, 0.30, 0.28, 1), True), (-17, (0.62, 0.68, 0.70, 1), (0.30, 0.32, 0.36, 1), True), (0, (0.80, 0.74, 0.62, 1), (0.42, 0.30, 0.24, 1), True), (17, (0.62, 0.44, 0.36, 1), (0.30, 0.28, 0.28, 1), True), (34, (0.74, 0.76, 0.70, 1), (0.34, 0.34, 0.34, 1), True))): make_ranch_house(f"House_Over_{i}", x, -38.5, "+Y", w, r, garage=g, lit=(False,) * 3); tree(f"Over_Tree_{i}", x + 7.6, -33.5, 7.5, 2.8, z=-.3, col=(0.42, 0.50, 0.24, 1), seed=i + 30); tree(f"Over_Tree_Back_{i}", x - 4, -47, 10, 4, z=-.3, col=(0.36, 0.44, 0.24, 1), seed=i + 40)
    make_ranch_house("Neighbours_House", 25.5, 6.5, "-Y", (0.78, 0.80, 0.78, 1), (0.36, 0.34, 0.36, 1), garage=False, lit=(False,) * 3); make_ranch_house("Neighbours_West", -26, 6.5, "-Y", (0.72, 0.62, 0.52, 1), (0.40, 0.32, 0.28, 1), garage=False, lit=(False,) * 3)
    # what is left of the neighbours' row: the tent, chairs pushed back, a trestle table, one chair over
    tx, ty = 16.6, -4.6; gz = -.12
    for a in (-1.9, 1.9):
        for b in (-1.7, 1.7): make_cyl(f"Neighbours_Tent_Pole_{a}{b}", (tx + a, ty + b, gz + 1.15), .03, 2.4, WHITE, segments=8)
    from _props.geometry import make_taper_cyl; make_prism("Neighbours_Tent_Eave", (tx, ty, gz + 2.28), [(-2.05, -1.85), (2.05, -1.85), (2.05, 1.85), (-2.05, 1.85)], .28, WHITE); make_gable("Neighbours_Tent_Roof", (tx, ty, gz + 2.82), (4.1, 3.7, .8), WHITE)
    table("Neighbours_Table", tx, ty + .3, 2.2, .8, .74, (0.86, 0.84, 0.78, 1), z=gz)
    for i in range(7):
        x, y, a = [(-3.6, -1.6, 0), (-2.9, -1.7, .1), (-2.2, -1.5, -.1), (-1.4, -1.9, .3), (.5, -1.4, 2.9), (1.4, -1.2, 3.4), (2.9, .4, 1.4)][i]; x += tx; y += ty; c, s = math.cos(a), math.sin(a); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, gz + z)
        make_rot_box(f"Neighbours_Chair_{i}_Seat", P(0, 0, .43), (.44, .42, .03), WHITE, yaw=a); make_rot_box(f"Neighbours_Chair_{i}_Back", P(0, .21, .72), (.44, .025, .32), WHITE, yaw=a); [rod(f"Neighbours_Chair_{i}_Leg_{u}{v}", P(u, v, .85 if v > 0 else .43), P(u, v, 0), .013, IRON, 5) for u in (-.2, .2) for v in (-.19, .20)]
    for i in range(18): bx(f"Side_Fence_Stock_{i}", 11.0, 11.06, 2.0 + .5 * i, 2.44 + .5 * i, -.1, 1.65, WHITE)
    bx("Mailbox_Post", 4.1, 4.2, -16.3, -16.2, -.4, .8, (0.46, 0.36, 0.26, 1)); make_soft_box("Mailbox", (4.15, -16.25, .92), (.18, .46, .22), IRON, round=.3); make_cyl("Hydrant", (-3.2, -16.4, .05), .12, .7, (0.72, 0.24, 0.18, 1), segments=12); ball("Hydrant_Cap", -3.2, -16.4, .42, .13, (0.72, 0.24, 0.18, 1))
    make_car("Street_Car", 11.0, -18.5, 4.5, (0.62, 0.62, 0.60, 1), along="X", z0=-.40, background=True); bx("Room_Sofa", -4.6, -2.4, 6.4, 7.2, Z, Z + .75, (0.46, 0.44, 0.42, 1)); table_lamp("Room_Lamp", 3.6, 6.6, Z + .7, .55); bx("Room_Console", 3.0, 4.4, 6.3, 6.8, Z, Z + .7, (0.42, 0.30, 0.20, 1))
    out("clinton_porch")


if __name__ == "__main__": main()
