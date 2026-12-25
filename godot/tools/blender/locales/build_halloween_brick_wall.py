"""The red brick wall on the lit highway, Halloween — vol 3 ch 15, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch12_uncle_nick.json:
  node 26 "Halloween night … We were walking to an exclusive neighborhood along a
          well-lit highway. A red brick wall kept us out along the perimeter."
  node 27 "First they threw a bottle at us from their car. When they missed, they
          stopped fifteen yards in front of us and got out."
  node 40 "Jacob got a hold of Nick and threw him head first against the red brick
          wall."
The look follows the painting (vol3_brick_wall_halloween_night.jpg): pavement, strip
of grass, four lanes, piers in the wall, big houses behind it. The boys are not
built; their car stands stopped, its doors open, fifteen yards (13.7 m) up the kerb
from where the bottle broke, at (0, 0).

The road runs north (+y). The wall's face is x 2.6, its piers every 6 m, 2.75 high;
pavement x -.6..2.0, planting to the wall, grass x -2.4..-.6, kerb -2.55; the road
x -17..-2.7. The exclusive neighbourhood is east of the wall, its gate at y 44.
NEXT (draft 2): headlights as lights, passing.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

BRICK, MORTAR, STONE, WALK, ROAD, GRASS = (0.46, 0.17, 0.12, 1), (0.34, 0.20, 0.17, 1), (0.60, 0.54, 0.46, 1), (0.52, 0.48, 0.43, 1), (0.22, 0.22, 0.23, 1), (0.22, 0.24, 0.13, 1)
YA, YB, WX = -44, 92, 2.6


def brick_wall():
    rnd = random.Random(5)
    for a, b in ((YA, 40.4), (48.4, YB)):
        bx(f"Wall_Core_{a}", WX + .03, WX + .33, a, b, -.2, 2.35, MORTAR); bx(f"Wall_Foot_{a}", WX - .05, WX + .40, a, b, -.2, .28, shade(BRICK, .8)); bx(f"Wall_Cope_{a}", WX - .09, WX + .44, a, b, 2.35, 2.50, shade(BRICK, .92)); bx(f"Wall_CopeTop_{a}", WX - .02, WX + .38, a, b, 2.50, 2.57, STONE)
    w = Batch("Wall_Bricks"); y = -14.0                      # the courses, brick by brick where he hits it, courses only farther off
    for r in range(27):
        z = .30 + .0755 * r; y = -13.0 + (.11 if r % 2 else 0)
        while y < 20: w.box(WX + .022, y + .105, z, .05, .205, .066, shade(BRICK, rnd.uniform(.72, 1.28)), 0); y += .216
        for a, b in ((YA, -13.0), (20, 40.4), (48.4, YB)): w.box(WX + .022, (a + b) / 2, z, .045, b - a, .066, shade(BRICK, .92 + .10 * (r % 3)))
    w.done()
    ys = [YA + 1 + 6 * i for i in range(23)]
    for i, y in enumerate(ys):
        if 40.4 < y < 48.4: continue
        bx(f"Pier_{i}", WX - .16, WX + .50, y - .33, y + .33, -.2, 2.72, shade(BRICK, .96)); bx(f"Pier_{i}_Cap", WX - .25, WX + .59, y - .42, y + .42, 2.72, 2.82, STONE); bx(f"Pier_{i}_Cap2", WX - .17, WX + .51, y - .34, y + .34, 2.82, 2.90, STONE); bx(f"Pier_{i}_Foot", WX - .22, WX + .56, y - .39, y + .39, -.2, .30, shade(BRICK, .8)); [bx(f"Pier_{i}_Joint_Stock_{k}", WX - .165, WX + .505, y - .335, y + .335, .36 + .151 * k, .368 + .151 * k, MORTAR) for k in range(16)]
    for y in (40.4, 48.4):                                   # the way in, shut to them
        bx(f"Gate_Pier_{y}", WX - .3, WX + .7, y - .5, y + .5, -.2, 3.4, BRICK); bx(f"Gate_Cap_{y}", WX - .42, WX + .82, y - .62, y + .62, 3.4, 3.55, STONE); ball(f"Gate_Lamp_{y}", WX + .2, y, 3.82, .24, (1.0, .84, .52, 1))
    for i in range(38): y = 40.95 + .188 * i; rod(f"Gate_Bar_Stock_{i}", (WX + .2, y, .1), (WX + .2, y, 2.4 + .7 * math.sin((y - 40.9) / 7.0 * math.pi)), .014, BLACK, 5)
    for z in (.25, 1.3, 2.3): rod(f"Gate_Rail_{z}", (WX + .2, 40.9, z), (WX + .2, 47.9, z), .022, BLACK)


def ground_():
    bx("Road", -17.2, -2.7, -70, 150, -.4, 0, ROAD); bx("Land_W", -90, -17.2, -70, 150, -.4, .10, GRASS); bx("Land_E", 2.0, 90, -70, 150, -.4, .06, GRASS)
    bx("Kerb", -2.7, -2.45, -70, 150, -.3, .16, STONE); bx("Verge", -2.45, -.6, -70, 150, -.3, .15, GRASS); bx("Walk", -.6, 2.0, -70, 150, -.3, .165, WALK); bx("Bed", 2.0, WX + .1, -70, 150, -.3, .13, (0.20, 0.15, 0.11, 1)); bx("Kerb_W", -17.45, -17.2, -70, 150, -.3, .16, STONE); bx("Walk_W", -19.6, -17.45, -70, 150, -.3, .15, WALK)
    [bx(f"Walk_Joint_Stock_{i}", -.6, 2.0, -40 + 1.52 * i - .012, -40 + 1.52 * i + .012, .165, .168, shade(WALK, .6)) for i in range(86)]
    for i in range(26): [bx(f"Lane_Stock_{i}_{k}", x - .06, x + .06, -40 + 6 * i, -37 + 6 * i, 0, .006, (0.74, 0.74, 0.70, 1)) for k, x in enumerate((-6.3, -13.6))]
    for x in (-9.8, -10.15): bx(f"Centre_{x}", x - .06, x + .06, -70, 150, 0, .006, (0.78, 0.62, 0.22, 1))
    rnd = random.Random(8); g = Batch("Verge_Grass"); [g.cone(rnd.uniform(-2.35, -.7), rnd.uniform(-16, 26), .14, .035, rnd.uniform(.06, .15), shade(GRASS, rnd.uniform(.8, 1.7)), 4, yaw=rnd.uniform(0, 3)) for _ in range(1500)]; g.done()
    lv = Batch("Walk_Leaves"); [lv.box(rnd.uniform(-2.6, 2.4), rnd.uniform(-16, 26), .167, rnd.uniform(.07, .13), .07, .012, shade((0.46, 0.28, 0.12, 1), rnd.uniform(.6, 1.3)), yaw=rnd.uniform(0, 3)) for _ in range(260)]; lv.done()
    for i in range(48):                                      # the planting at the wall's foot
        y = -20 + 1.35 * i + .3 * math.sin(i * 3.1)
        if 40 < y < 49 or -1.4 < y < 1.6: continue           # trodden flat where the boys end up
        bush(f"Bed_{i}", 2.28 + .06 * math.sin(i), y, .42 + .14 * math.sin(i * 1.7), .55 + .28 * abs(math.sin(i * 2.3)), z=.10, col=shade((0.17, 0.22, 0.12, 1), .85 + .4 * abs(math.sin(i * 1.3))), seed=i)


def bottle_and_car():
    """the bottle broke on the pavement at (0, 0); their car stopped fifteen yards on"""
    G = (0.36, 0.17, 0.07, 1); z = .17; make_cyl("Bottle_Body", (.12, .05, z + .036), .036, .15, G, axis="X", segments=12); make_rot_box("Bottle_Neck", (.27, .06, z + .03), (.12, .03, .03), G, yaw=.05)
    for i in range(22): a = i * 2.399; r = .10 + .075 * i ** .9 * .5; make_rot_box(f"Glass_Shard_{i}", (.1 + math.cos(a) * r, .05 + math.sin(a) * r, z + .008), (.05, .025, .012), shade(G, 1.0 + .5 * (i % 3)), yaw=a)
    loft("Bottle_Spill", [[(.35 + math.cos(t) * .42 * (1 + .25 * math.sin(3 * t)), .0 + math.sin(t) * .22, zz) for t in [math.tau * k / 16 for k in range(16)]] for zz in (.165, .170)], shade(WALK, .55))
    car("TheirCar", -3.75, 15.9, 0, 0.0, (0.52, 0.54, 0.58, 1)); C = (0.52, 0.54, 0.58, 1)
    for nm, y, a in (("FrontR", 16.3, .95), ("RearR", 15.35, .8)):       # doors left standing open on the kerb side
        c, s = math.cos(a), math.sin(a); make_rot_box(f"TheirCar_Door{nm}", (-2.88 + s * .44, y - c * .44 + .35, .66), (.07, .90, .62), C, yaw=a); make_rot_box(f"TheirCar_Door{nm}_Frame", (-2.90 + s * .44, y - c * .44 + .35, 1.13), (.05, .80, .34), GLASS_DK, yaw=a)
    for i, (x, y, w, c) in enumerate(((-7.9, 33, 0, (0.50, 0.12, 0.10, 1)), (-4.5, 47, 0, (0.24, 0.26, 0.30, 1)), (-11.9, 24, math.pi, (0.64, 0.62, 0.58, 1)), (-15.2, 40, math.pi, (0.20, 0.26, 0.34, 1)), (-12.0, 58, math.pi, (0.40, 0.40, 0.42, 1)), (-15.3, -9, math.pi, (0.34, 0.20, 0.16, 1)), (-7.8, -24, 0, (0.58, 0.56, 0.50, 1)))): car(f"Traffic_{i}", x, y, 0, w, c)


def house(k, x, y, w, d, h, col):
    """one of the big houses behind the wall: two storeys, hipped roof, lit windows on the west face"""
    p = f"House_{k}"; bx(p, x - d / 2, x + d / 2, y - w / 2, y + w / 2, 0, h, col); loft(f"{p}_Roof", [[(x - d / 2 - .6, y - w / 2 - .6, h), (x + d / 2 + .6, y - w / 2 - .6, h), (x + d / 2 + .6, y + w / 2 + .6, h), (x - d / 2 - .6, y + w / 2 + .6, h)], [(x - .3, y - w / 2 + d * .4, h + d * .38), (x + .3, y - w / 2 + d * .4, h + d * .38), (x + .3, y + w / 2 - d * .4, h + d * .38), (x - .3, y + w / 2 - d * .4, h + d * .38)]], (0.22, 0.17, 0.15, 1)); f = x - d / 2
    for j in range(int(w / 2.6)):
        yy = y - w / 2 + 1.5 + 2.6 * j
        for z in (.9, 4.0): bx(f"{p}_Win_{j}{z}", f - .06, f + .02, yy - .55, yy + .55, z, z + 1.7, (1.0, .78, .42, 1) if (j * 3 + int(z) + k) % 3 else (0.16, 0.17, 0.20, 1)); bx(f"{p}_Mun_{j}{z}", f - .09, f, yy - .03, yy + .03, z, z + 1.7, STONE); bx(f"{p}_WSill_{j}{z}", f - .16, f, yy - .7, yy + .7, z - .12, z, STONE); [bx(f"{p}_Shut_{j}{z}{q:+d}", f - .07, f, yy + q * .8 - .22, yy + q * .8 + .22, z, z + 1.7, shade(col, .45)) for q in (-1, 1)]
    bx(f"{p}_Chimney", x + 1, x + 2, y + w * .25, y + w * .25 + 1, h, h + d * .38 + 1.3, BRICK); [make_cyl(f"{p}_Porch_{q}", (f - 1.4, y + q * 1.3, 1.5), .16, 3.0, STONE, segments=10) for q in (-1, 1)]; bx(f"{p}_PorchTop", f - 1.7, f, y - 1.8, y + 1.8, 3.0, 3.4, STONE)


def main():
    clear_scene(); ground_(); brick_wall(); bottle_and_car()
    for i, (x, y, w, h) in enumerate(((17, -22, 15, 6.6), (15.5, 4, 17, 7.0), (18, 27, 14, 6.6), (22, 62, 18, 7.2), (17, 84, 15, 6.6))): house(i, x, y, w, 10, h, ((0.66, 0.58, 0.46, 1), (0.60, 0.56, 0.50, 1), (0.54, 0.40, 0.32, 1))[i % 3])
    for i, (x, y, h) in enumerate(((5.0, -14, 9), (5.4, -5.5, 7.5), (5.2, 9, 8.5), (6.0, 19, 10), (5.2, 33, 8), (6, 55, 9), (5.5, 70, 10), (8, -30, 10))): tree(f"Garden_Tree_{i}", x, y, h, h * .30, col=(0.17, 0.21, 0.13, 1), seed=i)
    for i, y in enumerate((-1.2, 1.5, 4.2, 13.2, 23.8, 26, 38)): make_taper_cyl(f"Cypress_{i}_Low", (4.4, y, 1.4), .30, .62, 2.8, (0.13, 0.18, 0.12, 1), segments=9); make_taper_cyl(f"Cypress_{i}_High", (4.4, y, 4.7), .62, .05, 3.8, (0.13, 0.18, 0.12, 1), segments=9)
    for i, y in enumerate((-31, -9.2, 20.6, 42.5, 64, 85, 106)): street_lamp(f"Lamp_{i}", -2.0, y, .15, 8.4, 2.4, yaw=math.pi, col=(0.42, 0.42, 0.40, 1)); street_lamp(f"LampW_{i}", -18.0, y + 10.7, .15, 8.4, 2.4, yaw=0.0, col=(0.42, 0.42, 0.40, 1))
    for i, (x, y, h) in enumerate(((-21, 20, 13), (-23, 36, 15), (-21.5, 58, 14), (-24, -14, 13), (-22, 82, 15))): palm(f"Palm_{i}", x, y, .1, h, seed=i)
    for i in range(14): y = -34 + 9.5 * i; tree(f"WestTree_{i}", -26 - 3 * (i % 3), y, 8 + i % 3, 3.4, col=(0.14, 0.18, 0.11, 1), seed=i + 30)
    for i in range(5): bx(f"WestWall_{i}", -31, -30.7, -40 + 26 * i, -16 + 26 * i, 0, 1.9, STONE)
    skyline("City_N", -40, 40, 160, 176, seed=9, hmin=6, hmax=26, col=(0.24, 0.24, 0.30, 1), z=0, step=8, lit=(0.95, 0.80, 0.50, 1))
    out("halloween_brick_wall", gamma=.6)


if __name__ == "__main__": main()
