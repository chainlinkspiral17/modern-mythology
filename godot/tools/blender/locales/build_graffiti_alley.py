"""The alleyway whose wall paints itself — vol 4, "video tests", short scene 2, draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from vol4_video_tests.json:
  node 18 "The Young Woman is walking through an alleyway, graffiti being written on the
          walls all ghostly behind her."
  node 19 "She stops to turn and look at it. She follows the art as it sweeps past her,
          gets to one end of the wall, and then comes back, a different color painting
          on top of the rest."
  node 20 "the wall goes back and forth, filled with color. She puts her hand up to the
          wall and slips in."
  node 22 "The paint keeps coming, color laid over color, until the wall is mostly black
          and still wet."
The look follows vol4_graffiti_alley.jpg: wet slabs with standing water, the painted
brick wall on the right going black at the near end, dumpsters, poles and wires, a low
sunset at the far end.

The alley runs north (+y), x -2.6..2.6. The painted wall is the east side, y -8..26, 6.4
high: coloured ribbons in the north, black at the south end. The west side is back doors,
bins, a fire stair. South it opens on a street; north it goes on to a tree and houses.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

BR, BRW, CONC = (0.44, 0.27, 0.21, 1), (0.40, 0.30, 0.26, 1), (0.34, 0.34, 0.36, 1)
RIB = [((0.30, 0.72, 0.78, 1), 3.6, 1.3, .30, 0), ((0.92, 0.52, 0.24, 1), 2.7, 1.1, .42, 1.6), ((0.80, 0.40, 0.70, 1), 3.9, 1.5, .26, 3.1), ((0.44, 0.60, 0.90, 1), 1.7, .8, .36, 4.4), ((0.88, 0.40, 0.34, 1), 2.2, 1.2, .55, .7), ((0.60, 0.42, 0.86, 1), 1.1, .7, .33, 2.4), ((0.52, 0.78, 0.44, 1), 3.1, 1.0, .48, 5.0)]
def wallcol(y, z):
    k = .92 + .10 * math.sin(z * 43) * math.sin(y * 9.7); c = shade(BR, k); dark = max(0, min(1, (6.5 - y) / 9 + .35 * math.sin(y * 1.3 + z * .8)))
    if z > 5.3 + .3 * math.sin(y * .8): return c
    for col, z0, a, f, p in RIB:
        d = abs(z - z0 - a * math.sin(y * f + p) - .35 * a * math.sin(y * f * 2.7 + p * 2)); drip = z < z0 + a * math.sin(y * f + p) and math.sin(y * 17 + p * 5) > .80 and z > z0 - 1.7
        if d < .30 or drip: c = shade(col, .8 + .2 * math.cos(d * 9))
    if dark > .45 and (math.sin(y * 2.9 + z * 1.7) + math.sin(z * 3.1 - y * 1.3) > -1.35 + 1.5 * (1 - dark)): c = (0.05, 0.05, 0.07, 1) if math.sin(y * 13) < .92 else (0.12, 0.13, 0.18, 1)
    return c
def bricks(n, side, at, y0, y1, z0, z1, col, step=.30):
    b = Batch(n); s = 1 if side == "W" else -1; z = z0
    while z < z1: b.box(at + s * .004, (y0 + y1) / 2, z, .012, y1 - y0, .018, shade(col, 1.18)); z += step
    b.done()
def main():
    clear_scene(); rnd = random.Random(2)
    bx("Bed", -3, 3, -12, 62, -.5, -.03, (0.22, 0.22, 0.23, 1)); b = Batch("Slabs")
    for i in range(25):
        for j in range(2): y = -11.9 + 3.0 * i + (.0 if j else .4); b.box(-1.3 + 2.6 * j, y + 1.48, -.10 - .015 * rnd.random(), 2.56, 2.94, .10, shade(CONC, rnd.uniform(.85, 1.15)), roll=.012 * (1 if j else -1))
    b.done()
    for i, (x, y, w, d) in enumerate(((-.2, 1.6, .75, 1.6), (.9, 4.6, .6, 1.2), (-.7, 7.4, .8, 1.5), (.3, 11.5, .7, 2.2), (-.4, 16.5, .8, 1.8), (.6, 22, .6, 2.0), (.1, -3.4, .8, 1.3), (-.3, 29, .8, 2.6), (.2, -7.4, .6, 1.1))): loft(f"Puddle_{i}", [[(x + w * (1 + .18 * math.sin(t * 3 + i)) * math.cos(t), y + d * (1 + .15 * math.sin(t * 4 + i * 2)) * math.sin(t), z) for t in [math.tau * k / 22 for k in range(22)]] for z in (-.02, .024)], (0.60, 0.52, 0.56, 1))
    # the painted wall: brick, its colours by the hand's width; a stone footing, a coping, the building above it
    ys, zs = [-8 + .14 * i for i in range(244)], [.0 + .12 * i for i in range(54)]; sheet("Paint_Wall", [[(2.60, y, z) for z in zs] for y in ys], lambda x, y, z, i, j: wallcol(y, z), flip=False); bx("Paint_Wall_Core", 2.62, 3.0, -8, 26.02, -.4, 6.36, BR); bricks("Paint_Wall_Courses", "E", 2.6, -8, 26, .32, 6.3, shade(BR, .55), .36); bx("Paint_Wall_Foot", 2.46, 2.62, -8, 26, -.3, .16, (0.38, 0.37, 0.37, 1)); bx("Paint_Wall_Cope", 2.5, 3.1, -8.05, 26.05, 6.36, 6.55, (0.56, 0.53, 0.50, 1)); bx("Paint_Block", 3.0, 14, -8, 26, -.4, 7.6, BR); bx("Paint_Block_Cope", 2.95, 14.1, -8.05, 26.05, 7.6, 7.85, (0.56, 0.53, 0.50, 1))
    for i in range(26): y = -7.5 + rnd.uniform(0, 20); make_tube(f"PaintRun_{i}", [(2.52, y, .17), (2.44 - .1 * rnd.random(), y + .05, .165), (2.40, y + .03, .012), (2.25 - .35 * rnd.random(), y + .12, .008)], .022, (RIB[i % 7][0] if y > 4 else (0.05, 0.05, 0.07, 1)), segments=5)
    [make_cyl(f"SprayCan_{i}", (x, y, z), .033, .19, c, axis=a, segments=10) for i, (x, y, z, c, a) in enumerate(((2.32, 6.2, .10, (0.30, 0.72, 0.78, 1), "Z"), (2.22, 6.42, .10, (0.80, 0.40, 0.70, 1), "Z"), (2.1, 5.7, .04, (0.92, 0.52, 0.24, 1), "Y")))]
    # beyond it on the east: a yard fence, a garage, a further block
    [bx(f"YardFence_{i}", 2.6, 2.66, 26.1 + .2 * i, 26.28 + .2 * i, -.1, 2.0 + .05 * (i % 3), shade((0.40, 0.33, 0.27, 1), .85 + .1 * (i % 3))) for i in range(50)]; bx("YardFence_Rail", 2.66, 2.76, 26, 36.2, 1.6, 1.7, (0.36, 0.30, 0.25, 1)); tree("YardTree", 6.0, 31, 8.5, 2.7, col=(0.20, 0.24, 0.15, 1)); bx("Far_East", 2.7, 12, 36.4, 62, -.4, 8.6, (0.46, 0.36, 0.32, 1)); bricks("Far_East_Courses", "E", 2.7, 36.4, 62, .4, 8.4, (0.32, 0.25, 0.22, 1), .6)
    # the west side: three backs, their doors and windows, a fire stair, drainpipes, lamps, meters
    for i, (y0, y1, h, c, x) in enumerate(((-8, 5.5, 9.0, BRW, -2.6), (5.5, 18.5, 7.2, (0.50, 0.44, 0.38, 1), -2.9), (18.5, 34, 10.0, (0.42, 0.28, 0.24, 1), -2.6), (34, 62, 7.4, (0.48, 0.42, 0.40, 1), -2.75))):
        bx(f"West_{i}", x - 10, x, y0, y1, -.4, h, c); bx(f"West_{i}_Cope", x - 10.1, x + .10, y0 - .03, y1 + .03, h, h + .28, shade(c, 1.3)); bx(f"West_{i}_Foot", x, x + .07, y0, y1, -.3, .30, (0.38, 0.37, 0.37, 1)); bricks(f"West_{i}_Courses", "W", x, y0, y1, .42, h - .1, c, .36 if i < 2 else .5)
        for j in range(int((y1 - y0) / 4.2)):
            y = y0 + 2.0 + 4.2 * j; door_ = j % 2 == 0
            if door_: bx(f"West_{i}_DoorFrame_{j}", x - .02, x + .06, y - .58, y + .58, 0, 2.22, (0.30, 0.29, 0.28, 1)); bx(f"West_{i}_Door_{j}", x + .02, x + .085, y - .48, y + .48, .10, 2.12, ((0.26, 0.34, 0.36, 1), (0.42, 0.22, 0.18, 1), (0.36, 0.36, 0.38, 1))[(i + j) % 3]); bx(f"West_{i}_Step_{j}", x, x + .42, y - .62, y + .62, -.1, .12, (0.48, 0.47, 0.46, 1)); ball(f"West_{i}_Knob_{j}", x + .12, y + .38, 1.05, .035, STEEL); rod(f"West_{i}_LampArm_{j}", (x, y, 2.75), (x + .32, y, 2.85), .022, BLACK); make_taper_cyl(f"West_{i}_LampShade_{j}", (x + .36, y, 2.82), .17, .06, .16, (0.20, 0.22, 0.22, 1), segments=14); ball(f"West_{i}_Lamp_{j}", x + .36, y, 2.73, .075, (1.0, 0.82, 0.48, 1))
            for z in ((1.3,) if not door_ else ()) + (4.0,) + ((6.6,) if h > 8.5 else ()): bx(f"West_{i}_WinFrame_{j}{z}", x - .02, x + .06, y - .60, y + .60, z, z + 1.35, (0.56, 0.53, 0.48, 1)); bx(f"West_{i}_Win_{j}{z}", x + .03, x + .075, y - .50, y + .50, z + .10, z + 1.25, (0.94, 0.74, 0.42, 1) if (i * 3 + j + int(z)) % 4 == 0 else (0.16, 0.19, 0.24, 1)); bx(f"West_{i}_WinBar_{j}{z}", x + .07, x + .09, y - .50, y + .50, z + .64, z + .70, (0.56, 0.53, 0.48, 1)); [rod(f"West_{i}_WinIron_{j}{q}", (x + .13, y - .4 + .2 * q, 1.3), (x + .13, y - .4 + .2 * q, 2.65), .014, BLACK) for q in range(5)] if z < 2 else None
        rod(f"West_{i}_Drain", (x + .09, y1 - .4, .1), (x + .09, y1 - .4, h), .055, (0.40, 0.42, 0.42, 1), 8); bx(f"West_{i}_Meter", x, x + .22, y1 - 1.5, y1 - 1.0, 1.1, 1.75, (0.52, 0.54, 0.54, 1)); rod(f"West_{i}_Conduit", (x + .06, y1 - 1.25, 1.7), (x + .06, y1 - 1.25, h), .025, (0.52, 0.54, 0.54, 1))
    I = (0.18, 0.18, 0.20, 1)
    for lv, z in enumerate((3.55, 6.15)):
        bx(f"FireStair_{lv}", -2.6, -1.55, 20.4, 24.4, z, z + .06, I); [rod(f"FireStair_{lv}_Rail_{q}", a, c, .022, I) for q, (a, c) in enumerate((((-1.57, 20.4, z + 1.0), (-1.57, 24.4, z + 1.0)), ((-1.57, 20.4, z + .55), (-1.57, 24.4, z + .55)), ((-2.6, 20.4, z + 1.0), (-1.57, 20.4, z + 1.0)), ((-2.6, 24.4, z + 1.0), (-1.57, 24.4, z + 1.0))))]; [rod(f"FireStair_{lv}_Post_{q}", (-1.57, 20.4 + q, z), (-1.57, 20.4 + q, z + 1.0), .02, I) for q in range(5)]; [rod(f"FireStair_{lv}_Brace_{q}", (-2.6, y, z - .9), (-1.6, y, z), .025, I) for q, y in enumerate((20.5, 24.3))]
    [rod(f"FireStair_Rail{k}", (-1.95 + k * .5, 21, 3.6), (-1.95 + k * .5, 23.6, 6.2), .03, I) for k in (0, 1)]; [bx(f"FireStair_Tread_{i}", -1.97, -1.43, 21.05 + .26 * i, 21.27 + .26 * i, 3.72 + .26 * i, 3.75 + .26 * i, I) for i in range(10)]; [rod(f"FireStair_Ladder_{k}", (-1.9 + .36 * k, 24.0, 1.9), (-1.9 + .36 * k, 24.0, 3.6), .02, I) for k in (0, 1)]; [rod(f"FireStair_Rung_{i}", (-1.9, 24.0, 2.05 + .3 * i), (-1.54, 24.0, 2.05 + .3 * i), .014, I) for i in range(5)]
    def dumpster(n, col):
        loft(f"{n}_Body", [[(-.62 * k, -.95, z), (.62 * k, -.95, z), (.62 * k, .95, z), (-.62 * k, .95, z)] for k, z in ((.82, .16), (1.0, 1.12), (1.0, 1.18), (1.05, 1.18), (1.05, 1.24))], col); [make_rot_box(f"{n}_Lid_{k}", (.0, k * .47, 1.32), (1.32, .92, .05), (0.13, 0.14, 0.15, 1), pitch=.09) for k in (-1, 1)]; [bx(f"{n}_Rib_{i}", .50, .68, -.75 + .5 * i - .03, -.75 + .5 * i + .03, .3, 1.2, shade(col, .8)) for i in range(4)]; [make_cyl(f"{n}_Caster_{i}", (.38 * a, .75 * c, .08), .08, .06, BLACK, axis="X", segments=10) for i, (a, c) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; [bx(f"{n}_Pocket_{k}", -.3, .3, k * .95 - .06, k * .95 + .06, .75, .92, shade(col, .8)) for k in (-1, 1)]
    for i, (x, y, c) in enumerate(((-1.95, 10.2, (0.20, 0.30, 0.26, 1)), (-1.95, 12.5, (0.22, 0.26, 0.34, 1)), (-1.8, 27.8, (0.24, 0.30, 0.24, 1)), (-1.8, -5.6, (0.28, 0.24, 0.22, 1)))): placed(lambda i=i, c=c: dumpster(f"Dumpster_{i}", c), (x, y, 0), yaw=.04 * math.sin(i * 3))
    for i, (x, y) in enumerate(((-2.2, 3.1), (-2.15, 3.8), (-2.4, 15.2), (2.2, 28.5))): make_lathe(f"AshCan_{i}", (x, y, 0), [(0, 0), (.24, 0), (.28, .70), (.30, .70), (.30, .73), (.08, .82), (0, .82)], (0.52, 0.54, 0.55, 1), segments=16)
    for i, (x, y, s) in enumerate(((-2.1, 1.2, 1), (-1.75, 1.75, .8), (-2.0, 8.6, .9), (-1.6, 14.2, 1.0), (-2.0, 14.0, .8), (2.1, 24.8, .8), (-1.9, 30, 1))): make_blob(f"Sack_{i}", (x, y, .26 * s), .34 * s, (0.11, 0.11, 0.13, 1), noise=.18, seed=i, squash=.85, rings=6, segments=9); make_taper_cyl(f"Sack_{i}_Neck", (x, y, .58 * s), .05, .10, .14, (0.11, 0.11, 0.13, 1), segments=7)
    for i, (x, y, w, h) in enumerate(((-2.2, 6.9, .55, .4), (-2.15, 6.9, .45, .32), (-1.75, 7.5, .5, .35))): make_rot_box(f"Carton_{i}", (x, y, h / 2 + (.4 if i == 1 else 0)), (w, w * .8, h), (0.58, 0.44, 0.30, 1), yaw=.2 * i)
    pole_line("Poles", [(-2.2, 17.6, 0), (-2.2, 35.5, 0), (-2.2, 53, 0), (-2.2, 72, 0)], 8.6, 1.9); [make_tube(f"Wire_Over_{i}", [(-2.6, y, 6.6 + .2 * i), (0, y + 1.0, 6.25 + .2 * i), (2.6, y + 2.2, 6.9 + .2 * i)], .018, BLACK, segments=4) for i, y in enumerate((3.0, 9.0, 15.4, 27.4))]
    # the far end: a cross street, houses, trees; the south end: the street, a lit shopfront across it
    bx("Cross_N", -50, 50, 62, 72, -.5, -.05, (0.30, 0.30, 0.31, 1)); [bx(f"North_{i}", x0, x1, 78, 88, -.5, h, c) for i, (x0, x1, h, c) in enumerate(((-26, -14, 7, (0.50, 0.44, 0.42, 1)), (-12, -3, 9, (0.44, 0.34, 0.32, 1)), (4.5, 16, 6, (0.52, 0.48, 0.46, 1)), (18, 32, 8, (0.42, 0.38, 0.40, 1))))]; [bx(f"NorthWin_{i}", -11 + 2.4 * (i % 3), -9.7 + 2.4 * (i % 3), 77.9, 78, 1.6 + 3.2 * (i // 3), 3.1 + 3.2 * (i // 3), (0.94, 0.74, 0.42, 1) if i in (1, 3) else (0.18, 0.2, 0.25, 1)) for i in range(6)]; [tree(f"NorthTree_{i}", x, y, h, h * .33, col=(0.20, 0.23, 0.16, 1), seed=i) for i, (x, y, h) in enumerate(((1.0, 80, 9), (3.4, 76, 7), (-13, 75, 8), (17, 76, 8)))]; bx("Land_N", -90, 90, 72, 200, -.6, -.08, (0.32, 0.32, 0.28, 1)); skyline("Town_N", -60, 60, 118, 130, seed=2, hmin=6, hmax=15, col=(0.40, 0.34, 0.38, 1), z=0, step=8)
    bx("Walk_S", -50, 50, -12, -8, -.5, -.01, (0.50, 0.49, 0.48, 1)); bx("Street_S", -50, 50, -21, -12, -.6, -.14, (0.27, 0.27, 0.29, 1)); bx("Walk_S2", -50, 50, -24.5, -21, -.5, -.01, (0.50, 0.49, 0.48, 1)); [bx(f"StreetDash_{i}", -48 + 6 * i, -45.4 + 6 * i, -16.6, -16.45, -.14, -.13, (0.76, 0.68, 0.38, 1)) for i in range(17)]
    for i, (x0, x1, h, c) in enumerate(((-30, -16, 8, (0.48, 0.34, 0.28, 1)), (-15.8, -4.4, 10, (0.52, 0.48, 0.42, 1)), (-4.2, 6.6, 7.5, (0.46, 0.28, 0.24, 1)), (6.8, 19, 9, (0.44, 0.42, 0.44, 1)), (19.2, 33, 7, (0.52, 0.40, 0.32, 1)))):
        bx(f"South_{i}", x0, x1, -34, -24.5, -.5, h, c); n = 4; w = (x1 - x0) / n
        for j in range(n): u = x0 + w * (j + .5); bx(f"South_{i}_Shop_{j}", u - w * .42, u + w * .42, -24.55, -24.42, .5, 2.7, (0.92, 0.72, 0.42, 1) if (i + j) % 3 == 0 else (0.18, 0.20, 0.24, 1)); [bx(f"South_{i}_Up_{j}{z}", u - .55, u + .55, -24.55, -24.43, z, z + 1.5, (0.90, 0.70, 0.42, 1) if (i * 2 + j + z) % 5 == 0 else (0.17, 0.19, 0.24, 1)) for z in (4, 7) if z + 1.7 < h]
        bx(f"South_{i}_Fascia", x0 + .2, x1 - .2, -24.5, -24.2, 2.8, 3.4, shade(c, .6)); bx(f"South_{i}_Cope", x0, x1, -24.6, -24.2, h - .1, h + .25, shade(c, 1.3))
    car("Car_S", 6.5, -13.3, -.14, math.pi / 2, (0.34, 0.20, 0.18, 1)); car("Car_S2", -8.5, -19.6, -.14, -math.pi / 2, (0.30, 0.34, 0.40, 1)); street_lamp("Lamp_S", -4.2, -11.4, 0, 7.6, 1.8, yaw=-math.pi / 2); bx("East_S", 14, 34, -8, 8, -.4, 9, (0.50, 0.44, 0.40, 1)); bx("West_S", -36, -12.6, -8, 8, -.4, 8, (0.44, 0.40, 0.38, 1))
    out("graffiti_alley", gamma=.7)


if __name__ == "__main__": main()
