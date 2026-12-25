"""Iris's silver trailer, the caravan and the museum — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. "It is Arizona in the year
1964" (ep06 node 7), the hour before dark. Built from
vol5_prelude_arcana_ep05_iris.json:
  6  "Out the window of her silverstream trailer, Iris sees the world end"
  11 "goes to her shelf, preparing a final tin of cat food … priceless works
     sheltered in the trailer"            13 "the bedroom portion of her trailer,
     rummages through a small cabinet … documents, photographs and a bible"
  17 "she walks along the trail leading to the caravan"
vol5_prelude_arcana_ep06_old_woman.json:
  9, 11 "finishes washing her dishes … a towelette, an olive yellow green"
  13 "her bedstand … the drawer"          15 "the blades of the blinds"
  17 "wind chime … Her trailer isn't far from the others, but it is the furthest
     out, save for Trini's which is past hers even further."
  18, 30 Devin hammering "fortifications in place on his trailer … mud and wood …
     an adobe cement"                     36 "Rafael who paints recklessly on the
     roof of his trailer … his easel"     36 "John's place"
  48 "the museum … the fine work that Devin has put in, the areas where shabbily
     cut corners. Inside the first section of the museum is a photo exhibit
     dedicated to the life and times of Grace Knight and company."
Laid out after the paintings the scenes show (vol5_prelude_ep05_iris.jpg,
vol5_prelude_ep06_old_woman.jpg). The cat is not built: it moves.

Iris's trailer: inside x -1.35..1.35, y 0..8.6, floor z 0, the desert at -0.62.
Her door is in the east side. The trail runs north to the museum at (9, 38).
Three plans: v5p_iris_trailer (inside), v5p_iris_caravan, v5p_grace_knight_museum.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_prism, make_blob
from _props.furniture import make_bed, make_chair
from _props.stage_kit import *

ALU, ALU_DK, LINING, OAK, OAK_DK = (0.72, 0.73, 0.74, 1), (0.52, 0.53, 0.55, 1), (0.74, 0.68, 0.58, 1), (0.56, 0.38, 0.22, 1), (0.40, 0.27, 0.16, 1)
SAND, VINYL, STEEL, TOWEL = (0.72, 0.54, 0.40, 1), (0.30, 0.40, 0.28, 1), (0.66, 0.66, 0.66, 1), (0.55, 0.56, 0.28, 1)
X, L, G = 1.35, 8.6, -0.62
ARCH = [(1.35, 1.78), (1.27, 2.02), (1.02, 2.24), (.60, 2.37), (0, 2.42)]                 # half the roof, from the wall up


def roof(name, x, y0, y1, arch, t, col, z=0.0, sx=1.0):
    full = [(-a, b) for a, b in arch] + [(a, b) for a, b in arch[::-1][1:]]
    for i, (p, q) in enumerate(zip(full, full[1:])):
        d = math.hypot(q[0] - p[0], q[1] - p[1]); n = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d); o = lambda v: (v[0] * sx + n[0] * t, v[1] + n[1] * t)
        make_prism(f"{name}_{i}", (x, (y0 + y1) / 2, z), [(p[0] * sx, p[1]), (q[0] * sx, q[1]), o(q), o(p)], y1 - y0, col, axis="Y")


def end_cap(name, x, y, k, w, h0, h1, hole, z=0.0):
    """the rounded end of a silver trailer in three slices, with the window left open; k = +1 north, -1 south"""
    for s in range(4):
        d = .17; a, b = y + k * s * d, y + k * (s + 1) * d; f = math.cos((s + .7) / 4.6 * math.pi / 2) ** .55; hw = w * f; lo, zz0, zz1, wd = h0 + (1 - f) * .5, *hole
        Y0, Y1 = min(a, b), max(a, b)
        for sg in (-1, 1): bx(f"{name}_{s}_Side{sg:+d}", x + sg * wd / 2, x + sg * hw, Y0, Y1, z + lo, z + h1, ALU)
        bx(f"{name}_{s}_Under", x - wd / 2, x + wd / 2, Y0, Y1, z + lo, z + zz0, ALU)
        if zz1 < h1: bx(f"{name}_{s}_Over", x - wd / 2, x + wd / 2, Y0, Y1, z + zz1, z + h1, ALU)
        arch = [(-a_ * f * 1.05, h1 + (b_ - 1.78) * 1.1 * (.55 + .45 * f)) for a_, b_ in ARCH] + [(a_ * f * 1.05, h1 + (b_ - 1.78) * 1.1 * (.55 + .45 * f)) for a_, b_ in ARCH[::-1][1:]]
        make_prism(f"{name}_{s}_Dome", (x, (Y0 + Y1) / 2, z), arch[::-1], d, ALU, axis="Y")


def blinds(name, side, at, c, z0, z1, w, col=(0.80, 0.74, 0.62, 1)):
    n = int((z1 - z0) / .055)
    for i in range(n):
        z = z0 + .055 * i; P = {"W": (at + .06, c, z), "E": (at - .06, c, z)}[side]; make_rot_box(f"{name}_Stock_{i}", P, (.045, w, .006), col, pitch=.6 if side == "W" else -.6)
    flat(f"{name}_Head", side, at, c - w / 2, c + w / 2, .03, .09, z1, z1 + .05, col)


def her_trailer():
    W = [(1.35, .95, 1.62, 1.3), (4.05, 1.05, 1.62, 1.2), (7.45, 1.0, 1.55, .9)]; E = [(1.0, 0.0, 1.76, .78), (3.05, .82, 1.66, 1.7), (7.45, 1.0, 1.55, .9)]; N = [(0, .95, 1.62, 1.5)]
    bx("Iris_Floor", -X, X, 0, L, -.14, 0, (0.50, 0.40, 0.32, 1))
    for i in range(3):
        for j in range(9):
            if (i + j) % 2: bx(f"Iris_Floor_Stock_Tile_{i}{j}", -X + .9 * i, -X + .9 * (i + 1), .955 * j, .955 * (j + 1), 0, .003, (0.40, 0.31, 0.25, 1))
    for s, h in (("W", W), ("E", E), ("N", N), ("S", N)): wall(f"Iris_Wall_{s}", s, -X, X, 0, L, 1.78, LINING, h, t=.10, ext=ALU)
    roof("Iris_Lining", 0, 0, L, ARCH, .05, LINING); roof("Iris_Skin", 0, -.10, L + .10, [(a + .05 if a else 0, b + .05) for a, b in ARCH], .05, ALU)
    for y, k in ((L + .10, 1), (-.10, -1)): end_cap(f"Iris_Cap{k:+d}", 0, y, k, 1.45, -.14, 1.78, (.95, 1.62, 1.5))
    for y in (0, L):                                       # the inside of the ends above the wall
        make_prism(f"Iris_EndTop_{y}", (0, y + (.05 if y else -.05), 0), ([(-a, b) for a, b in ARCH] + [(a, b) for a, b in ARCH[::-1][1:]])[::-1], .10, LINING, axis="Y")
    bx("Iris_Belly", -1.42, 1.42, -.1, L + .1, -.34, -.14, ALU_DK)
    for s, hs in (("W", W), ("E", E[1:])):
        for i, (c, a, b, w) in enumerate(hs): window(f"Iris_Win_{s}{i}", s, -X if s == "W" else X, c, a, b, w, ALU_DK, cols=1 if (s, i) == ("E", 0) else 2, rows=1, t=.10, casing=.05, sill=.06)
    for s, at in (("N", L), ("S", 0)): window(f"Iris_Win_{s}", s, at, 0, .95, 1.62, 1.5, ALU_DK, cols=2, rows=1, t=.10, casing=.05, sill=.06)
    blinds("Iris_Blind_Sink", "W", -X, 4.05, 1.33, 1.63, 1.2); blinds("Iris_Blind_Big", "E", X, 3.05, 1.47, 1.68, 1.72); blinds("Iris_Blind_Couch", "W", -X, 1.35, 1.3, 1.63, 1.3)
    # the door stands open against the side
    make_rot_box("Iris_Door", (1.47 + .39, .60, .87), (.76, .05, 1.72), ALU, yaw=.10); make_rot_box("Iris_Door_Window", (1.47 + .39, .565, 1.32), (.42, .02, .5), (0.40, 0.46, 0.50, 1), yaw=.10)
    # the kitchen along the west side: the range, the counter, the sink under the window, the icebox
    bx("Iris_Range", -X, -.74, 2.30, 2.98, .06, .90, (0.90, 0.88, 0.82, 1)); bx("Iris_Range_Kick", -X, -.80, 2.30, 2.98, 0, .06, OAK_DK); bx("Iris_Range_Top", -X, -.72, 2.29, 2.99, .90, .93, (0.24, 0.24, 0.25, 1)); bx("Iris_Range_Door", -.745, -.715, 2.36, 2.92, .20, .70, (0.80, 0.78, 0.72, 1)); rod("Iris_Range_Handle", (-.69, 2.40, .73), (-.69, 2.88, .73), .012, STEEL)
    for i, (a, b) in enumerate(((-1.18, 2.47), (-1.18, 2.81), (-.90, 2.47), (-.90, 2.81))): make_cyl(f"Iris_Burner_{i}", (a, b, .94), .09, .025, (0.14, 0.14, 0.14, 1), segments=14); 
    for i in range(4): make_cyl(f"Iris_Range_Knob_{i}", (-.715, 2.44 + .14 * i, .82), .025, .03, (0.2, 0.2, 0.2, 1), segments=10, axis="X")
    make_lathe("Iris_Kettle", (-1.18, 2.81, .955), [(0, 0), (.10, 0), (.115, .05), (.08, .13), (.03, .15), (0, .17)], STEEL, segments=16); make_tube("Iris_Kettle_Handle", [(-1.27, 2.81, 1.07), (-1.24, 2.81, 1.17), (-1.12, 2.81, 1.17), (-1.09, 2.81, 1.07)], .010, OAK_DK)
    bx("Iris_Counter_Body", -X, -.76, 2.98, 5.30, .08, .88, OAK); bx("Iris_Counter_Kick", -X, -.82, 2.98, 5.30, 0, .08, OAK_DK); bx("Iris_Counter_Top_A", -X, -.72, 2.98, 3.75, .88, .93, (0.60, 0.56, 0.48, 1)); bx("Iris_Counter_Top_B", -X, -.72, 4.35, 5.30, .88, .93, (0.60, 0.56, 0.48, 1)); bx("Iris_Counter_Top_C", -.86, -.72, 3.75, 4.35, .88, .93, (0.60, 0.56, 0.48, 1)); bx("Iris_Counter_Top_D", -X, -1.24, 3.75, 4.35, .88, .93, (0.60, 0.56, 0.48, 1)); bx("Iris_Sink", -1.24, -.86, 3.75, 4.35, .885, .895, STEEL)
    make_tube("Iris_Tap", [(-1.29, 4.05, .93), (-1.29, 4.05, 1.18), (-1.18, 4.05, 1.24), (-1.08, 4.05, 1.17)], .014, STEEL)
    for i, y in enumerate((3.02, 3.58, 4.14)): bx(f"Iris_Counter_Door_{i}", -.765, -.735, y, y + .52, .14, .66, shade(OAK, 1.12)); bx(f"Iris_Counter_Drawer_{i}", -.765, -.735, y, y + .52, .70, .85, shade(OAK, 1.12)); ball(f"Iris_Counter_Pull_{i}", -.72, y + .26, .775, .016, STEEL)
    bx("Iris_Icebox", -.765, -.725, 4.70, 5.26, .10, .86, (0.86, 0.85, 0.80, 1)); rod("Iris_Icebox_Handle", (-.70, 4.76, .5), (-.70, 4.76, .72), .012, STEEL)
    make_rot_box("Iris_Towel", (-.675, 2.66, .56), (.02, .30, .36), TOWEL); 
    for i in range(4): make_cyl(f"Iris_Plate_{i}", (-1.05, 4.55, .955 + .012 * i), .12, .010, (0.88, 0.85, 0.78, 1), segments=18)
    bowl("Iris_Fruit_Bowl", -.98, 3.35, .93, (0.60, 0.42, 0.28, 1), .13, .07)
    for i in range(3): make_lathe(f"Iris_Canister_{i}", (-1.20, 4.82 + .16 * i, .93), [(0, 0), (.06, 0), (.06, .16 - .03 * i), (.045, .18 - .03 * i), (0, .19 - .03 * i)], [(0.76, 0.52, 0.30, 1), (0.60, 0.60, 0.50, 1), (0.70, 0.40, 0.30, 1)][i], segments=14)
    plant("Iris_Herbs", -1.18, 3.52, .93, .30, .13, seed=3)
    for i, (a, b) in enumerate(((2.3, 3.25), (4.85, 5.3))): bx(f"Iris_Upper_{i}", -X, -.98, a, b, 1.66, 2.02, OAK); bx(f"Iris_Upper_Face_{i}", -.985, -.96, a + .04, b - .04, 1.70, 1.98, shade(OAK, 1.12))
    # across from it: the table under the big window, her chair, the shelf of tins, the paintings she shelters
    bx("Iris_Table_Top", .42, X, 2.28, 3.60, .73, .775, (0.80, 0.74, 0.62, 1)); make_cyl("Iris_Table_Round", (.42, 2.94, .7525), .66, .045, (0.80, 0.74, 0.62, 1), segments=28); make_tube("Iris_Table_Edge", [(1.33, 2.27, .7525), (.42, 2.27, .7525)] + [(.42 - math.sin(t * math.pi / 12) * .665, 2.94 - math.cos(t * math.pi / 12) * .665, .7525) for t in range(1, 12)] + [(.42, 3.61, .7525), (1.33, 3.61, .7525)], .024, STEEL)
    make_cyl("Iris_Table_Leg", (.15, 2.94, .365), .035, .73, STEEL, segments=12); make_cyl("Iris_Table_Foot", (.15, 2.94, .02), .22, .04, STEEL, segments=18)
    for nm, x, y, a in (("Iris_Chair", .55, 1.92, 0), ("Iris_Chair_B", .62, 3.98, math.pi)):
        c, s = math.cos(a), math.sin(a); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); make_soft_box(f"{nm}_Seat", P(0, 0, .45), (.42, .42, .08), VINYL, yaw=a, round=.25); make_soft_box(f"{nm}_Back", P(0, -.21, .74), (.40, .06, .30), VINYL, yaw=a, round=.3)
        for u in (-.18, .18): make_tube(f"{nm}_Frame_{u:+.2f}", [P(u, .20, 0), P(u, .20, .42), P(u, -.19, .42), P(u, -.22, .84)], .012, STEEL); rod(f"{nm}_LegB_{u:+.2f}", P(u, -.17, .42), P(u, -.24, 0), .012, STEEL)
    for i in range(3): make_rot_box(f"Iris_Book_{i}", (1.12, 2.45, .795 + .04 * i), (.17, .24, .036), SPINES[i * 3], yaw=.2 * i)
    plant("Iris_Cactus", 1.14, 3.46, .775, .30, .10, leaf=(0.36, 0.46, 0.30, 1), seed=4); make_cyl("Iris_Ashtray", (.55, 3.3, .785), .06, .02, (0.60, 0.40, 0.30, 1), segments=14); make_cyl("Iris_CatDish", (-.40, 1.55, .02), .09, .04, (0.70, 0.40, 0.28, 1), segments=16)
    bx("Iris_Shelf", 1.08, X, 3.95, 5.25, 1.74, 1.77, OAK)
    for k in (4.1, 5.1): beam(f"Iris_Shelf_Bracket_{k}", (1.10, k, 1.73), (1.34, k, 1.52), .025, .03, OAK_DK)
    for i in range(9): make_cyl(f"Iris_Tin_{i}", (1.21 + .02 * (i % 2), 4.03 + .115 * i, 1.77 + .055), .043, .11, [(0.70, 0.42, 0.24, 1), (0.52, 0.56, 0.52, 1), (0.74, 0.62, 0.36, 1)][i % 3], segments=12)
    plant("Iris_Trailing", 1.18, 5.14, 1.77, .30, .16, seed=6, trail=True)
    rnd = random.Random(5)
    for i in range(6):                                     # canvases leaning on the wall, the biggest at the back
        w, h = (1.05, 1.35) if i < 1 else (.85 - .06 * i, 1.15 - .12 * i); y = 4.72 + (.06 if i % 2 else -.10) + .03 * i; make_rot_box(f"Iris_Canvas_{i}", (1.24 - .075 * i, y, h / 2 + .01), (.028, w, h), (0.66, 0.56, 0.44, 1) if i % 2 else (0.58, 0.46, 0.34, 1), pitch=.10)
    make_rot_box("Iris_Canvas_Picture", (.83, 4.85, .275), (.012, .50, .44), (0.50, 0.44, 0.42, 1), pitch=.10)
    # the partition, the closet, the bedroom
    for sg in (-1, 1): bx(f"Iris_Partition_{sg:+d}", .40 if sg > 0 else -X, X if sg > 0 else -.40, 5.36, 5.42, 0, 1.78, OAK)
    make_prism("Iris_Partition_Head", (0, 5.39, 0), [(1.35, 1.78), (1.27, 2.02), (1.02, 2.24), (.6, 2.37), (0, 2.42), (-.6, 2.37), (-1.02, 2.24), (-1.27, 2.02), (-1.35, 1.78), (-.4, 1.78), (-.4, 1.96), (.4, 1.96), (.4, 1.78)], .06, OAK, axis="Y")
    bx("Iris_Closet", .62, X, 5.42, 6.15, 0, 2.0, OAK); bx("Iris_Closet_Door", .595, .62, 5.47, 6.10, .08, 1.94, shade(OAK, 1.12)); ball("Iris_Closet_Knob", .58, 5.56, 1.0, .02, STEEL)
    curtain("Iris_Doorway_Blanket", "S", 5.36, -.62, -.42, .35, 1.95, (0.56, 0.24, 0.18, 1), folds=3, out=-.18)
    top = make_bed("Iris_Bed", .20, 7.45, head="+Y", w=2.2, d=2.0, style="captain", frame_col=OAK, blanket_col=(0.62, 0.34, 0.24, 1), headboard=False)
    make_soft_box("Iris_Bed_Serape", (.2, 6.85, top + .075), (2.0, .55, .05), (0.74, 0.50, 0.28, 1), round=.3)
    bx("Iris_Bedstand", -X, -.90, 5.62, 6.12, 0, .66, OAK); bx("Iris_Bedstand_Drawer", -.905, -.885, 5.66, 6.08, .44, .62, shade(OAK, 1.12)); bx("Iris_Bedstand_Door", -.905, -.885, 5.66, 6.08, .06, .40, shade(OAK, 1.12)); table_lamp("Iris_Bed_Lamp", -1.15, 5.98, .66, .42); make_rot_box("Iris_Bible", (-1.05, 5.74, .68), (.13, .18, .04), (0.12, 0.10, 0.10, 1), yaw=.2)
    make_rot_box("Iris_Papers", (-1.05, 5.74, .705), (.21, .16, .012), (0.88, 0.84, 0.74, 1), yaw=-.3)
    # the south end: a daybed under the window where she sorts the museum's photographs
    bx("Iris_Daybed_Base", -X, .45, .04, .74, 0, .34, OAK); make_soft_box("Iris_Daybed_Seat", (-.45, .40, .42), (1.78, .68, .17), VINYL, round=.2)
    for i in range(4): make_rot_box(f"Iris_Photo_Box_{i}", (-1.05 + .33 * i, .34 + .04 * (i % 2), .60), (.29, .24, .19), [(0.60, 0.46, 0.32, 1), (0.46, 0.36, 0.26, 1)][i % 2], yaw=.08 * i - .1)
    rug("Iris_Rug", -.42, .38, 3.7, 5.2, (0.60, 0.30, 0.20, 1), (0.36, 0.24, 0.18, 1))
    bx("Iris_Ceiling_Vent", -.22, .22, 4.0, 4.5, 2.36, 2.41, (0.88, 0.86, 0.80, 1)); make_cyl("Iris_Ceiling_Lamp", (0, 2.4, 2.38), .12, .06, (0.96, 0.90, 0.72, 1), segments=18)
    # outside: wheels, hitch, step, awning, wind chimes
    for sg in (-1, 1):
        for k, y in enumerate((3.9, 4.85)): make_cyl(f"Iris_Wheel_{sg:+d}{k}", (sg * 1.32, y, G + .35), .35, .2, (0.12, 0.12, 0.12, 1), axis="X", segments=18); make_cyl(f"Iris_Hub_{sg:+d}{k}", (sg * 1.43, y, G + .35), .17, .02, STEEL, axis="X", segments=14)
        for y in (.4, 8.1): bx(f"Iris_Jack_{sg:+d}{y}", sg * 1.1 - .12, sg * 1.1 + .12, y - .12, y + .12, G, -.34, (0.50, 0.46, 0.42, 1))
    beam("Iris_Hitch_A", (-.6, -.7, -.3), (0, -1.75, -.3), .08, .1, ALU_DK); beam("Iris_Hitch_B", (.6, -.7, -.3), (0, -1.75, -.3), .08, .1, ALU_DK); bx("Iris_Hitch_Block", -.15, .15, -1.9, -1.6, G, -.32, (0.50, 0.46, 0.42, 1)); make_cyl("Iris_GasBottle", (0, -1.15, -.02), .16, .52, (0.80, 0.78, 0.72, 1), segments=16)
    for i in range(3): bx(f"Iris_Step_{i}", 1.46, 1.46 + .30 * (3 - i), .52, 1.48, G + .19 * i, G + .19 * (i + 1), OAK_DK)
    make_rot_box("Iris_Awning", (2.32, 1.55, 2.02), (1.75, 2.9, .05), (0.62, 0.52, 0.40, 1), pitch=.16)
    for y in (.2, 2.9): make_cyl(f"Iris_Awning_Post_{y}", (3.08, y, (G + 1.9) / 2), .035, 1.9 - G, OAK_DK, segments=8)
    make_cyl("Iris_Chime_Top", (2.9, 2.55, 1.66), .08, .02, OAK_DK, segments=12); rod("Iris_Chime_Cord", (2.9, 2.55, 1.66), (2.9, 2.55, 1.92), .006, OAK_DK)
    for i in range(6): a = i * math.tau / 6; make_cyl(f"Iris_Chime_{i}", (2.9 + math.cos(a) * .06, 2.55 + math.sin(a) * .06, 1.47 - .02 * i), .010, .34 + .03 * i, STEEL, segments=8); 
    make_lathe("Iris_Pail", (1.85, 2.25, G), [(0, 0), (.13, 0), (.17, .30), (.155, .30), (.12, .03), (0, .03)], STEEL, segments=16); plant("Iris_Outdoor_Pot", 1.75, 2.75, G, .7, .25, leaf=(0.40, 0.46, 0.30, 1), seed=9)
    make_chair("Iris_Outdoor_Chair", 2.35, 3.6, yaw=-1.7, wood=OAK_DK, z0=G)


def caravan(name, x, y, along, col, L=7.0, band=None):
    """a neighbour's trailer: a rounded box on wheels, its windows dark, its door toward -y (along X) or +x (along Y)"""
    prof = [(-1.2, .55), (1.2, .55), (1.3, .9), (1.3, 2.2), (1.15, 2.6), (.8, 2.85), (0, 2.95), (-.8, 2.85), (-1.15, 2.6), (-1.3, 2.2), (-1.3, .9)]; ax = "Y" if along == "Y" else "X"
    for s, (f, a, b) in enumerate(((1, -L / 2, L / 2), (.93, L / 2, L / 2 + .25), (.93, -L / 2 - .25, -L / 2), (.78, L / 2 + .25, L / 2 + .45), (.78, -L / 2 - .45, -L / 2 - .25))):
        m = (a + b) / 2; p = [(u * f, 1.7 + (v - 1.7) * f) for u, v in prof]; make_prism(f"{name}_Body_{s}", (x, y + m, G) if ax == "Y" else (x + m, y, G), p, b - a, col, axis=ax)
    def B(nm, u0, u1, v, z0, z1, c, t=.03):                # on the side that faces the trail
        if ax == "Y": bx(f"{name}_{nm}", x + v - t, x + v + t, y + u0, y + u1, G + z0, G + z1, c)
        else: bx(f"{name}_{nm}", x + u0, x + u1, y - v - t, y - v + t, G + z0, G + z1, c)
    for v in (1.3, -1.3):
        for i, u in enumerate((-2.6, 1.2)): B(f"Window_{v:+.0f}{i}", u, u + 1.2, v, 1.45, 2.1, (0.24, 0.28, 0.32, 1)); B(f"WindowFrame_{v:+.0f}{i}", u - .06, u + 1.26, v * .995, 1.39, 2.16, STEEL, .025)
        if band: B(f"Band_{v:+.0f}", -L / 2, L / 2, v * .998, 1.05, 1.28, band, .015)
    B("Door", -.55, .25, 1.3, .62, 2.35, shade(col, .85), .04)
    for i in range(2): B(f"Step_{i}", -.6, .3, 1.55 + .28 * (1 - i), 0, .25 * (i + 1), OAK_DK, .15)
    for u in (-.55, .55):
        for v in (-1.05, 1.05): c = (x + v, y + u, G + .33) if ax == "Y" else (x + u, y + v, G + .33); make_cyl(f"{name}_Wheel_{u:+.0f}{v:+.0f}", c, .33, .22, (0.12, 0.12, 0.12, 1), axis="X" if ax == "Y" else "Y", segments=16)


def desert():
    bed = lambda y: 4.6 + 1.6 * math.sin(y * .09) + (.12 * max(0, y - 12))              # the trail's middle
    def h(x, y):
        d = abs(x - bed(y)); near = max(0, 1 - max(0, max(abs(x) - 4, abs(y - 4) - 7)) / 6); far = math.hypot(x - 5, y - 18)
        flatish = near + max(0, 1 - max(0, abs(x - 9) - 8) / 4) * max(0, 1 - max(0, abs(y - 39) - 8) / 4); return G - (.05 if d < 1.3 else 0) + (.16 * math.sin(x * .5 + y * .3) * math.cos(y * .4 - x * .2) + .05 * math.sin(x * 1.7) * math.sin(y * 1.3)) * min(1, max(0, (d - 1.3) / 4)) * max(0, 1 - flatish) + max(0, far - 34) * .02
    painted_ground("Desert", -44, 56, -36, 64, 1.0, h, lambda x, y, z: shade(SAND, 1.10 if abs(x - bed(y)) < 1.4 else .93 + .05 * math.sin(x * 2.1 + y * 1.3)))
    # Devin's: half shut in with planks, blocks and a mortar box
    caravan("Devin", -7.5, 17.5, "Y", (0.72, 0.68, 0.58, 1), band=(0.42, 0.52, 0.50, 1))
    for i in range(7): make_rot_box(f"Devin_Board_{i}", (-6.08, 14.9 + .42 * i + .1 * (i % 2), G + 1.55), (.045, .24, 1.9 - .12 * (i % 3)), shade(OAK, .9 + .05 * (i % 4)), roll=.05 * ((i % 3) - 1))
    for z in (.95, 1.75): make_rot_box(f"Devin_Board_Cross_{z}", (-6.02, 16.2, G + z), (.045, 3.2, .16), OAK_DK, roll=.03)
    for r in range(4):
        for i in range(8 - r): bx(f"Devin_Adobe_{r}_{i}", -5.9, -5.55, 18.6 + .44 * i + .22 * (r % 2), 19.02 + .44 * i + .22 * (r % 2), G + .2 * r, G + .2 * (r + 1) - .012, shade((0.66, 0.46, 0.32, 1), .92 + .06 * ((i * 3 + r) % 3)))
    bx("Devin_Mortar_Box", -4.9, -3.5, 16.6, 17.4, G, G + .26, OAK_DK); bx("Devin_Mortar", -4.84, -3.56, 16.66, 17.34, G + .26, G + .28, (0.50, 0.38, 0.28, 1)); table("Devin_Sawhorse", -4.4, 14.4, 1.5, .5, .8, OAK_DK, z=G); make_rot_box("Devin_Hammer", (-4.3, 14.4, G + .82), (.32, .035, .035), OAK, yaw=.5); bx("Devin_Hammer_Head", -4.2, -4.08, 14.42, 14.56, G + .80, G + .85, STEEL); bx("Devin_Toolbox", -4.9, -4.55, 14.25, 14.5, G + .80, G + 1.0, (0.60, 0.22, 0.16, 1))
    for i in range(5): make_rot_box(f"Devin_Lumber_{i}", (-3.4, 19.2 + .2 * i, G + .06 + .05 * (i % 3)), (3.0, .18, .05), OAK, yaw=1.5 + .04 * i)
    # the blocks by the trail
    for r in range(4):
        for i in range(5 - r): bx(f"Trail_Adobe_{r}_{i}", 8.0 + .48 * i + .24 * r, 8.45 + .48 * i + .24 * r, 6.4, 6.72, G + .22 * r, G + .22 * (r + 1) - .012, (0.70, 0.50, 0.36, 1))
    for i in range(4): bx(f"Trail_Adobe_Loose_{i}", 7.4 + .7 * i, 7.85 + .7 * i, 5.3 + .25 * (i % 2), 5.62 + .25 * (i % 2), G, G + .21, (0.66, 0.46, 0.32, 1))
    # Rafael's: the easel and a chair on the roof
    caravan("Rafael", 16.5, 14.5, "Y", (0.78, 0.74, 0.66, 1), band=(0.70, 0.36, 0.22, 1)); rz = G + 2.95
    for i, (a, b) in enumerate((((16.2, 13.4, rz - .1), (16.45, 13.75, rz + 1.6)), ((16.9, 13.4, rz - .1), (16.6, 13.75, rz + 1.6)), ((16.5, 14.5, rz - .1), (16.52, 13.8, rz + 1.55)))): beam(f"Rafael_Easel_{i}", a, b, .04, .05, OAK_DK)
    make_rot_box("Rafael_Easel_Canvas", (16.5, 13.55, rz + .95), (1.1, .04, .85), (0.80, 0.56, 0.46, 1), roll=-.18); make_chair("Rafael_Chair", 16.2, 15.6, yaw=2.9, wood=OAK, z0=rz - .06); make_cyl("Rafael_Paint_Tin", (16.9, 14.9, rz + .05), .1, .2, (0.70, 0.30, 0.22, 1), segments=12)
    for i in range(9): bx(f"Rafael_Ladder_Rung_{i}", 15.02 - .04 * i + .0, 15.07 - .04 * i, 16.0, 16.45, G + .3 + .32 * i, G + .34 + .32 * i, OAK_DK)
    for y in (16.0, 16.45): beam(f"Rafael_Ladder_{y}", (14.75, y, G), (15.2, y, G + 3.1), .05, .06, OAK_DK)
    caravan("John", -1.5, 28.5, "X", (0.66, 0.70, 0.72, 1), band=(0.30, 0.40, 0.52, 1)); caravan("Neighbour", 21.5, 25.0, "Y", (0.74, 0.70, 0.62, 1), band=(0.46, 0.50, 0.38, 1)); caravan("Trini", -9.5, -15.0, "X", (0.78, 0.70, 0.60, 1), band=(0.62, 0.34, 0.40, 1))
    rnd = random.Random(8)
    for i in range(70):
        x, y = rnd.uniform(-26, 34), rnd.uniform(-20, 46)
        if abs(x - bed(y)) < 2.4 or (abs(x) < 4 and -3 < y < 11) or (0 < x < 18 and 30 < y < 47) or any(abs(x - a) < 5 and abs(y - b) < 5.5 for a, b in ((-7.5, 17.5), (16.5, 14.5), (-1.5, 28.5), (21.5, 25), (-9.5, -15))): continue
        z = h(x, y) - .05
        if i % 3: bush(f"Sage_{i}", x, y, rnd.uniform(.35, .7), rnd.uniform(.4, .8), z, shade((0.46, 0.46, 0.32, 1), rnd.uniform(.85, 1.15)), i)
        else: grass(f"DryGrass_{i}", x, y, z, .5, .35, (0.74, 0.60, 0.38, 1), 9, i)
    for i, (x, y, s) in enumerate(((-4.6, 9.8, 1.0), (10.6, 12.5, 1.25), (-13, 25, 1.4), (24, 14, 1.3), (12.5, 1.5, 1.1), (-12, 3, 1.3), (22.5, 36, 1.5), (-10, 38, 1.3))):       # Joshua trees
        z = h(x, y) - .1; tr = (0.44, 0.36, 0.28, 1); lf = (0.42, 0.46, 0.30, 1); make_tube(f"Joshua_{i}_Trunk", [(x, y, z), (x + .05, y, z + 1.1 * s), (x - .05, y + .05, z + 1.9 * s)], .14 * s, tr, segments=8)
        for k in range(5):
            a = k * 1.35 + i; r = (.55 + .2 * (k % 2)) * s; p = (x + math.cos(a) * r, y + math.sin(a) * r, z + (2.2 + .35 * (k % 3)) * s); make_tube(f"Joshua_{i}_Limb_{k}", [(x - .02, y, z + (1.2 + .12 * k) * s), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z + (1.6 + .12 * k) * s), p], .09 * s, tr, segments=7)
            for q in range(10): b = q * 2.399; u = 1 - 2 * (q + .5) / 10 * .8; c = math.sqrt(max(0, 1 - u * u)); rod(f"Joshua_{i}_Leaf_{k}_{q}", p, (p[0] + math.cos(b) * c * .34 * s, p[1] + math.sin(b) * c * .34 * s, p[2] + u * .36 * s), .028 * s, lf, 4)
    for i in range(30): x, y = rnd.uniform(-10, 16), rnd.uniform(-8, 30); rock(f"Stone_{i}", x, y, h(x, y), rnd.choice([.09, .13, .2]), shade((0.60, 0.46, 0.36, 1), rnd.uniform(.8, 1.15)), i) if abs(x) > 2 or y > 10 or y < -2 else None
    for i, y in enumerate((-6, 18, 42)): make_cyl(f"Wire_Pole_{i}", (12.6, y, G + 3.6), .11, 7.2, OAK_DK, segments=8); bx(f"Wire_Pole_{i}_Arm", 11.9, 13.3, y - .06, y + .06, G + 6.6, G + 6.75, OAK_DK)
    for k, dx in enumerate((-.6, .6)):
        for i, (a, b) in enumerate(((-6, 18), (18, 42))): make_tube(f"Wire_{k}{i}", catenary((12.6 + dx, a, G + 6.8), (12.6 + dx, b, G + 6.8), .7), .014, (0.2, 0.2, 0.2, 1), segments=5)
    for i, (x, y, r, hh) in enumerate(((-60, 95, 34, 9), (-15, 110, 40, 12), (40, 105, 36, 10), (85, 80, 34, 9), (100, 20, 30, 8), (-90, 40, 34, 9), (-85, -30, 32, 8))): ball(f"FarHill_{i}", x, y, -2, r, (0.50, 0.38, 0.42, 1), squash=hh / r, noise=.08, seed=i)


def museum():
    """the sturdiest thing they have: adobe walls, a boarded lean-to, a cupola, the photographs in the first room"""
    x0, x1, y0, y1, H = 3.0, 15.0, 34.0, 44.0, 3.4; AD, IN = (0.72, 0.52, 0.38, 1), (0.84, 0.80, 0.72, 1); z = G + .3
    bx("Museum_Plinth", x0 - .8, x1 + .8, y0 - 2.4, y1 + .6, G - .3, z - .02, (0.60, 0.46, 0.36, 1)); bx("Museum_Plinth_Step", 7.6, 10.4, y0 - 2.9, y0 - 2.4, G - .3, G + .13, (0.56, 0.42, 0.32, 1))
    room("Museum", x0, x1, y0, y1, H, IN, (0.58, 0.46, 0.34, 1), (0.52, 0.40, 0.28, 1), {"S": [(9.0, 0, 2.5, 1.9), (5.2, 1.3, 2.5, 1.2), (12.8, 1.3, 2.5, 1.2)], "W": [(37.0, 1.9, 2.8, 1.4)], "E": [(37.0, 1.9, 2.8, 1.4)]}, t=.45, z=z, boards=.24, ext=AD)
    for i, c in enumerate((5.2, 12.8)): window(f"Museum_Win_S{i}", "S", y0, c, z + 1.3, z + 2.5, 1.2, OAK_DK, t=.45)
    for s, at in (("W", x0), ("E", x1)): window(f"Museum_Win_{s}", s, at, 37.0, z + 1.9, z + 2.8, 1.4, OAK_DK, rows=1, t=.45)
    for k in (-1, 1): make_rot_box(f"Museum_Door_{k:+d}", (9 + k * 1.02, y0 - .80, z + 1.22), (.06, .94, 2.44), OAK_DK, yaw=k * .22)
    bx("Museum_Lintel", 7.7, 10.3, y0 - .55, y0 - .40, z + 2.5, z + 2.78, OAK_DK)
    make_box("Museum_Parapet_S", (9, y0 - .3, z + H + .35), (12.9, .3, .5), AD); make_box("Museum_Parapet_N", (9, y1 + .3, z + H + .35), (12.9, .3, .5), AD); make_box("Museum_Parapet_W", (x0 - .3, 39, z + H + .35), (.3, 10.8, .5), AD); make_box("Museum_Parapet_E", (x1 + .3, 39, z + H + .35), (.3, 10.8, .5), AD)
    for i in range(7): rod(f"Museum_Viga_{i}", (4 + 1.65 * i, y0 - .85, z + H - .25), (4 + 1.65 * i, y0 - .3, z + H - .25), .09, OAK_DK, 8)
    bx("Museum_Cupola", 7.6, 10.4, 37.6, 40.4, z + H + .1, z + H + 1.7, AD)
    for sx, sy, w, d in ((9, 37.58, 1.6, .06), (9, 40.42, 1.6, .06), (7.58, 39, .06, 1.6), (10.42, 39, .06, 1.6)): make_box(f"Museum_Cupola_Light_{sx}_{sy}", (sx, sy, z + H + 1.0), (w, d, .8), (0.50, 0.56, 0.58, 1))
    from _props.geometry import make_taper_cyl; make_taper_cyl("Museum_Cupola_Roof", (9, 39, z + H + 2.15), 2.4, .15, .95, ALU_DK, segments=4)
    make_rot_box("Museum_LeanTo_Roof", (17.2, 40, z + 2.35), (4.2, 6.2, .08), ALU_DK, pitch=.20)      # where corners were cut
    for i in range(20): make_rot_box(f"Museum_LeanTo_Board_{i}", (19.0, 37.1 + .31 * i, G + 1.12), (.05, .29, 2.25 - .1 * (i % 3)), shade(OAK, .75 + .1 * (i % 4)), roll=.02 * ((i * 5) % 3 - 1))
    for i in range(12): make_rot_box(f"Museum_LeanTo_Side_{i}", (15.6 + .30 * i, 37.0, G + 1.25), (.28, .05, 2.65 - .055 * i), shade(OAK, .75 + .1 * (i % 3)))
    # the first section: photographs on the walls and on two free-standing boards, a guest book, a bench, a case
    WD = (0.18, 0.14, 0.12, 1); rnd = random.Random(12)
    def hang(nm, side, at, u0, u1, n, zz=1.74, back=False):
        w = (u1 - u0) / n
        for i in range(n): k = (i * 7 + n) % 3; W, Hh = (.62, .78) if k == 0 else (.80, .60) if k == 1 else (.52, .52); g = rnd.uniform(.42, .66); frame(f"{nm}_{i}", side, at, u0 + w * (i + .5), z + zz + .06 * ((i % 3) - 1), min(W, w - .12), Hh, WD, (g, g * .97, g * .92, 1))
    hang("Photo_W", "W", x0, 34.4, 36.1, 2); hang("Photo_W2", "W", x0, 37.9, 39.6, 2); hang("Photo_W3", "W", x0, 34.4, 39.4, 5, .88); hang("Photo_E", "E", x1, 34.4, 36.1, 2); hang("Photo_E2", "E", x1, 37.9, 39.6, 2); hang("Photo_E3", "E", x1, 34.4, 39.4, 5, .88); hang("Photo_S", "S", y0, 6.2, 7.8, 2); hang("Photo_S2", "S", y0, 10.2, 11.8, 2)
    bx("Museum_Divider_W", x0, 7.8, 40.0, 40.2, z, z + H, IN); bx("Museum_Divider_E", 10.2, x1, 40.0, 40.2, z, z + H, IN); bx("Museum_Divider_Over", 7.8, 10.2, 40.0, 40.2, z + 2.4, z + H, IN); hang("Photo_NW", "N", 40.0, 3.4, 7.6, 5); hang("Photo_NE", "N", 40.0, 10.4, 14.6, 5)
    frame("Grace_Knight_Portrait", "N", 43.98, 9.0, z + 1.75, 1.7, 2.2, WD, (0.62, 0.58, 0.52, 1))
    for k, x in enumerate((6.4, 11.6)):
        bx(f"Museum_Board_{k}", x - .06, x + .06, 36.2, 38.6, z + .25, z + 2.25, IN)
        for y in (36.25, 38.55): bx(f"Museum_Board_{k}_Post_{y}", x - .09, x + .09, y - .05, y + .05, z, z + 2.3, WD); bx(f"Museum_Board_{k}_Foot_{y}", x - .35, x + .35, y - .05, y + .05, z, z + .06, WD)
        for s, d in (("W", x + .06), ("E", x - .06)): hang(f"Photo_Board_{k}{s}", s, d, 36.35, 38.45, 3, 1.35)
    from _props.furniture import make_bench; bx("Museum_Bench_Seat", 8.2, 9.8, 37.1, 37.5, z + .40, z + .46, OAK); [bx(f"Museum_Bench_Leg_{x}", x - .04, x + .04, 37.14, 37.46, z, z + .40, OAK_DK) for x in (8.35, 9.65)]
    table("Museum_GuestTable", 11.0, 34.62, .9, .5, .86, OAK, z=z); make_rot_box("Museum_GuestBook", (11.0, 34.64, z + .885), (.44, .30, .04), (0.86, 0.82, 0.72, 1), yaw=.05)
    table("Museum_Case", 4.6, 39.3, 1.5, .62, .84, OAK, z=z); bx("Museum_Case_Glass", 3.86, 5.34, 39.0, 39.6, z + .84, z + 1.06, (0.70, 0.78, 0.80, .30)); [make_rot_box(f"Museum_Case_Photo_{i}", (4.05 + .36 * i, 39.3, z + .855), (.26, .20, .015), (.6, .57, .5, 1), yaw=.15 * (i % 3 - 1)) for i in range(4)]
    for i, (x, y) in enumerate(((5.2, 36.6), (9, 36.6), (12.8, 36.6), (9, 42.2))): rod(f"Museum_Lamp_{i}_Cord", (x, y, z + H), (x, y, z + 2.75), .01, WD); make_lathe(f"Museum_Lamp_{i}_Shade", (x, y, z + 2.55), [(.20, 0), (.05, .20), (.03, .20), (.18, 0)], ALU_DK, segments=16, loop=True); ball(f"Museum_Lamp_{i}_Bulb", x, y, z + 2.60, .05, (1, .92, .7, 1))
    for i in range(6): bx(f"Museum_Beam_{i}", 3.6 + 2.1 * i, 3.85 + 2.1 * i, y0, y1, z + H - .22, z + H, OAK_DK)
    make_box("Museum_Crate", (13.9, 42.9, z + .4), (1.2, .9, .8), OAK); make_box("Museum_Crate_B", (4.1, 43.0, z + .35), (1.0, 1.0, .7), OAK)


def main():
    clear_scene(); her_trailer(); desert(); museum(); out("iris_trailer", gamma=.8)


if __name__ == "__main__": main()
