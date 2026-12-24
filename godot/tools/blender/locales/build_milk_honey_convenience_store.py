"""The all-night convenience store, the land of milk and honey — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep14_milk_and_honey.json:
  6  "The convenience store was fluorescent lit from all angles, inside and out.
      … It was eternal, methane torch burning"
  8  "stocked and shelved … A radio show for company, a loose wrapped titty mag
      … a forbidden forty cracked on the curb mixed with an energy drink"
  9  "a nickel a gallon off the gasoline"
  11 "Haze of blacktop … haze of overbright overhead light at night."
  12 "You empty buckets filled with foul window washing fluid. You pick condom
      wrappers off the pavement."            13 "bags of drugs in the bathroom"
  25 "wipe your stain from the toilet, empty out the trash you kick from your
      mighty vehicle"
Laid out after the painting the scene shows (vol5_prelude_ep14_milk_and_honey.jpg):
the glass front on the right, the pump canopy on the left, the flare over the
refinery behind. No name is written on it: the text gives none.

Store x -9..9, y 0..11, 3.3 m to the ceiling; its glass front looks south (-y)
over the lot. Two plans: v5p_milk_honey_lot and v5p_milk_honey_store.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.vehicles import make_car
from _props.merch import stock_gondola
from _props.coolers_drinks import make_cooler_row
from _props.stage_kit import *

WALL, BLOCK, TRIM, FRAME, TILE = (0.84, 0.84, 0.80, 1), (0.66, 0.67, 0.68, 1), (0.74, 0.20, 0.18, 1), (0.60, 0.62, 0.64, 1), (0.78, 0.77, 0.72, 1)
ASPHALT, CURB, YELLOW, LAMP, STEEL = (0.26, 0.26, 0.28, 1), (0.62, 0.61, 0.58, 1), (0.84, 0.68, 0.18, 1), (0.97, 0.98, 0.95, 1), (0.60, 0.61, 0.63, 1)
X, D, H = 9.0, 11.0, 3.3


def store():
    front = [(-7.0, .35, 2.75, 3.4), (-3.5, .35, 2.75, 3.4), (0.0, 0, 2.75, 3.0), (3.5, .35, 2.75, 3.4), (7.0, .35, 2.75, 3.4)]
    room("Store", -X, X, 0, D, H, WALL, TILE, (0.86, 0.86, 0.84, 1), {"S": front, "N": [(7.4, 0, 2.1, .9)], "W": [(9.7, 0, 2.1, .95)]}, base=(0.30, 0.30, 0.32, 1), ext=BLOCK)
    for i in range(18): bx(f"Store_Floor_Stock_X{i}", -X + i - .008, -X + i + .008, 0, D, 0, .002, shade(TILE, .8)); 
    for i in range(1, 11): bx(f"Store_Floor_Stock_Y{i}", -X, X, i - .008, i + .008, 0, .002, shade(TILE, .8))
    for i, (c, a, b, w) in enumerate(front):
        if i == 2: continue
        window(f"Front_{i}", "S", 0, c, a, b, w, FRAME, cols=3, rows=1, casing=0, sill=0)
    # the doors: two leaves of glass in the middle bay, side lights, one leaf standing open
    for x in (-1.45, -.98, .98, 1.45): bx(f"Door_Post_{x}", x - .04, x + .04, -.14, -.06, 0, 2.75, FRAME)
    bx("Door_Head", -1.5, 1.5, -.14, -.06, 2.16, 2.24, FRAME); bx("Door_Over_Glass", -1.41, 1.41, -.106, -.094, 2.24, 2.72, GLASS)
    for k in (-1, 1): bx(f"Door_SideLight_{k:+d}", min(k * 1.02, k * 1.41), max(k * 1.02, k * 1.41), -.106, -.094, .06, 2.16, GLASS)
    bx("Door_Leaf_Glass", -.90, -.06, -.106, -.094, .10, 2.10, GLASS)
    for nm, a in (("A", (-.94, -.88)), ("B", (-.08, -.02))): bx(f"Door_Leaf_Stile_{nm}", *a, -.125, -.075, .02, 2.14, FRAME)
    for z in (.02, 1.0, 2.06): bx(f"Door_Leaf_Rail_{z}", -.94, -.02, -.125, -.075, z, z + .08, FRAME)
    make_rot_box("Door_Open_Glass", (.94, -.54, 1.10), (.84, .012, 2.0), GLASS, yaw=-1.5)
    for t in (-.42, .42): make_rot_box(f"Door_Open_Stile_{t}", (.94 + t * math.cos(-1.5), -.54 + t * math.sin(-1.5), 1.08), (.06, .05, 2.12), FRAME, yaw=-1.5)
    for z in (.06, 1.04, 2.10): make_rot_box(f"Door_Open_Rail_{z}", (.94, -.54, z), (.9, .05, .08), FRAME, yaw=-1.5)
    # the roof line: a deep lit fascia with its red band, tubes under the soffit
    bx("Fascia", -X - .5, X + .5, -2.0, .0, 2.95, 3.95, (0.82, 0.83, 0.84, 1)); bx("Fascia_Band", -X - .53, X + .53, -2.03, -1.99, 3.45, 3.80, TRIM); bx("Fascia_Band_W", -X - .53, -X - .5, -2.0, .0, 3.45, 3.80, TRIM); bx("Fascia_Band_E", X + .5, X + .53, -2.0, .0, 3.45, 3.80, TRIM)
    bx("Roof", -X - .5, X + .5, 0, D + .4, 3.42, 3.95, (0.50, 0.50, 0.50, 1)); bx("Roof_Unit", 3, 5.4, 6, 8, 3.95, 5.0, STEEL)
    for i in range(6): bx(f"Soffit_Tube_{i}", -8.2 + 2.95 * i, -6.3 + 2.95 * i, -1.25, -1.05, 2.88, 2.95, LAMP)
    # inside: the lights, in four rows
    for r in range(4):
        for i in range(6): bx(f"Ceiling_Light_{r}{i}", -8.2 + 2.95 * i, -6.4 + 2.95 * i, 1.3 + 2.7 * r, 1.65 + 2.7 * r, H - .07, H, LAMP)
    # five runs of shelves, the wall of cold doors, the shut bathroom
    for i, x in enumerate((-3.1, -1.0, 1.1, 3.2, 5.3)): stock_gondola(f"Aisle_{i}", (x, 5.7, 0), length=5.4, levels=(.24, .62, 1.0, 1.36), plan="convenience", depth=.72, seed=i, axis='Y')
    make_cooler_row("Cooler", D - .52, [-8.2 + 1.32 * i for i in range(11)], cz=1.22); bx("Cooler_Head", -X, 6.0, D - .56, D, 2.36, H, TRIM); bx("Cooler_End", 5.68, 5.95, D - .52, D, 0, 2.4, WALL)
    door("Bathroom_Door", "N", D, 7.4, (0.52, 0.50, 0.46, 1), w=.9, h=2.05); flat("Bathroom_Sign", "N", D, 7.15, 7.65, 0, .02, 1.55, 1.8, (0.20, 0.30, 0.52, 1)); door("StockRoom_Door", "W", -X, 9.7, (0.50, 0.50, 0.48, 1), w=.95, h=2.05)
    # the counter, west of the doors: register, lottery, jerky, a radio, the smokes behind
    cy0, cy1 = 1.1, 6.2
    bx("Counter_Body", -5.9, -5.25, cy0, cy1, 0, .98, (0.58, 0.54, 0.48, 1)); bx("Counter_Top", -6.05, -5.10, cy0 - .08, cy1 + .08, .98, 1.03, (0.40, 0.38, 0.36, 1)); bx("Counter_Return", -X, -5.9, cy1 - .6, cy1, 0, .98, (0.58, 0.54, 0.48, 1)); bx("Counter_Return_Top", -X, -5.9, cy1 - .68, cy1 + .08, .98, 1.03, (0.40, 0.38, 0.36, 1))
    for i in range(6): bx(f"Counter_Candy_{i}", -5.24, -5.02, cy0 + .1 + .84 * i, cy0 + .84 + .84 * i, .12, .80, [(0.80, 0.52, 0.20, 1), (0.44, 0.60, 0.70, 1), (0.74, 0.28, 0.30, 1)][i % 3])
    bx("Register", -5.86, -5.42, 3.1, 3.55, 1.03, 1.26, (0.30, 0.30, 0.32, 1)); make_rot_box("Register_Screen", (-5.62, 3.34, 1.44), (.05, .34, .26), (0.24, 0.30, 0.36, 1), pitch=-.15); bx("Lottery_Case", -5.9, -5.3, 4.4, 5.5, 1.03, 1.42, (0.76, 0.66, 0.30, 1)); bx("Radio", -5.80, -5.58, 2.1, 2.5, 1.03, 1.24, (0.20, 0.20, 0.22, 1)); rod("Radio_Aerial", (-5.7, 2.14, 1.24), (-5.7, 1.95, 1.6), .006, STEEL); make_cyl("Radio_Dial", (-5.57, 2.2, 1.14), .05, .02, STEEL, axis="X", segments=12)
    make_lathe("Lighter_Rack", (-5.4, 2.8, 1.03), [(0, 0), (.09, 0), (.09, .3), (0, .3)], (0.80, 0.34, 0.24, 1), segments=12); make_lathe("Jerky_Jar", (-5.4, 1.5, 1.03), [(0, 0), (.09, 0), (.09, .22), (.07, .25), (0, .26)], (0.50, 0.24, 0.16, 1), segments=14)
    bx("Smokes_Rack", -X, -8.62, 1.4, 5.0, .95, 2.5, (0.30, 0.30, 0.32, 1)); bx("BackCounter", -X, -8.4, 1.2, 5.2, 0, .92, (0.58, 0.54, 0.48, 1))
    rnd = random.Random(2)
    for r in range(5):
        for i in range(22): bx(f"Smokes_Stock_{r}_{i}", -8.62, -8.55, 1.47 + .158 * i, 1.60 + .158 * i, 1.02 + .29 * r, 1.24 + .29 * r, rnd.choice([(0.82, 0.24, 0.20, 1), (0.86, 0.84, 0.78, 1), (0.24, 0.42, 0.36, 1), (0.80, 0.62, 0.26, 1), (0.28, 0.32, 0.52, 1)]), chamfer=0)
    make_lathe("Clerk_Stool", (-7.2, 3.3, 0), [(0, 0), (.20, 0), (.19, .04), (.035, .08), (.035, .62), (.17, .66), (.18, .74), (0, .75)], (0.30, 0.18, 0.16, 1), segments=14)
    # the east wall: coffee, fountain, the hot case; magazines by the window
    bx("Coffee_Counter", 8.3, X, 1.4, 8.6, 0, .92, (0.58, 0.54, 0.48, 1)); bx("Coffee_Top", 8.22, X, 1.34, 8.66, .92, .97, (0.40, 0.38, 0.36, 1))
    bx("Fountain", 8.45, X, 1.8, 3.3, .97, 1.85, (0.62, 0.62, 0.64, 1)); bx("Fountain_Face", 8.42, 8.46, 1.86, 3.24, 1.45, 1.80, TRIM)
    for i in range(6): bx(f"Fountain_Tap_{i}", 8.34, 8.45, 1.98 + .22 * i, 2.04 + .22 * i, 1.28, 1.42, (0.16, 0.16, 0.18, 1))
    for i in range(3): bx(f"Brewer_{i}", 8.55, X, 3.7 + .42 * i, 4.04 + .42 * i, .97, 1.5, (0.18, 0.18, 0.20, 1)); make_lathe(f"Pot_{i}", (8.48, 3.87 + .42 * i, .97), [(0, 0), (.075, 0), (.085, .08), (.05, .15), (0, .15)], (0.30, 0.18, 0.12, 1), segments=12)
    for i in range(4): make_cyl(f"Cups_{i}", (8.6, 5.2 + .16 * i, .97 + .22), .045, .44 - .06 * (i % 2), (0.88, 0.86, 0.80, 1), segments=10)
    bx("Hot_Case", 8.45, X, 6.4, 7.6, .97, 1.62, (0.80, 0.62, 0.36, 1)); bx("Hot_Case_Glass", 8.38, 8.41, 6.45, 7.55, 1.0, 1.58, GLASS)
    for i in range(3): bx(f"Magazine_Rack_{i}", 6.0, 8.1, .18 + .13 * i, .34 + .13 * i, 0 if i == 2 else 0, .55 + .30 * i, (0.34, 0.34, 0.36, 1))
    for r in range(3):
        for i in range(8): make_rot_box(f"Magazine_Stock_{r}_{i}", (6.13 + .255 * i, .30 + .13 * r + (.045 if r == 2 else .045), .56 + .30 * r - .02), (.21, .015, .27), rnd.choice(SPINES), roll=-.2)
    bx("Ice_Cream_Chest", 6.7, 8.1, 9.2, 9.9, 0, .92, (0.86, 0.86, 0.86, 1)); bx("Ice_Cream_Lid", 6.75, 8.05, 9.25, 9.85, .92, .95, (0.62, 0.72, 0.78, 1))
    make_lathe("Mop_Bucket", (6.2, 9.6, 0), [(0, 0), (.17, 0), (.21, .34), (.19, .34), (.15, .04), (0, .04)], YELLOW, segments=16); rod("Mop", (6.2, 9.65, .1), (6.05, 10.2, 1.55), .014, (0.60, 0.46, 0.30, 1)); bx("Floor_Mat", -1.3, 1.3, .15, 1.6, 0, .015, (0.24, 0.24, 0.26, 1))


def lot():
    bx("Lot_Ground", -70, 60, -70, 60, -.32, -.16, ASPHALT); bx("Lot_Walk", -X - 1.2, X + 1.2, -2.3, 0, -.16, 0, CURB); bx("Lot_Curb", -X - 1.35, X + 1.35, -2.46, -2.3, -.16, .01, YELLOW); bx("Lot_Walk_Under", -X - .2, X + .2, -.2, D + .2, -.16, -.12, CURB)
    for i in range(8): bx(f"Lot_Line_{i}", -9.6 + 2.75 * i - .05, -9.6 + 2.75 * i + .05, -7.6, -2.6, -.16, -.155, (0.80, 0.80, 0.76, 1))
    for i in range(7): bx(f"Lot_Stop_{i}", -8.9 + 2.75 * i, -7.5 + 2.75 * i, -3.05, -2.88, -.16, -.03, CURB)
    # the canopy over two islands of pumps, lit from above
    cx0, cx1, cy0, cy1 = -20.0, -6.0, -21.0, -12.0
    bx("Canopy", cx0, cx1, cy0, cy1, 4.6, 5.4, (0.84, 0.85, 0.86, 1)); 
    for nm, a in (("S", (cx0 - .03, cx1 + .03, cy0 - .04, cy0)), ("N", (cx0 - .03, cx1 + .03, cy1, cy1 + .04)), ("W", (cx0 - .04, cx0, cy0, cy1)), ("E", (cx1, cx1 + .04, cy0, cy1))): bx(f"Canopy_Band_{nm}", *a, 4.95, 5.25, TRIM)
    for i in range(4):
        for j in range(3): bx(f"Canopy_Lamp_{i}{j}", cx0 + 1.4 + 3.4 * i, cx0 + 2.4 + 3.4 * i, cy0 + 1.2 + 3.0 * j, cy0 + 2.0 + 3.0 * j, 4.54, 4.6, LAMP)
    for r, y in enumerate((-18.8, -14.2)):
        bx(f"Island_{r}", cx0 + 1.6, cx1 - 1.6, y - .6, y + .6, -.16, .02, CURB)
        for k, x in enumerate((-17.0, -9.0)): bx(f"Canopy_Post_{r}{k}", x - .18, x + .18, y - .18, y + .18, .02, 4.6, (0.80, 0.81, 0.82, 1))
        for k, x in enumerate((-15.2, -10.8)):
            n = f"Pump_{r}{k}"; bx(f"{n}_Body", x - .48, x + .48, y - .27, y + .27, .02, 1.55, (0.84, 0.84, 0.82, 1)); bx(f"{n}_Head", x - .52, x + .52, y - .30, y + .30, 1.55, 2.12, TRIM)
            for s in (-1, 1): bx(f"{n}_Screen{s:+d}", x - .30, x + .12, y + s * .272 - .012, y + s * .272 + .012, 1.12, 1.45, (0.20, 0.26, 0.30, 1)); bx(f"{n}_Nozzle{s:+d}", x + .22, x + .34, y + s * .30 - .05, y + s * .30 + .05, .95, 1.28, (0.16, 0.16, 0.18, 1)); make_tube(f"{n}_Hose{s:+d}", [(x + .28, y + s * .32, .98), (x + .40, y + s * .46, .45), (x + .50, y + s * .44, .35), (x + .53, y + s * .34, 1.5)], .02, (0.12, 0.12, 0.13, 1), segments=6)
        bx(f"Squeegee_Post_{r}", -13.1, -12.9, y - .1, y + .1, .02, 1.0, STEEL); make_lathe(f"Squeegee_Bucket_{r}", (-13.0, y - .3, .55), [(0, 0), (.10, 0), (.13, .26), (.115, .26), (.09, .03), (0, .03)], (0.24, 0.40, 0.62, 1), segments=14); rod(f"Squeegee_{r}", (-13.0, y - .3, .62), (-12.85, y - .42, 1.25), .012, STEEL); bx(f"Island_Bin_{r}", -13.35, -12.65, y + .15, y + .55, .02, .92, (0.36, 0.37, 0.38, 1))
        for k in (cx0 + 1.4, cx1 - 1.4): make_cyl(f"Bollard_{r}_{k}", (k, y, .4), .08, 1.1, YELLOW, segments=10)
    # along the walk: bins, ice, a bucket and broom, gas bottles, what was left on the curb
    make_lathe("Walk_Bin", (-1.95, -.75, 0), [(0, 0), (.28, 0), (.30, .85), (.24, .95), (.10, 1.0), (0, 1.0)], (0.38, 0.39, 0.40, 1), segments=16); bx("Ice_Chest", 5.2, 7.2, -.85, -.05, 0, 1.75, (0.86, 0.88, 0.90, 1)); bx("Ice_Chest_Doors", 5.3, 7.1, -.89, -.85, .55, 1.6, (0.62, 0.70, 0.76, 1)); bx("Gas_Cage", 7.6, 8.8, -.75, -.08, 0, 1.6, (0.50, 0.51, 0.52, 1))
    make_lathe("Wash_Bucket", (3.2, -1.5, 0), [(0, 0), (.13, 0), (.17, .30), (.155, .30), (.12, .03), (0, .03)], (0.22, 0.36, 0.60, 1), segments=16); rod("Wash_Broom", (3.05, -.10, .10), (3.05, -.04, 1.5), .014, (0.60, 0.46, 0.30, 1)); bx("Wash_Broom_Head", 2.86, 3.24, -.18, -.08, 0, .12, (0.24, 0.40, 0.62, 1)); bx("Walk_Crate", -7.4, -6.95, -.62, -.18, 0, .30, (0.24, 0.32, 0.50, 1)); bx("Walk_Crate_B", -7.35, -6.92, -.60, -.16, .30, .60, (0.50, 0.24, 0.22, 1))
    bottle("Curb_Forty", -8.3, -2.38, .01, (0.52, 0.36, 0.16, 1), h=.30, r=.045); make_cyl("Curb_Energy_Jug", (-8.05, -2.36, .13), .06, .24, (0.24, 0.52, 0.34, 1), segments=12)
    for i, (x, y) in enumerate(((-7.6, -3.6), (-4.9, -4.8), (2.6, -5.6), (-11, -9.6), (5.2, -9.0))): make_rot_box(f"Litter_{i}", (x, y, -.14), (.11, .08, .03), (0.80, 0.78, 0.70, 1), yaw=i * 1.1)
    bx("Dumpster", 11.6, 14.0, 6.0, 7.8, -.10, 1.3, (0.26, 0.38, 0.32, 1)); make_rot_box("Dumpster_Lid", (12.8, 6.9, 1.42), (2.5, 1.9, .06), (0.18, 0.18, 0.20, 1), roll=.08); [ball(f"Trash_Bag_{i}", 11.2 - .5 * i, 5.6 + .3 * (i % 2), .10, .36, (0.16, 0.16, 0.17, 1), squash=.8, noise=.12, seed=i) for i in range(3)]
    make_car("Lot_Pickup", -4.0, -5.3, 5.3, (0.30, 0.33, 0.38, 1), pickup=True, along="Y", z0=-.16); make_car("Lot_Sedan", -9.4, -5.2, 4.5, (0.72, 0.72, 0.70, 1), along="Y", z0=-.16); make_car("Pump_Sedan", -14.8, -16.4, 4.4, (0.46, 0.22, 0.20, 1), along="X", z0=-.16)
    # the road, the poles, the refinery with its torch
    bx("Road", -70, 60, -36, -26, -.162, -.15, (0.20, 0.20, 0.22, 1)); [bx(f"Road_Dash_{i}", -60 + 6 * i, -57 + 6 * i, -31.08, -30.92, -.15, -.147, YELLOW) for i in range(19)]
    for i, (x, y) in enumerate(((-24, -8), (13, -12), (13, -24), (-24, -25))): make_cyl(f"Lamp_Pole_{i}", (x, y, 3.6), .09, 7.6, STEEL, segments=8); bx(f"Lamp_Head_{i}", x - .5, x + .5, y - .22, y + .22, 7.35, 7.5, LAMP)
    for i, x in enumerate((-52, -28, -4, 20, 44)): make_cyl(f"Wire_Pole_{i}", (x, -38, 4.4), .14, 9.2, (0.36, 0.28, 0.22, 1), segments=8); bx(f"Wire_Arm_{i}", x - .06, x + .06, -39, -37, 8.2, 8.35, (0.36, 0.28, 0.22, 1))
    fx, fy = -43.0, 9.0; make_cyl("Torch_Stack", (fx, fy, 11), .45, 22.3, (0.44, 0.44, 0.46, 1), segments=12)
    for i, (dx, dz, r) in enumerate(((0, 23.0, 1.0), (.3, 24.6, 1.25), (.9, 26.4, 1.0), (1.5, 28.0, .65), (2.0, 29.2, .35))): make_blob(f"Torch_Flame_{i}", (fx + dx, fy, dz), r, (1.0, 0.62, 0.20, 1), noise=.12, seed=i, squash=1.3)
    for k in range(3): a = k * math.tau / 3; rod(f"Torch_Guy_{k}", (fx, fy, 17), (fx + math.cos(a) * 7, fy + math.sin(a) * 7, -.2), .05, STEEL)
    rnd = random.Random(6)
    for i in range(15):
        x, y = -46 + 1.0 * (i % 3), -16 + 3.4 * i; h = rnd.uniform(3, 11); r = rnd.uniform(.6, 1.8)
        if i % 4 == 1: make_cyl(f"Refinery_Tank_{i}", (x, y, 1.6), 2.2, 3.6, (0.62, 0.62, 0.60, 1), segments=18)
        else: make_cyl(f"Refinery_Tower_{i}", (x, y, h / 2 - .2), r * .5, h, (0.48, 0.48, 0.50, 1), segments=10); bx(f"Refinery_Deck_{i}", x - r, x + r, y - r, y + r, h * .6, h * .6 + .15, (0.42, 0.42, 0.44, 1))
    for z in (2.4, 3.3): rod(f"Refinery_Pipe_{z}", (-45, -18, z), (-45, 36, z), .22, (0.52, 0.52, 0.52, 1), 8)
    for i in range(34): make_box(f"Chain_Fence_Stock_{i}", (-30, -18 + 1.8 * i, .7), (.07, .07, 1.9), STEEL)
    for z in (.1, .7, 1.6): bx(f"Chain_Fence_Rail_{z}", -30.02, -29.98, -18, 42, z, z + .05, STEEL)


def main():
    clear_scene(); store(); lot(); out("milk_honey_convenience_store", gamma=.9)


if __name__ == "__main__": main()
