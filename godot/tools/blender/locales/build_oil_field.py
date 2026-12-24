"""The old wells — vol 3 ch 18, "the last of the oil men", draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch14_last_of_the_oil_men.json:
  node 11 "He asks them where the old wells are / They whisper in an odd silence
          that suggests / He would not like the condition of the old wells"
  node 26 "They used hyper-viscosity scrubbers to scratch the last of the scratch /
          Shot it into earth brought the last little bit out … He'd show up and
          close the place down."
  node 27 "Towns that still held on knew upon seeing him / He was Death walked in"
  node 28 "And they nod and point to the sick thing hidden just out of sight / He
          takes his sunglasses off and squints at the horizon"
The look follows the painting (vol3_oil_field_dusk.jpg): one rusted pumpjack near,
a line of dead ones to the horizon, pipes, bare ground with old tyre tracks, a water
tower and the low lights of the town. The text names no place (he flies to "all the
sites he could find"), so nothing here is a particular state or country.

The near well is at (-8, 10), its head to the south-east; the track runs from
(4, -16) north-east to the town at (60, 118). Pipes cross in the foreground.
NEXT (draft 2): "the sick thing hidden just out of sight", if the author names it.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_blob, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import *

DIRT, TRACK, OIL, WEED = (0.42, 0.30, 0.21, 1), (0.52, 0.39, 0.28, 1), (0.12, 0.09, 0.08, 1), (0.50, 0.40, 0.22, 1)


def road_x(y): return 3.0 + .16 * max(0, y) ** 1.18 + .6 * math.sin(y * .12)


def height(x, y):
    z = .28 * math.sin(x * .12 + 1) * math.sin(y * .09 + .4) + .06 * math.sin(x * .8) * math.sin(y * .9 + x * .2); u = x - road_x(y)
    z *= min(1, abs(u) / 6 + .25) * min(1, max(0, math.hypot(x + 8, y - 9) - 4) / 5); z -= .13 * math.exp(-((abs(u) - .95) / .28) ** 2) + .05 * math.exp(-((abs(u - .5) - 1.6) / .25) ** 2)
    if math.hypot((x + 1.5) / 2.6, (y - 15) / 1.5) < 1.6: z -= .28 * math.exp(-(math.hypot((x + 1.5) / 2.6, (y - 15) / 1.5) ** 4))
    return z


def tint(x, y, z):
    n = .92 + .11 * math.sin(x * 1.9 + 1) * math.sin(y * 1.3)
    if math.hypot((x + 1.5) / 2.6, (y - 15) / 1.5) < .85: return OIL
    if math.hypot(x + 6.4, y - 7.8) < 2.0 + .5 * math.sin(5 * math.atan2(y - 7.8, x + 6.4)): return shade(OIL, 1.7)
    if abs(x - road_x(y)) < 2.3: return shade(TRACK, n)
    return shade(DIRT if math.sin(x * .21) * math.sin(y * .17 + 1) > -.3 else (0.50, 0.42, 0.33, 1), n)


def pipe(name, pts, r, props=2.6, col=RUST):
    make_tube(name, pts, r, col, segments=10); d = 0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b); n = max(1, int(L / props))
        for j in range(n):
            t = (j + .5) / n; p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; g = height(p[0], p[1])
            if p[2] - g > .16: bx(f"{name}_Prop_{i}_{j}", p[0] - .10, p[0] + .10, p[1] - .10, p[1] + .10, g - .15, p[2] - r * .7, shade(col, .6))
        make_tube(f"{name}_Flange_{i}", [tuple(a[k] + (b[k] - a[k]) * q for k in range(3)) for q in (.0, .06 / max(L, .1))], r * 1.5, shade(col, .75), segments=10)


def main():
    clear_scene(); rnd = random.Random(14); G = height
    painted_ground("Ground_Near", -30, 34, -22, 42, .5, height, tint, skirt=2)
    for nm, a in (("N", (-150, 170, 42, 202)), ("S", (-150, 170, -90, -22)), ("W", (-150, -30, -22, 42)), ("E", (34, 170, -22, 42))): painted_ground(f"Ground_{nm}", *a, 4.0, lambda x, y: height(x, y) * .6 - .06, tint, skirt=3)
    pumpjack("OldWell", -8, 10, G(-8, 10) + .1, yaw=-2.35, nod=.20)
    # round it: a leaning fence of pipe, a dead motor, a drum or two, the tank battery
    P = [(-13.4, 13.6), (-13.8, 6.2), (-9.4, 2.9), (-3.4, 5.6)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        n = 3
        for j in range(n + (i == 2)): t = j / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; rod(f"Rail_Post_{i}{j}", (x, y, G(x, y) - .2), (x + .06 * math.sin(i + j), y + .05, G(x, y) + 1.08), .035, shade(RUST, .9), 8)
        for z in (.55, 1.02): (rod(f"Rail_{i}_{z}", (*a, G(*a) + z), (*b, G(*b) + z), .028, RUST, 8) if not (i == 1 and z > 1) else rod("Rail_Down", (a[0] + .4, a[1] - .6, G(*a) + .05), (b[0] - .3, b[1] + .4, G(*b) + .9), .028, RUST, 8))
    for i, (x, y, tip) in enumerate(((-3.0, 4.2, 0), (-2.3, 4.7, 0), (-1.1, 3.7, 1))):
        z = G(x, y); c = ((0.36, 0.42, 0.44, 1), RUST, (0.50, 0.36, 0.16, 1))[i]; make_cyl(f"Drum_{i}", (x, y, z + (.29 if tip else .44)), .29, .88, c, axis="X" if tip else "Z", segments=16)
        for k in (-.28, 0, .28): make_cyl(f"Drum_{i}_Hoop_{k}", (x + (k if tip else 0), y, z + (.29 if tip else .44 + k)), .305, .03, shade(c, .8), axis="X" if tip else "Z", segments=16)
    for i, (x, y) in enumerate(((13.0, 27), (17.4, 28.5), (21.9, 29.4))):
        z = G(x, y) - .2; make_lathe(f"Tank_{i}", (x, y, z), [(0, 0), (1.9, 0), (1.9, 4.6), (1.2, 5.0), (0, 5.1)], shade((0.44, 0.30, 0.22, 1), .9 + .1 * i), segments=26); [make_lathe(f"Tank_{i}_Band_{k}", (x, y, z + 1.5 * k), [(1.9, 0), (1.95, 0), (1.95, .10), (1.9, .10)], shade(RUST, .7), segments=26, loop=True) for k in (1, 2, 3)]
        [rod(f"Tank_{i}_Rung_{k}", (x - .22, y - 1.98, z + .5 + .4 * k), (x + .22, y - 1.98, z + .5 + .4 * k), .02, STEEL, 5) for k in range(11)]; [rod(f"Tank_{i}_Stile_{k:+d}", (x + k * .24, y - 1.98, z), (x + k * .24, y - 1.98, z + 5.4), .028, STEEL, 6) for k in (-1, 1)]
    beam("Tank_Walk", (12.4, 25.4, 4.9), (22.6, 27.9, 4.9), .55, .08, STEEL)
    # the pipes in the foreground, a valve, a broken end
    pipe("PipeA", [(-22, -5.4, .62), (-12, -4.4, .55), (-4.6, -4.0, .52), (-1.8, -3.9, .52)], .15); pipe("PipeB", [(-1.8, -3.9, .52), (-1.8, -3.9, 1.05), (-1.8, -2.2, 1.05), (-1.8, -2.2, .30), (-3.2, 4.0, .28), (-5.9, 7.9, .60)], .09); pipe("PipeC", [(-5.0, 8.0, .60), (.5, 11.5, .40), (6.0, 20.0, .38), (12.0, 25.6, .6)], .10)
    pipe("PipeD", [(9.5, -4.0, .30), (16, 1.0, .34), (27, 7.5, .34)], .13); make_cyl("PipeD_Mouth", (9.45, -4.03, .30), .10, .10, BLACK, axis="X", segments=12)
    make_tube("Valve_Wheel", [(-1.8 + math.cos(k * math.tau / 16) * .22, -3.9 + math.sin(k * math.tau / 16) * .22, 1.42) for k in range(17)], .022, (0.56, 0.20, 0.12, 1), segments=6); rod("Valve_Stem", (-1.8, -3.9, 1.05), (-1.8, -3.9, 1.42), .03, STEEL); [rod(f"Valve_Spoke_{k}", (-1.8, -3.9, 1.42), (-1.8 + math.cos(k * 2.1) * .22, -3.9 + math.sin(k * 2.1) * .22, 1.42), .014, (0.56, 0.20, 0.12, 1), 5) for k in range(3)]; make_cyl("Valve_Body", (-1.8, -3.9, .98), .15, .28, RUST, segments=12)
    # more wells going off, all of them stopped
    for i, (x, y, w, nd) in enumerate(((7.5, 48, -2.0, -.20), (-22, 44, -2.6, .20), (30, 66, -2.2, .16), (-6, 78, -2.4, -.22), (46, 88, -2.1, .2), (-44, 70, -2.7, .1), (14, 104, -2.3, -.1), (-28, 112, -2.5, .22), (72, 78, -2.0, -.2), (-66, 100, -2.6, .15), (34, 126, -2.2, .2))): pumpjack(f"Well_{i}", x, y, -.05, yaw=w, nod=nd, col=shade(RUST, .85), s=.92)
    pole_line("Poles", [(-40, 34, 0), (-12, 37, 0), (16, 40, 0), (44, 45, 0), (72, 51, 0), (100, 58, 0)], h=8.6)
    pole_line("FarPoles", [(-90 + 30 * i, 120 + 4 * (i % 2), 0) for i in range(8)], h=9)
    # the town that still holds on: low roofs, a few lights, its water tower
    b = Batch("Town"); T = 118
    for i in range(46): x, y = 24 + 2.4 * i + rnd.uniform(-1, 1), T + rnd.uniform(0, 26); w, d, h = rnd.uniform(5, 11), rnd.uniform(5, 9), rnd.uniform(2.8, 5.5); c = shade((0.40, 0.34, 0.31, 1), rnd.uniform(.7, 1.2)); b.box(x, y, -.1, w, d, h, c); b.roof(x, y, h - .1, w * 1.06, d * 1.1, 1.2, shade(c, .7)); (b.box(x + rnd.uniform(-1.5, 1.5), y - d / 2 - .04, .9, 1.1, .1, 1.1, (1.0, .80, .44, 1)) if i % 2 else None)
    b.done(); wx, wy = 58, 116; make_lathe("WaterTower_Tank", (wx, wy, 17), [(0, 0), (1.8, .5), (3.4, 1.8), (3.6, 2.4), (3.6, 6.2), (2.4, 7.4), (0, 8.2)], (0.46, 0.42, 0.40, 1), segments=20); [rod(f"WaterTower_Leg_{k}", (wx + 4.2 * math.cos(k * math.pi / 2 + .78), wy + 4.2 * math.sin(k * math.pi / 2 + .78), -.2), (wx + 3.1 * math.cos(k * math.pi / 2 + .78), wy + 3.1 * math.sin(k * math.pi / 2 + .78), 18.8), .20, (0.36, 0.33, 0.32, 1), 8) for k in range(4)]; rod("WaterTower_Riser", (wx, wy, 0), (wx, wy, 17.2), .35, (0.36, 0.33, 0.32, 1), 10)
    for z in (6, 12): [rod(f"WaterTower_Brace_{z}_{k}", tuple([wx + (4.2 - 1.1 * z / 19) * math.cos(k * math.pi / 2 + .78), wy + (4.2 - 1.1 * z / 19) * math.sin(k * math.pi / 2 + .78), z]), tuple([wx + (4.2 - 1.1 * z / 19) * math.cos((k + 1) * math.pi / 2 + .78), wy + (4.2 - 1.1 * z / 19) * math.sin((k + 1) * math.pi / 2 + .78), z]), .09, (0.36, 0.33, 0.32, 1), 6) for k in range(4)]
    # his own things: a hired car on the track, a case of sample tubes and the little screen on its bonnet
    car("HiredCar", 5.6, -8.4, G(5.6, -8.4) + .02, -.25, (0.60, 0.58, 0.54, 1)); z = G(3.4, -5.6); make_soft_box("SampleCase", (3.4, -5.6, z + .16), (.62, .42, .30), (0.20, 0.21, 0.23, 1), yaw=.4, round=.12); make_rot_box("SampleCase_Lid", (3.31, -5.38, z + .47), (.62, .05, .40), (0.24, 0.25, 0.27, 1), yaw=.4, roll=-.2); [make_cyl(f"CoreSample_{k}", (3.22 + .10 * k, -5.68 + .042 * k, z + .36), .028, .13, (0.44, 0.30, 0.20, 1) if k % 2 else (0.60, 0.62, 0.62, 1), segments=10) for k in range(4)]
    make_rot_box("SurveyScreen", (2.86, -5.95, z + .02), (.22, .15, .03), (0.12, 0.13, 0.14, 1), yaw=.7); make_rot_box("SurveyScreen_Glow", (2.86, -5.95, z + .038), (.18, .115, .006), (0.36, 0.92, 0.46, 1), yaw=.7)
    # dry weeds, stones, puddles in the ruts
    for i in range(240):
        x, y = rnd.uniform(-26, 28), rnd.uniform(-18, 38)
        if abs(x - road_x(y)) < 2.6 or math.hypot(x + 8, y - 9) < 4.2 or math.hypot(x + 1.5, y - 15) < 3: continue
        grass(f"Weeds_{i}", x, y, G(x, y), rnd.uniform(.25, .75), rnd.uniform(.2, .45), shade(WEED, rnd.uniform(.7, 1.3)), 10, i)
    st = Batch("Stones"); [st.box(x, y, G(x, y) - .02, s, s * .8, s * .6, shade((0.42, 0.36, 0.30, 1), rnd.uniform(.7, 1.2)), yaw=rnd.uniform(0, 3)) for x, y, s in [(rnd.uniform(-26, 30), rnd.uniform(-20, 40), rnd.choice([.06, .1, .16])) for _ in range(500)]]
    [st.bush(x, y, -.1, rnd.uniform(.5, 1.1), rnd.uniform(.4, .9), shade(WEED, rnd.uniform(.6, 1.1)), 6) for x, y in [(rnd.uniform(-120, 140), rnd.uniform(42, 150)) for _ in range(500)]]; st.done()
    for i, (y, k, L) in enumerate(((-2, -.95, 2.2), (4, .95, 1.6), (9, -.95, 2.6), (17, .95, 2.0))): loft(f"RutWater_{i}", [[(road_x(y) + k + math.cos(t) * .20, y + math.sin(t) * L, G(road_x(y) + k, y) + zz) for t in [math.tau * q / 14 for q in range(14)]] for zz in (.01, .03)], (0.62, 0.42, 0.28, 1))
    for i in range(20): a = -1.5 + .16 * i; make_blob(f"Horizon_{i}", (math.sin(a) * 215, math.cos(a) * 200, -8), 22 + 5 * math.sin(i * 1.9), (0.36, 0.26, 0.26, 1), noise=.1, seed=i, squash=.5, rings=6, segments=10)
    out("oil_field", gamma=.72)


if __name__ == "__main__": main()
