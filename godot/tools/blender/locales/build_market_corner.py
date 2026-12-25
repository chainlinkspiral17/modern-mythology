"""The market corner where the money-changers stand — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch2 28 "the market crowd at the corner where the money-changers stand"; 37–38 "the woman who
     sells plastic buckets is in love with the man who sells plastic chairs, and that neither will
     cross the aisle, because buckets and chairs have been on opposite sides since before either of
     them was born"; "they meet every payday at the corner by the drain"
  57 "Doña Ofelia’s stall is three crates and a plank and an umbrella that was once the colors of a
     futbol team and is now the colors of sun"; 65 "The knife goes through the mango and into the
     plank and stays there"
  73–74 "his kiosk is a tin box painted green with a hatch the size of a letterbox"; "from a big
     glass jar on the counter, lollipops"; 46 "Plastic bags … full of onions and bleach and fish";
     91 "He sits on the curb"
  vol9_ch47 13 "from behind her pyramid of mangoes"; 18 "up the hill toward La Costilla"
(Made in place of vol9_the_van, which is Don Ezequiel's van and already has a plan.)
The aisle runs north from the corner (0, 0); Ofelia's stall on the west side, the kiosk on the
east kerb, the drain between them; a street crosses on the south. The painting gives her a big
tarp-roofed stall and the kiosk a money-change board; the text gives three crates, a plank and an
umbrella, and the money-changers no booth.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe, make_prism
from _props.stage_kit_c9 import *

KG, STONE = (0.24, 0.44, 0.30, 1), (0.58, 0.55, 0.51, 1); BLU = [(0.20, 0.36, 0.60, 1), (0.24, 0.42, 0.62, 1), (0.18, 0.30, 0.52, 1)]
def st(a, b, v): t = max(0.0, min(1.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)


def main():
    clear_scene(); SIGNS["names"] = 0; rnd = random.Random(5); C = [shade(q, 1.0) for q in BARRIO]; SH = [(0.30, 0.36, 0.40, 1), (0.36, 0.33, 0.30, 1), (0.28, 0.38, 0.34, 1)]
    bx("Aisle", -3.0, 3.0, -.5, 44, -.4, 0, (0.40, 0.38, 0.36, 1)); bx("Street", -60, 60, -9.5, -.5, -.4, -.004, (0.33, 0.33, 0.34, 1)); [bx(f"Kerb{k:+d}", *sorted((k * 3.0, k * 8.2)), -.4, 44, -.4, .14, STONE) for k in (-1, 1)]; [bx(f"KerbStreet{k:+d}", *sorted((k * 8.2, k * 60)), -.4, 3.6, -.4, .14, STONE) for k in (-1, 1)]; bx("Walk_S", -60, 60, -12.6, -9.5, -.4, .14, STONE); [bx(f"KerbStone_Stock_{k}{i}", *sorted((k * 3.0, k * 3.16)), -.4 + 1.2 * i, .78 + 1.2 * i, .10, .155, shade(STONE, 1.12 if i % 2 else 1.02)) for k in (-1, 1) for i in range(30)]
    b = Batch("AislePaving"); [b.box(-2.72 + .55 * i + (.27 if j % 2 else 0) - .1, .1 + .55 * j, -.02, .52, .52, .032 + rnd.uniform(0, .008), shade((0.44, 0.42, 0.40, 1), rnd.uniform(.84, 1.12))) for i in range(11) for j in range(78)]; b.done()
    # the drain by the corner
    bx("Gutter", 2.55, 2.95, -.5, 44, .006, .022, (0.24, 0.23, 0.23, 1)); bx("Drain_Frame", 1.85, 2.95, -.42, .32, -.02, .030, IRON); bx("Drain_Dark", 1.93, 2.87, -.34, .24, .02, .034, (0.05, 0.05, 0.05, 1)); [bx(f"Drain_Bar{i}", 1.96 + .115 * i, 2.02 + .115 * i, -.36, .26, .03, .045, IRON) for i in range(8)]
    # Doña Ofelia: three crates, a plank, the umbrella, a pyramid of mangoes, the knife
    ox, oy, g = -3.95, 2.0, .14; CR = [(0.56, 0.40, 0.24, 1), (0.26, 0.40, 0.48, 1), (0.60, 0.42, 0.26, 1)]
    [crate(f"OfeliaCrate{i}", ox, oy - .85 + .85 * i, g, CR[i], math.pi / 2, .52, .62, .62) for i in range(3)]; make_rot_box("OfeliaPlank", (ox, oy, g + .655), (.62, 2.7, .05), WOOD); umbrella("OfeliaUmbrella", ox - .35, oy + .1, g, 2.2, 1.7); M = [(0.86, 0.56, 0.20, 1), (0.80, 0.38, 0.22, 1), (0.62, 0.60, 0.26, 1), (0.88, 0.66, 0.26, 1)]; k = 0
    for lv in range(5):
        n = 6 - lv
        for i in range(n):
            for j in range(max(1, 4 - lv)): make_soft_box(f"Mango{k}", (ox + (j - (max(1, 4 - lv) - 1) / 2) * .115 - .02, oy + .30 + (i - (n - 1) / 2) * .135, g + .735 + .088 * lv), (.11, .135, .10), M[(k * 7 + lv) % 4], round=.48, yaw=rnd.uniform(-.4, .4)); k += 1
    make_rot_box("Knife_Blade", (ox + .02, oy - .72, g + .80), (.012, .045, .24), STEEL, pitch=.12); make_rot_box("Knife_Grip", (ox + .02, oy - .735, g + .96), (.022, .035, .12), WOOD_DK, pitch=.12); make_soft_box("Mango_Half", (ox + .02, oy - .70, g + .72), (.13, .10, .07), (0.92, 0.66, 0.22, 1), round=.45); [make_soft_box(f"Mango_Slice{i}", (ox + .1, oy - .95 + .07 * i, g + .69), (.10, .04, .02), (0.94, 0.70, 0.24, 1), round=.4) for i in range(4)]
    bucket("PeelBucket", ox - .75, oy - 1.0, g, (0.34, 0.46, 0.60, 1)); crate("OfeliaSeat", ox - 1.0, oy + .2, g, WOOD, .1, .5, .4, .42)
    b = Batch("Bags")                                         # plastic bags of onions and fish on a line by the next stall
    for i in range(6): x, y = -3.5, 4.75 + .42 * i; b.bush(x, y, 1.38, .15, .36, (0.80, 0.82, 0.82, .62), n=9); [b.bush(x + rnd.uniform(-.06, .06), y + rnd.uniform(-.06, .06), 1.40 + .07 * j, .045, .07, (0.70, 0.46, 0.28, 1) if i % 3 < 2 else (0.52, 0.60, 0.66, 1), n=7) for j in range(3)]; b.cone(x, y, 1.70, .02, .32, (0.80, 0.82, 0.82, 1), n=5, r1=.01)
    b.done(); rod("BagLine", (-3.5, 4.45, 2.04), (-3.5, 7.2, 2.04), .014, IRON)
    # Don Chepe's tin box, green, a hatch like a letterbox, the jar of lollipops on its counter
    kx, ky = 4.15, 1.35; bx("Kiosk", kx - .75, kx + .75, ky - .8, ky + .8, g, g + 2.15, KG); [bx(f"Kiosk_Edge{i}", x - .03, x + .03, y - .03, y + .03, g, g + 2.16, shade(KG, .7)) for i, (x, y) in enumerate(((kx - .75, ky - .8), (kx + .75, ky - .8), (kx - .75, ky + .8), (kx + .75, ky + .8)))]; loft("Kiosk_Roof", [[(x, ky - 1.0, z), (x, ky + 1.0, z), (x, ky + 1.0, z - .04), (x, ky - 1.0, z - .04)] for x, z in ((kx - 1.25, g + 2.12), (kx + .9, g + 2.38))], shade(KG, .8))
    [bx(f"Kiosk_Rib{i}", kx - .765, kx - .745, ky - .62 + .31 * i, ky - .60 + .31 * i, g + .05, g + 1.0, shade(KG, .75)) for i in range(5)]; bx("Kiosk_Hatch", kx - .77, kx - .74, ky - .24, ky + .24, g + 1.20, g + 1.38, (0.05, 0.05, 0.05, 1)); [bx(f"Kiosk_HatchFrame{i}", kx - .79, kx - .75, *q, shade(KG, 1.3)) for i, q in enumerate(((ky - .29, ky + .29, g + 1.38, g + 1.42), (ky - .29, ky - .24, g + 1.16, g + 1.42), (ky + .24, ky + .29, g + 1.16, g + 1.42)))]; bx("Kiosk_Counter", kx - 1.10, kx - .74, ky - .62, ky + .62, g + 1.06, g + 1.10, WOOD); [beam(f"Kiosk_Bracket{k:+d}", (kx - .76, ky + k * .5, g + .80), (kx - 1.04, ky + k * .5, g + 1.05), .03, .03, IRON) for k in (-1, 1)]
    make_lathe("LollyJar", (kx - .92, ky + .40, g + 1.10), [(0, 0), (.13, 0), (.15, .04), (.15, .24), (.10, .30), (.10, .33), (0, .33)], (0.72, 0.82, 0.84, .45), segments=20); make_cyl("LollyJar_Lid", (kx - .92, ky + .40, g + 1.45), .11, .04, (0.70, 0.26, 0.22, 1), segments=18); [(ball(f"Lolly{i}", kx - .92 + rnd.uniform(-.09, .09), ky + .40 + rnd.uniform(-.09, .09), g + 1.14 + .03 * (i % 7), .026, M[i % 4] if i % 3 else (0.76, 0.24, 0.34, 1))) for i in range(24)]; [make_box(f"Matches{i}", (kx - .92, ky - .45 + .10 * i, g + 1.125), (.12, .08, .05), ((0.70, 0.28, 0.22, 1), (0.86, 0.80, 0.66, 1), (0.28, 0.40, 0.58, 1))[i % 3]) for i in range(5)]
    # buckets one side, chairs the other
    BC = [(0.72, 0.24, 0.22, 1), (0.22, 0.42, 0.66, 1), (0.84, 0.68, 0.24, 1), (0.30, 0.56, 0.40, 1), (0.80, 0.46, 0.56, 1)]
    for i in range(9):
        for j in range(4 + (i * 3) % 4): bucket(f"SaleBucket{i}_{j}", -3.75 - .44 * (i % 3), 8.9 + .46 * (i // 3), g + .075 * j, BC[i % 5], .19, .30)
    for i in range(5): bucket(f"HangBucket{i}", -3.35, 8.75 + .42 * i, 1.75, BC[(i + 2) % 5], .16, .27)
    rod("BucketRail", (-3.35, 8.5, 2.09), (-3.35, 10.6, 2.09), .018, IRON); [rod(f"BucketRail_Post{i}", (-3.35, y, g), (-3.35, y, 2.3), .025, WOOD) for i, y in enumerate((8.5, 10.6))]; tarp("BucketTarp", (-3.1, 8.3, 2.35), (-3.1, 10.8, 2.35), (-6.2, 10.8, 2.8), (-6.2, 8.3, 2.8), BLU[0], .18)
    for i in range(6): cx, cy = 3.65 + .62 * (i % 2), 8.4 + .72 * (i // 2); c = ((0.84, 0.84, 0.82, 1), (0.22, 0.42, 0.66, 1), (0.72, 0.26, 0.24, 1))[i % 3]; [placed(lambda: (make_soft_box(f"PC{i}_{j}_Seat", (0, 0, .42), (.44, .43, .035), c, round=.3), make_soft_box(f"PC{i}_{j}_Back", (0, .21, .66), (.43, .035, .42), c, round=.25), [rod(f"PC{i}_{j}_Leg{q}", (a * .18, d * .17, .42), (a * .21, d * .20, 0), .018, c, 5) for q, (a, d) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))] if j == 0 else None), (cx, cy, g + .085 * j), -math.pi / 2) for j in range(1 if i == 0 else 5 + i % 4)]
    tarp("ChairTarp", (3.1, 7.8, 2.4), (3.1, 10.6, 2.4), (6.2, 10.6, 2.85), (6.2, 7.8, 2.85), BLU[1], .2); [rod(f"ChairTarp_Post{i}", (3.15, y, g), (3.15, y, 2.4), .025, WOOD) for i, y in enumerate((7.8, 10.6))]
    # the butcher's: hooks, tiled counter, the jar of pickled chilies
    by = 5.2; bx("Butcher_Counter", 3.35, 3.95, by - 1.3, by + 1.3, g, g + .95, (0.82, 0.82, 0.78, 1)); bx("Butcher_Top", 3.25, 4.05, by - 1.4, by + 1.4, g + .95, g + 1.0, (0.70, 0.68, 0.64, 1)); [bx(f"Butcher_Tile_Stock_{i}{j}", 3.335, 3.345, by - 1.28 + .32 * i, by - .98 + .32 * i, g + .03 + .3 * j, g + .31 + .3 * j, (0.88, 0.88, 0.85, 1) if (i + j) % 2 else (0.60, 0.72, 0.72, 1)) for i in range(8) for j in range(3)]; rod("Butcher_Rail", (3.6, by - 1.3, 2.3), (3.6, by + 1.3, 2.3), .022, STEEL); [rod(f"Butcher_Post{k:+d}", (3.6, by + k * 1.3, g), (3.6, by + k * 1.3, 2.6), .03, IRON) for k in (-1, 1)]
    for i in range(5): y = by - .95 + .48 * i; rod(f"Hook{i}", (3.6, y, 2.3), (3.6, y, 2.14), .008, STEEL); make_soft_box(f"Cut{i}", (3.6, y, 1.86 - .08 * (i % 2)), (.20, .17, .50 + .14 * (i % 2)), ((0.62, 0.22, 0.20, 1), (0.70, 0.34, 0.30, 1))[i % 2], round=.4)
    make_cyl("Butcher_Block", (3.75, by + .9, g + 1.06), .2, .12, WOOD, segments=18); make_lathe("ChiliJar", (3.75, by - .95, g + 1.0), [(0, 0), (.08, 0), (.085, .18), (.06, .22), (0, .22)], (0.60, 0.62, 0.36, 1), segments=16); make_box("Scale", (3.72, by, g + 1.12), (.26, .24, .24), (0.44, 0.52, 0.54, 1)); make_cyl("Scale_Pan", (3.72, by, g + 1.27), .17, .02, STEEL, segments=18); tarp("ButcherTarp", (3.05, by - 1.5, 2.55), (3.05, by + 1.5, 2.55), (6.2, by + 1.5, 2.95), (6.2, by - 1.5, 2.95), (0.60, 0.26, 0.24, 1), .15)
    # the rest of the aisle: stalls, tarps overhead, strings of bulbs, onions
    market_stall("StallBags", -4.4, 5.8, math.pi / 2, 2.6, 1.2, BLU[2], "fruit", seed=2)
    for i, y in enumerate((13.2, 16.8, 20.4, 24.0, 27.6, 31.2, 34.8)): market_stall(f"StallL{i}", -4.2, y, math.pi / 2, 3.0, 1.3, (BLU + [(0.62, 0.34, 0.26, 1)])[i % 4], "fruit" if i % 2 else "cloth", seed=i + 3); market_stall(f"StallR{i}", 4.2, y, -math.pi / 2, 3.0, 1.3, ([(0.30, 0.48, 0.42, 1)] + BLU)[i % 4], "cloth" if i % 2 else "fruit", seed=i + 13)
    for i, (y, z) in enumerate(((11.6, 3.6), (18.5, 3.9), (25, 3.6), (32, 3.9))): tarp(f"Over{i}", (-3.6, y, z), (3.6, y, z + .3), (3.6, y + 4.2, z + .1), (-3.6, y + 4.2, z + .4), (BLU[1], (0.66, 0.58, 0.44, 1), BLU[0], (0.58, 0.30, 0.28, 1))[i], .5); [rod(f"OverPole{i}{k:+d}", (k * 3.4, y, g), (k * 3.4, y, z + .3), .035, WOOD) for k in (-1, 1)]
    for i in range(5): bunting(f"Bulbs{i}", (-6.2, 2 + 7.5 * i, 3.9), (6.2, 5 + 7.5 * i, 3.9), .6, 10, i, bulbs=True, cols=[FLAME])
    # house fronts behind the stalls and across the street
    for i in range(6): f = 2 + (i * 2 + 1) % 3 % 2; [placed(lambda: house_front(f"Aisle{k:+d}{i}", 7.0, f + (k > 0 and i % 2), C[(i * 4 + (3 if k > 0 else 0)) % 9], [("shutter", 1.9, 2.4, SH[i % 3]), ("door" if i % 2 else "arch", 5.2, 1.1, WOOD)], seed=i + 40 * (k > 0), depth=8, roof="tile" if i % 2 else "flat"), (k * 8.2, 3.6 + 7.05 * i + (0 if k < 0 else 7.0), .14), -k * math.pi / 2) for k in (-1, 1)]
    for i in range(3): [placed(lambda: house_front(f"Street{k:+d}{i}", 7.0, 2 + i % 2, C[(i * 3 + k + 2) % 9], [("shutter", 1.9, 2.4, SH[(i + 1) % 3]), ("shutter", 5.0, 2.2, SH[i % 3])], seed=i + 60 + k, depth=8, roof="flat"), (16.3 + 7.05 * i if k > 0 else -23.3 - 7.05 * i, 3.6, .14), 0) for k in (-1, 1)]
    for i in range(9): placed(lambda: house_front(f"South{i}", 7.0, 2 + (i * 5) % 3 % 2, C[(i * 5 + 1) % 9], [("shop", 2.0, 2.5, SH[i % 3]) if i % 3 == 0 else ("shutter", 2.0, 2.4, SH[i % 3]), ("door", 5.4, 1.0, WOOD)], seed=i + 80, depth=7), (31 - 7.05 * i, -12.6, .14), math.pi)
    for i in range(8): make_tube(f"Wire{i}", catenary((-8.2, 1 + 5 * i, 6.2), (8.2, 3 + 5 * i, 6.6), .5, 8), .012, BLACK, segments=4)
    street_lamp("LampW", -8.4, .4, .14, 6.5, 1.5, yaw=-math.pi / 2); street_lamp("LampE", 9.4, .4, .14, 6.5, 1.5, yaw=-math.pi / 2); por_puesto("Van", 13.5, -2.4, -.004, math.pi / 2); car("Car", -15, -7.6, -.004, -math.pi / 2, (0.36, 0.42, 0.40, 1), old=True)
    # the stair and the hill toward La Costilla at the end of the aisle
    for i in range(34): bx(f"Stair{i}", -2.6, 2.6, 46 + .42 * i, 46.45 + .42 * i, .17 * i - .8, .17 * (i + 1), shade(STONE, .95 if i % 2 else 1.04))
    [bx(f"Stair_Side{k:+d}", *sorted((k * 2.6, k * 3.1)), 46, 60.5, -.5, 6.4, shade(STONE, .8)) for k in (-1, 1)] if False else None
    hill = lambda x, y: -.5 + 7.0 * st(47, 61, y) * (abs(x) < 70) + 78 * st(58, 210, y) * (.8 + .2 * math.sin(x * .03)) + 60 * st(62, 180, abs(x)) + 44 * st(-34, -150, y) + 110 * math.exp(-((x - 55) / 60) ** 2 - ((y - 270) / 70) ** 2)
    keep = lambda x, y: not (abs(x) < 4.4 and y < 64) and (y > 49 or y < -34 or abs(x) > 66); painted_ground("Hill", -210, 210, -190, 340, 7, lambda x, y: hill(x, y) - (.8 if abs(x) < 5 and y < 62 else 0), lambda x, y, z: (0.31, 0.41, 0.26, 1) if z > 1 else (0.42, 0.40, 0.36, 1), skirt=30); barrio("Barrio", hill, -160, 160, -150, 200, 1300, seed=3, size=(3.5, 6.5), keep=keep); green("Trees", hill, -200, 200, -180, 320, 620, seed=6, r=(2, 7), keep=keep)
    towers("Blocks", [(x, y, 0, 10, 10, h, shade(C[c], .9)) for x, y, h, c in ((-24, 20, 10, 2), (-24, 32, 13, 5), (-36, 26, 10, 7), (24, 20, 13, 1), (24, 32, 10, 4), (36, 26, 13, 8), (-48, 16, 10, 0), (48, 16, 10, 3), (-20, 44, 10, 6), (20, 44, 13, 0), (-24, -26, 10, 3), (0, -26, 13, 6), (22, -27, 10, 1), (-50, 34, 13, 4), (50, 34, 10, 6))], seed=5)
    highway("Costilla", [(70, 96, 37), (48, 102, 37), (26, 110, 38), (4, 120, 39), (-18, 134, 42)], 11, CONC, depth=1.7, piers=(0, 1, 2, 3), pier=(4, 1.9), base=hill)
    out("market_corner", gamma=.8)


if __name__ == "__main__": main()
