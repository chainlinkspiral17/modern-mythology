"""The studio the child never leaves — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep10_sound_of_silence.json:
  7  "Almost four, how old he is … Mother lost in a screen."
  8  "Father passed out on floor, arms out and head turned over. He climbs up in
      her lap"
  9  "A bag of cheerios split on the floor. He picks up pieces that have been
      kicked far down the way. Lights and noise and commotion"
  10 "a tiny mirror from his mother’s purse. They don’t leave the studio."
  12 "They push crayons in front of him, ask him to draw … When it rains, they
      open up the blinds, watch him watch it fall across the pane."
Laid out after the painting the scene shows (vol5_prelude_ep10_sound_of_silence.jpg):
the big bed on the left, one wide window at the end with its blinds pulled up
over a grey wet city, a table and chair by it, the television on its shelf and
the small fridge and counter on the right, cereal, crayons, a drawing and the
mirror on the carpet, clear floor where the father would lie.
One room, x -3.0..3.0, y 0..7.2, 2.7 m high; hall door and bathroom south.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.furniture import make_bed, make_chair
from _props.stage_kit import *

WALL, CARPET, CEIL, TRIM, WOOD_DK, METAL = (0.70, 0.68, 0.64, 1), (0.44, 0.38, 0.32, 1), (0.78, 0.76, 0.72, 1), (0.74, 0.73, 0.70, 1), (0.26, 0.20, 0.16, 1), (0.62, 0.63, 0.64, 1)
X, D, H = 3.0, 7.2, 2.7


def main():
    clear_scene(); rnd = random.Random(5)
    room("Studio", -X, X, 0, D, H, WALL, CARPET, CEIL, {"N": [(.05, .80, 2.35, 2.7)], "S": [(2.1, 0, 2.08, .92), (-.4, 0, 2.05, .80)]}, base=TRIM)
    window("Win", "N", D, .05, .80, 2.35, 2.7, (0.36, 0.36, 0.37, 1), cols=2, rows=1, sill=.24)
    for k in range(7): make_rot_box(f"Blind_Stock_{k}", (.05, D - .06, 2.33 - .045 * k), (2.7, .05, .008), (0.72, 0.71, 0.68, 1), roll=.5)
    flat("Blind_Head", "N", D, -1.32, 1.42, .02, .10, 2.34, 2.42, (0.72, 0.71, 0.68, 1)); rod("Blind_Cord", (1.30, D - .09, 2.34), (1.30, D - .09, 1.2), .004, TRIM)
    # the air conditioner in its case under the window
    flat("Heater_Case", "N", D, -.55, .85, 0, .24, .10, .62, (0.70, 0.68, 0.62, 1)); [flat(f"Heater_Slot_{i}", "N", D, -.45, .75, .24, .25, .38 + .05 * i, .405 + .05 * i, (0.44, 0.42, 0.40, 1)) for i in range(4)]; flat("Heater_Feet", "N", D, -.50, .80, .03, .20, 0, .10, (0.4, 0.4, 0.4, 1))
    # the bed they all sleep in
    top = make_bed("Bed", -1.75, 4.55, head="-X", w=2.0, d=2.3, frame_col=WOOD_DK, sheet_col=(0.64, 0.62, 0.60, 1), blanket_col=(0.38, 0.34, 0.32, 1), pillow_col=(0.70, 0.68, 0.66, 1), mattress_col=(0.68, 0.67, 0.64, 1), made=False, headboard=False, blanket=False)
    make_soft_box("Bed_Cover", (-1.35, 4.5, top + .06), (1.55, 2.08, .14), (0.44, 0.38, 0.35, 1), yaw=.04, round=.5, puff=.35); make_soft_box("Bed_Cover_Fall", (-.56, 4.45, .30), (.10, 1.95, .56), (0.44, 0.38, 0.35, 1), round=.45); make_soft_box("Bed_Cover_Side", (-1.35, 3.50, .33), (1.5, .10, .50), (0.44, 0.38, 0.35, 1), round=.45); make_soft_box("Bed_Knit", (-1.0, 4.3, top + .15), (.62, 2.0, .07), (0.52, 0.48, 0.40, 1), yaw=.18, round=.5, puff=.3); make_soft_box("Bed_Knit_Fall", (-.93, 3.40, .36), (.60, .06, .50), (0.52, 0.48, 0.40, 1), yaw=.1, round=.5)
    # over it: shelves, photographs, a hanging plant
    bookcase("Bookcase", "W", -X, 5.95, 6.95, 1.95, WOOD_DK, shelves=5, seed=4); plant("Bookcase_Plant", -X + .18, 6.45, 1.99, .45, .28, trail=True, seed=2)
    for i, (y, z, w, h) in enumerate(((3.6, 1.75, .28, .36), (4.0, 1.9, .24, .24), (4.4, 1.7, .30, .40), (4.85, 1.9, .26, .20), (5.3, 1.72, .30, .38), (4.05, 1.5, .22, .28))): frame(f"Photo_{i}", "W", -X, y, z, w, h, WOOD_DK, (0.46, 0.46, 0.46, 1))
    # the table by the window, a coat on its chair; pots on the sill
    table("Table", 1.98, 6.45, .95, .72, .76, WOOD_DK); make_chair("Table_Chair", 1.55, 5.75, yaw=.25, wood=WOOD_DK); make_soft_box("Chair_Coat", (1.48, 5.52, .72), (.46, .13, .62), (0.28, 0.32, 0.32, 1), yaw=.25, round=.4); [make_rot_box(f"Table_Book_{i}", (2.2, 6.5, .775 + .03 * i), (.24, .17, .028), SPINES[i * 2 + 1], yaw=.15 * i) for i in range(3)]; make_cyl("Table_Cup", (1.75, 6.55, .81), .038, .10, (0.66, 0.60, 0.54, 1), segments=12); make_cyl("Table_Pens", (2.02, 6.72, .81), .035, .10, (0.4, 0.4, 0.42, 1), segments=10)
    plant("Sill_Plant", -.95, D - .13, .80, .5, .24, seed=7); [make_cyl(f"Sill_Jar_{i}", (-.5 + .16 * i, D - .12, .86), .035, .11, SPINES[i], segments=10) for i in range(3)]
    # the television on its shelf, the fridge and the counter: the east side
    bx("TV_Shelf_Top", 2.45, X, 4.35, 5.65, .95, .99, WOOD_DK); bx("TV_Shelf_Mid", 2.47, X, 4.39, 5.61, .50, .53, WOOD_DK); bx("TV_Shelf_Low", 2.47, X, 4.39, 5.61, .05, .08, WOOD_DK); [bx(f"TV_Shelf_Side_{i}", 2.45, X, y, y + .04, 0, .95, WOOD_DK) for i, y in enumerate((4.35, 4.98, 5.61))]; [books(f"TV_Books_{i}", 2.52, 2.85, a, b, z, i, "Y", .34, .9) for i, (a, b, z) in enumerate(((4.42, 4.94, .08), (5.05, 5.58, .08), (4.42, 4.94, .53)))]; bx("TV_Player", 2.55, 2.92, 5.08, 5.52, .53, .63, (0.16, 0.16, 0.18, 1))
    make_rot_box("Television", (2.72, 5.0, 1.33), (.06, 1.02, .60), (0.12, 0.12, 0.13, 1), yaw=.12); make_rot_box("Television_Screen", (2.685, 4.996, 1.335), (.012, .94, .53), (0.46, 0.58, 0.68, 1), yaw=.12); bx("Television_Foot", 2.60, 2.86, 4.78, 5.22, .99, 1.04, (0.12, 0.12, 0.13, 1)); plant("TV_Plant", 2.78, 5.52, .99, .7, .22, seed=9)
    bx("Fridge", 2.36, X, 3.50, 4.15, 0, .88, (0.22, 0.22, 0.23, 1)); bx("Fridge_Face", 2.345, 2.36, 3.53, 4.12, .06, .84, (0.30, 0.30, 0.31, 1)); rod("Fridge_Handle", (2.32, 3.60, .5), (2.32, 3.60, .78), .012, METAL)
    bx("Counter_Base", 2.38, X, 1.55, 3.50, 0, .88, (0.56, 0.52, 0.46, 1)); bx("Counter_Top", 2.33, X, 1.50, 4.18, .88, .93, (0.50, 0.44, 0.36, 1)); [bx(f"Counter_Door_{i}", 2.355, 2.38, 1.60 + .63 * i, 2.18 + .63 * i, .12, .82, (0.62, 0.58, 0.52, 1)) for i in range(3)]; bx("Counter_Sink", 2.48, 2.88, 1.75, 2.25, .925, .935, METAL); make_tube("Counter_Tap", [(2.93, 2.0, .93), (2.93, 2.0, 1.16), (2.78, 2.0, 1.18), (2.74, 2.0, 1.10)], .012, METAL); bx("Counter_Hob", 2.44, 2.90, 2.65, 3.25, .93, .96, (0.16, 0.16, 0.17, 1)); [make_cyl(f"Counter_Ring_{i}", (2.67, 2.80 + .30 * i, .965), .09, .012, (0.3, 0.3, 0.3, 1), segments=16) for i in range(2)]; bx("Counter_Upper", 2.64, X, 1.55, 3.45, 1.52, 2.20, (0.56, 0.52, 0.46, 1)); [bx(f"Counter_Upper_Door_{i}", 2.62, 2.64, 1.60 + .63 * i, 2.18 + .63 * i, 1.56, 2.16, (0.62, 0.58, 0.52, 1)) for i in range(3)]
    make_cyl("Kettle", (2.67, 2.80, 1.05), .08, .16, METAL, segments=14); [make_cyl(f"Counter_Mug_{i}", (2.6 + .12 * (i % 2), 3.55 + .13 * i, .975), .038, .09, SPINES[i + 3], segments=10) for i in range(4)]; bx("Cereal_Box", 2.70, 2.78, 3.86, 4.05, .93, 1.22, (0.82, 0.62, 0.22, 1)); make_soft_box("Counter_Towel", (2.335, 2.75, .68), (.03, .28, .42), (0.72, 0.66, 0.56, 1), round=.3)
    # the floor: the split bag and the cereal kicked down the way, crayons, drawings, the mirror, the purse
    make_soft_box("Cheerio_Bag", (1.75, 4.55, .10), (.42, .30, .20), (0.80, 0.70, 0.50, 1), yaw=.4, round=.6, puff=.2)
    for i in range(150):
        t = rnd.random() ** 1.7; a = rnd.uniform(2.3, 4.6); r = .25 + 2.6 * t * (1 if rnd.random() < .5 else .35); x, y = 1.72 + math.cos(a) * r * .9, 4.45 + math.sin(a) * r
        if x < -.40 and y > 3.3: continue
        make_cyl(f"Cheerio_Stock_{i}", (max(-2.6, min(2.2, x)), max(.4, y), .008), .013, .016, (0.82, 0.62, 0.32, 1), segments=7)
    for i, c in enumerate(((.7, .2, .2, 1), (.2, .36, .66, 1), (.26, .52, .26, 1), (.86, .68, .2, 1), (.46, .26, .5, 1), (.5, .3, .18, 1), (.86, .46, .2, 1))): make_rot_box(f"Crayon_{i}", (1.05 + .13 * (i % 4) + .03 * i, 3.55 + .13 * (i // 2) - .06 * (i % 3), .009), (.09, .014, .014), c, yaw=.9 * i)
    for i, (x, y, a) in enumerate(((1.75, 3.55, .3), (1.98, 3.25, -.2), (1.42, 3.05, .7))): make_rot_box(f"Drawing_{i}", (x, y, .006 + .004 * i), (.30, .22, .008), (0.90, 0.88, 0.82, 1), yaw=a); make_rot_box(f"Drawing_{i}_Marks", (x, y, .012 + .004 * i), (.17, .10, .004), [(.7, .3, .3, 1), (.3, .45, .7, 1), (.35, .55, .3, 1)][i], yaw=a + .4)
    make_lathe("Little_Mirror", (1.30, 2.60, 0), [(0, 0), (.055, 0), (.055, .012), (0, .012)], (0.24, 0.20, 0.22, 1), segments=18); make_cyl("Little_Mirror_Glass", (1.30, 2.60, .014), .046, .004, (0.80, 0.84, 0.86, 1), segments=18); make_soft_box("Purse", (.55, 2.05, .13), (.34, .16, .26), (0.36, 0.20, 0.18, 1), yaw=.5, round=.3); make_tube("Purse_Strap", [(.42, 1.98, .24), (.36, 1.9, .10), (.62, 1.82, .015), (.74, 2.0, .06), (.68, 2.12, .24)], .010, (0.30, 0.16, 0.14, 1))
    # where she sits with her screen: an old easy chair turned to nothing, the laptop on its arm table
    armchair("Easy_Chair", -.95, 1.35, 2.5, (0.36, 0.38, 0.42, 1), WOOD_DK); round_table("Side_Table", -1.72, 1.25, .24, .52, WOOD_DK); make_rot_box("Laptop_Base", (-1.72, 1.25, .53), (.34, .24, .02), (0.30, 0.30, 0.32, 1), yaw=2.5); make_rot_box("Laptop_Screen", (-1.80, 1.14, .65), (.34, .014, .22), (0.52, 0.64, 0.74, 1), yaw=2.5, roll=-.25)
    # toys, a small bed of cushions in the corner, clothes; the doors
    make_soft_box("Child_Mat", (-2.35, 2.45, .07), (1.15, .72, .13), (0.46, 0.52, 0.56, 1), round=.3); make_soft_box("Child_Pillow", (-2.72, 2.45, .17), (.32, .44, .10), (0.72, 0.70, 0.66, 1), round=.5, puff=.2); [make_box(f"Toy_Block_{i}", (-1.45 + .13 * (i % 3), 2.55 + .15 * (i // 3), .035 + (.07 if i == 6 else 0)), (.07, .07, .07), [(.70, .26, .22, 1), (.28, .42, .62, 1), (.82, .68, .28, 1)][i % 3]) for i in range(7)]; ball("Toy_Ball", -.1, 2.9, .09, .09, (0.62, 0.24, 0.22, 1)); heap("Laundry", -2.6, .55, .40, .38, [(0.50, 0.48, 0.46, 1), (0.34, 0.38, 0.44, 1), (0.58, 0.44, 0.42, 1)], seed=4)
    door("Hall_Door", "S", 0, 2.1, (0.52, 0.49, 0.45, 1), w=.92, h=2.08); door("Bath_Door", "S", 0, -.4, (0.70, 0.68, 0.64, 1), w=.80, h=2.05); [flat(f"Hall_Door_Bolt_{i}", "S", 0, 1.70, 1.80, -.05, .0, z, z + .08, METAL) for i, z in enumerate((1.25, 1.45))]; [flat(f"Coat_Hook_{i}", "S", 0, .75 + .28 * i, .79 + .28 * i, 0, .08, 1.65, 1.69, WOOD_DK) for i in range(3)]; make_soft_box("Coat", (.77, .11, 1.28), (.36, .15, .82), (0.30, 0.30, 0.34, 1), round=.4); make_soft_box("Small_Coat", (1.05, .10, 1.42), (.24, .12, .50), (0.62, 0.42, 0.24, 1), round=.4)
    make_cyl("Ceiling_Lamp", (0, 3.4, H - .05), .19, .10, (0.90, 0.88, 0.80, 1), segments=22); frame("Poster_E", "E", X, 6.55, 1.75, .5, .7, WOOD_DK, (0.44, 0.46, 0.46, 1)); [flat(f"Child_Drawing_Wall_{i}", "E", X, .5 + .32 * i, .76 + .32 * i, 0, .01, 1.05 + .08 * (i % 2), 1.27 + .08 * (i % 2), (0.88, 0.86, 0.80, 1)) for i in range(3)]
    # the wet grey city
    skyline("City", -46, 46, D + 26, D + 38, seed=21, hmin=14, hmax=40, col=(0.44, 0.44, 0.46, 1), z=-16, step=7); skyline("City_Near", -40, 40, D + 15, D + 18, seed=22, hmin=9, hmax=16, col=(0.46, 0.34, 0.30, 1), z=-14, step=8); bx("City_Street", -80, 80, D + 1, D + 70, -16.3, -16, (0.30, 0.31, 0.32, 1))
    out("studio_of_the_child", gamma=.85)


if __name__ == "__main__": main()
