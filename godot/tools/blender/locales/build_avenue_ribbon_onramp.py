"""The avenue with no name, the foot of the on-ramp and the ribbon — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles; its avenue() is also the city that the roof
of TropiArepa looks out on (build_tropiarepa.py). Built from
  vol9_ch60 15–31 "Corner of the avenue, by the lamp post with the bent sign"; "Behind him the
     ribbon hung across the top of the on-ramp, red, stretched from rail to rail, and behind that
     the new road went up into the last of the light on its grey legs with nobody on it"
  vol9_ch61_ribbon 5–7 "at the top of the on-ramp where the new highway rose out of La Costilla on
     its fresh grey legs, with the names still gold on the pillars underneath it"; "a ribbon as
     wide as a bedsheet"
  vol9_ch60b (the comic) "THE PARADE IS A RIVER OF LIGHT COMING ROUND THE CATHEDRAL"; "THE STUMP
     OF THE MOTHER’S TREE IN ITS SQUARE OF MUD … SOMEBODY HAS PUT CANDLES ALL ROUND THE STUMP.
     HUNDREDS. AND FLOWERS. AND A LOLLIPOP"; "BESIDE THE STUMP, PARKED, ENGINE OFF, DOORS OPEN, AN
     OLD WHITE POR PUESTO VAN"
  vol9_ch59 6, 93 "the whole of the avenue with no name from the cathedral to the foot of the
     on-ramp"; "the minister climbing the steps of the on-ramp to the ribbon"
The avenue runs along x = 0 from the cathedral (y -118) to the foot of the ramp (y 22); the ramp
climbs north, the ribbon crosses it at y 56; La Costilla's old deck stands on its gold-lettered
pillars to the east. The painting hangs the ribbon between two free-standing pylons and shows the
road already bridging overhead; the text ties it from rail to rail at the top of the ramp.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe, make_prism
from _props.stage_kit_c9 import *

GOLD, RED, STONE = (0.80, 0.62, 0.24, 1), (0.72, 0.10, 0.12, 1), (0.60, 0.57, 0.53, 1); RW = 9.0
RAMP = [(0, 22, .02), (0, 28, .55), (0, 36, 1.9), (0, 46, 4.0), (0, 56, 6.0), (0, 62, 6.9), (1, 74, 8.2), (5, 90, 9.8), (13, 108, 11.6), (25, 128, 14), (40, 148, 17), (58, 168, 20.5), (78, 188, 25)]
def st(a, b, v): t = max(0.0, min(1.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def hill(x, y):
    d = math.hypot(max(0, abs(x) - 62), max(0, y - 92, -140 - y)); return -.4 + 74 * st(0, 130, d) * (.75 + .25 * math.sin(x * .023 + 2)) + 96 * math.exp(-((x - 60) / 105) ** 2 - ((y - 310) / 95) ** 2) + 48 * math.exp(-((x - 88) / 40) ** 2 - ((y - 320) / 60) ** 2) + 3 * math.sin(x * .06) * math.sin(y * .05) * st(0, 30, d)


def names(name, x, y, z, w, n, yaw, seed=0, step=.42):
    """rows of gold brush strokes, a list of names nobody can read"""
    rnd = random.Random(seed)
    def go():
        for i in range(n):
            u = -w / 2
            while u < w / 2 - .25: q = rnd.uniform(.22, .62); q = min(q, w / 2 - u); make_box(f"{name}_Stock_{i}_{int(u * 100)}", (u + q / 2, -.012, -step * i), (q, .016, step * .42), shade(GOLD, rnd.uniform(.8, 1.15))); u += q + .14
    placed(go, (x, y, z), yaw)


def avenue(gap=(-45, -8), near=(-52, 24)):
    """the whole avenue. gap: the stretch of its west side left to the caller"""
    SIGNS["names"] = 0; rnd = random.Random(3); C = [shade(q, 1.0) for q in BARRIO]; SH = [(0.28, 0.36, 0.38, 1), (0.36, 0.33, 0.31, 1), (0.30, 0.32, 0.42, 1), (0.38, 0.28, 0.26, 1)]
    bx("Road", -7, 7, -112, 22, -.4, 0, (0.31, 0.31, 0.33, 1)); bx("CrossRoad_W", -70, -7, 6, 16, -.4, -.004, (0.32, 0.32, 0.34, 1)); bx("CrossRoad_E", 7, 70, 6, 16, -.4, -.004, (0.32, 0.32, 0.34, 1)); [bx(f"SlipRoad{k:+d}", *sorted((k * 4.6, k * 11)), 22, 96, -.4, -.004, (0.33, 0.33, 0.34, 1)) for k in (-1, 1)]
    [bx(f"Dash_Stock_{i}", -.08, .08, -108 + 7 * i, -105 + 7 * i, 0, .012, (0.80, 0.77, 0.66, 1), chamfer=0) for i in range(18)]; [bx(f"Zebra_Stock_{i}", -6.4 + 1.15 * i, -5.8 + 1.15 * i, 1.6, 4.6, 0, .012, (0.78, 0.77, 0.72, 1), chamfer=0) for i in range(12)]
    for k in (-1, 1): bx(f"Walk{k:+d}", *sorted((k * 7, k * 10.7)), -112, 5.6, -.4, .16, STONE); bx(f"WalkN{k:+d}", *sorted((k * 11, k * 13.6)), 22, 96, -.4, .16, STONE); [bx(f"WalkJoint{k:+d}_Stock_{i}", *sorted((k * 7.02, k * 10.7)), -60 + 2 * i, -59.97 + 2 * i, .16, .166, shade(STONE, .7), chamfer=0) for i in range(33)]
    painted_ground("Land", -230, 230, -210, 380, 9, lambda x, y: hill(x, y), lambda x, y, z: (0.30, 0.40, 0.26, 1) if z > 1.5 else (0.42, 0.40, 0.36, 1), skirt=30)
    # house fronts by the ramp, plain blocks farther off; the cathedral closes the south
    def side(k, ys, sd):
        for i, y in enumerate(ys):
            if k < 0 and gap[0] - 7 < y < gap[1]: continue
            f = 2 + (i * 5 + sd) % 3 % 2 + (i % 4 == 1); g = [("shop", 2.0, 2.6, SH[i % 4]), ("door", 5.6, 1.0, WOOD)] if i % 3 == 1 else [("shutter", 1.9, 2.3, SH[i % 4]), ("shutter", 5.1, 2.3, SH[(i + 1) % 4])]
            placed(lambda: house_front(f"House{k:+d}_{i}", 7.0, f, C[(i * 4 + sd) % 9], g, seed=i * 2 + sd, depth=8, roof="flat" if i % 2 else "tile", balcony=i % 3 != 2), (k * 10.7, y + (0 if k < 0 else 7.0), .16), -k * math.pi / 2)
    side(-1, [-1.4 - 7.05 * i for i in range(8)], 3); side(1, [-1.4 - 7.05 * i for i in range(8)], 5)
    blocks = []
    for k in (-1, 1):
        y = -111
        while y < -52: d = rnd.uniform(7, 11); blocks.append((k * 15.7, y + d / 2, 0, 10, d - .1, rnd.choice((7, 10, 10, 13)), shade(rnd.choice(C), .9))); y += d
    for _ in range(170):
        x, y = rnd.uniform(-68, 68), rnd.uniform(-135, 98); w, d = rnd.uniform(7, 12), rnd.uniform(7, 12)
        if abs(x) < 26 + w / 2 or abs(y - 11) < 6 + d / 2 or (x < 0 and gap[0] - 6 < y < gap[1] + 6 and x > -34) or (12 < x < 46 and y > -30) or (x > 6 and y > 70): continue
        if any(abs(x - a) < (w + p) / 2 + .6 and abs(y - b_) < (d + q) / 2 + .6 for a, b_, _, p, q, _, _ in blocks): continue
        blocks.append((x, y, 0, w, d, rnd.choice((7, 7, 10, 10, 13)), shade(rnd.choice(C), .9)))
    towers("Blocks", blocks, seed=4, lit=.12); cathedral("Cathedral", 0, -119, 0, math.pi)
    keep = lambda x, y: hill(x, y) > 1.0 and math.hypot(x - 55, y - 165) > 0 and min(math.hypot(x - p[0], y - p[1]) for p in RAMP) > 13; barrio("Barrio", hill, -170, 170, -190, 230, 1500, seed=8, size=(3.6, 7), keep=keep, tall=.10); green("Green", hill, -215, 215, -200, 360, 800, seed=4, r=(2.5, 8), keep=keep)
    # the on-ramp and the new road on its grey legs
    highway("Ramp", RAMP, RW, CONC_NEW, depth=.5, para=.86, rail=True); highway("NewRoadBox", RAMP[4:], RW - 1.2, CONC_NEW, depth=1.7, para=0, piers=(1, 2, 3, 4, 5, 6, 7), pier=(3.4, 1.8), base=hill); loft("Ramp_Fill", [[(-4.2, y, -1), (4.2, y, -1), (4.2, y, z - .3), (-4.2, y, z - .3)] for _, y, z in RAMP[1:4]] + [[(-4.2, 52, -1), (4.2, 52, -1), (4.2, 52, 4.8), (-4.2, 52, 4.8)]], shade(CONC_NEW, .94))
    for i, y in enumerate((26, 33, 40, 47)): bx(f"Ramp_Dash_Stock_{i}", -.08, .08, y, y + .02, 0, .01, WHITE, chamfer=0)
    for i in range(26): z = .23 * (i + 1); bx(f"RampStair{i}", -6.6, -4.75, 46.6 + .30 * i - 3.0, 46.6 + .30 * i - 2.68, max(-.1, z - .5), z, CONC_NEW)
    [rod(f"RampStair_Rail{i}", (-6.5, 43.8, .3 + q), (-6.5, 51.3, 6.0 + q), .025, STEEL) for i, q in enumerate((.55, .95))]; [rod(f"RampStair_Post{i}", (-6.5, 43.8 + 1.5 * i, .2 + 1.15 * i), (-6.5, 43.8 + 1.5 * i, 1.25 + 1.15 * i), .02, STEEL) for i in range(6)]; [rod(f"RampStair_Leg{i}", (-5.7, y, -.1), (-5.7, y, z), .09, CONC) for i, (y, z) in enumerate(((48, 3.1), (51, 5.4)))]
    for k in (-1, 1): [street_lamp(f"RampLamp{k:+d}{i}", k * (RW / 2 - .1), y, z, 7.5, 1.8, yaw=0 if k < 0 else math.pi) for i, (y, z) in enumerate(((40, 3.0), (66, 7.4)))]
    # the ribbon, as wide as a bedsheet, from rail to rail, tied in a bow in the middle
    w = 1.5; rows = []
    for i in range(25): f = i / 24; x = -4.4 + 8.8 * f; s = 1 - .34 * math.exp(-((f - .5) / .08) ** 2) * 1.5; m = 7.65 - .30 * 4 * f * (1 - f) + .03 * math.sin(i * 2.1); y = 56 + .05 * math.sin(i * 1.7); rows.append([(x, y - .02, m - w / 2 * s), (x, y + .02, m - w / 2 * s), (x, y + .02 + .06 * math.sin(i), m), (x, y + .02, m + w / 2 * s), (x, y - .02, m + w / 2 * s), (x, y - .05 + .06 * math.sin(i), m)])
    loft("Ribbon", rows, RED); [rod(f"RibbonPost{k:+d}", (k * 4.42, 56, 6.0), (k * 4.42, 56, 8.6), .05, STEEL, 8) for k in (-1, 1)]; [make_rot_box(f"Ribbon_Bow{k:+d}", (k * .55, 55.88, 7.42), (1.05, .16, .70), shade(RED, 1.15), roll=k * -.2) for k in (-1, 1)]; make_soft_box("Ribbon_Knot", (0, 55.86, 7.35), (.30, .28, .36), shade(RED, 1.2), round=.4); [make_rot_box(f"Ribbon_Tail{k:+d}", (k * .28, 55.88, 6.75), (.30, .03, 1.0), shade(RED, 1.05), roll=k * -.22) for k in (-1, 1)]
    # La Costilla: the old deck on its gold-named pillars, and its broken end over the avenue's east side
    Z = 13.0; P = [(23, 34 + 6 * i, Z) for i in range(7)] + [(24, 82, Z), (28, 96, Z + .2), (36, 112, Z + 1.5), (50, 130, Z + 6)]; highway("Costilla", [(23, 27, Z)] + P, 11.5, shade(CONC, .86), depth=1.7, para=.86, rail=True)
    for i, y in enumerate((33, 45, 57, 69, 81)): make_soft_box(f"Pillar{i}", (23, y, (Z - 1.8) / 2 - .2), (4.2, 1.9, Z - 1.4), shade(CONC, .84), round=.15); make_rot_box(f"PillarCap{i}", (23, y, Z - 2.05), (7.6, 2.2, .8), shade(CONC, .88)); names(f"GoldS{i}", 23, y - .98, 6.6, 3.2, 12, 0, seed=i); names(f"GoldW{i}", 20.88, y, 6.6, 1.3, 12, -math.pi / 2, seed=i + 9)
    for i in range(13): make_rot_box(f"BrokenEdge{i}", (17.6 + 10.8 * i / 12, 26.6 - rnd.uniform(0, .5), Z - .3 - rnd.uniform(0, .2)), (.95, rnd.uniform(.8, 1.9), .5), shade(CONC, rnd.uniform(.7, .9)), yaw=rnd.uniform(-.3, .3), roll=rnd.uniform(-.1, .1))
    rebar("Rebar", 17.8, 28.2, 26.4, Z - .5, Z - .1, n=24, seed=2, d=(0, -1)); bx("CostillaSlab", 16.4, 30, 24, 96, -.4, .06, (0.50, 0.47, 0.42, 1))
    # the Mother's Tree: her stump in its square of mud at the foot of the ramp, candles, flowers
    X, Y = 13.0, 19.6; bx("Mud", X - 3.2, X + 3.2, Y - 2.6, Y + 2.6, -.3, .20, (0.30, 0.22, 0.16, 1)); [bx(f"MudKerb{i}", *q, -.3, .30, STONE) for i, q in enumerate(((X - 3.5, X + 3.5, Y - 2.9, Y - 2.6), (X - 3.5, X + 3.5, Y + 2.6, Y + 2.9), (X - 3.5, X - 3.2, Y - 2.6, Y + 2.6), (X + 3.2, X + 3.5, Y - 2.6, Y + 2.6)))]
    BK = (0.40, 0.33, 0.27, 1); loft("Stump", [[(X + math.cos(t) * r * (1 + .10 * math.sin(3 * t) + .06 * math.sin(7 * t)), Y + math.sin(t) * r * (1 + .08 * math.sin(4 * t + 1)), z + (.12 * math.sin(2 * t) if z > .9 else 0)) for t in [math.tau * k / 24 for k in range(24)]] for z, r in ((.1, 1.75), (.35, 1.45), (.7, 1.25), (1.05, 1.2))], BK); make_cyl("Stump_Cut", (X, Y, 1.05), 1.02, .10, (0.72, 0.56, 0.38, 1), segments=24); [make_cyl(f"Stump_Ring{i}", (X, Y, 1.10 + .004 * i), .85 - .2 * i, .01, shade((0.72, 0.56, 0.38, 1), .86 if i % 2 == 0 else 1.0), segments=22) for i in range(4)]
    for i in range(9): t = i * .7 + .2; make_tube(f"Root{i}", [(X + math.cos(t) * 1.2, Y + math.sin(t) * 1.2, .45), (X + math.cos(t) * 1.9, Y + math.sin(t) * 1.8, .26), (X + math.cos(t + .15) * 2.7, Y + math.sin(t + .15) * 2.3, .16)], .16, BK, segments=8)
    b = Batch("Candles"); f = Batch("Flowers")
    for i in range(300):
        t = rnd.random() * math.tau; r = 1.55 + 1.5 * rnd.random() ** .8; x, y = X + math.cos(t) * r, Y + math.sin(t) * r * .82
        if abs(x - X) > 3.1 or abs(y - Y) > 2.5: continue
        h = rnd.uniform(.08, .26)
        if i % 5 < 4: b.cone(x, y, .2, .028, h, WAX if i % 6 else (0.70, 0.24, 0.20, 1), n=7, r1=.026); b.cone(x, y, .2 + h, .013, .05, FLAME, n=5)
        else: [f.bush(x + rnd.uniform(-.12, .12), y + rnd.uniform(-.12, .12), .22 + .05 * j, .07, .09, ((0.82, 0.46, 0.54, 1), (0.90, 0.78, 0.36, 1), (0.88, 0.84, 0.80, 1), (0.70, 0.24, 0.30, 1))[(i + j) % 4], n=6) for j in range(5)]
    for i in range(26): t = i * 2.399; r = .9 * math.sqrt((i + .5) / 26); b.cone(X + math.cos(t) * r, Y + math.sin(t) * r, 1.12, .028, .10 + .04 * (i % 4), WAX, n=7, r1=.026); b.cone(X + math.cos(t) * r, Y + math.sin(t) * r, 1.22 + .04 * (i % 4), .013, .05, FLAME, n=5)
    b.done(); f.done(); por_puesto("Van", 18.6, 18.6, 0, math.pi / 2 - .1)
    # lamp posts, the bent sign on the corner, carnival lamps over the avenue, wires
    for i in range(9):
        for k in (-1, 1):
            y = 3.6 - 13.5 * i
            if i == 0 or (k < 0 and gap[1] - gap[0] > 20 and -40 < y < -20): continue
            street_lamp(f"Lamp{k:+d}{i}", k * 7.7, y, .16, 7.2, 1.7, yaw=0 if k < 0 else math.pi)
    street_lamp("CornerLamp", -7.8, 2.6, .16, 7.2, 1.7, yaw=0); street_lamp("CornerLampE", 7.8, 4.4, .16, 7.2, 1.7, yaw=math.pi)
    make_rot_box("BentSign", (-7.35, 2.42, 2.75), (.62, .02, .62), (0.22, 0.34, 0.52, 1), yaw=.25, roll=.55, pitch=.22); make_rot_box("BentSign_Arrow", (-7.36, 2.40, 2.75), (.40, .025, .08), WHITE, yaw=.25, roll=-.2, pitch=.22); make_tube("BentSign_Arm", [(-7.75, 2.6, 3.05), (-7.5, 2.52, 2.98), (-7.35, 2.45, 2.76)], .022, STEEL, segments=6)
    for i in range(8): y = -4 - 13.5 * i; bunting(f"Lamps{i}", (-10.6, y, 6.6), (10.6, y + 3, 6.6), 1.0, 18, i, bulbs=True)
    bunting("LampsRamp-", (-4.4, 27, 2.2), (-4.4, 50, 6.6), .5, 20, 1, bulbs=True); bunting("LampsRamp+", (4.4, 27, 2.2), (4.4, 50, 6.6), .5, 20, 2, bulbs=True)


def main():
    clear_scene(); avenue(gap=(-1, 0)); car("CarA", -5.2, -22, 0, 0, (0.40, 0.30, 0.28, 1), old=True); city_bus("Bus", 5.0, -46, 0, math.pi); car("CarB", 5.3, -14, 0, math.pi, (0.34, 0.40, 0.46, 1))
    for i, (x, y) in enumerate(((-10.0, -9), (10.0, -17))): crate(f"Crate{i}", x, y, .16, WOOD, .2)
    out("avenue_ribbon_onramp", gamma=.8)


if __name__ == "__main__": main()
