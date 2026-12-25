"""The ruined city where the pod lands — vol 3 ch 1, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch1_boy_from_pasadena.json:
  node 8  "He crouched under a fallen street sign, thick cables held at odd angles,
          close to terrified it would fall on him and crush him like a bug."
  node 9  "The building behind him existed as stubbled foundation, brick and steel
          charred black and white with smoke and ash. Children sat round small
          fires, warmed themselves and kept a considerable distance"
  node 20 "The machines drifted above covered in tiny lights like little eyes …
          kicking up dervishes and fogging the night with dust and light."
vol3_ch17_pulp_earthman.json:
  node 26 "The egg is where he left it under the fallen street sign, a street sign
          is all it is, knocked down in some storm with its cables still hanging."
So the egg lies under the sign here too, and this street and the one in
build_pod_street_dawn.py are ONE street, seen by a frightened boy at night and
again in the morning: same kerbs, same plots, same sign, same egg, in the same
places. That builder takes ground(), sign() and egg() from here.
The look follows the painting (vol3_ruined_city_night.jpg). The children and the
machines overhead are not built (they move); their fires and logs are.

The street runs north (+y), x -7..7, pavements to -10.6 and 10.6; the sign's pole
stood at (-8.6, 3.4) and lies east across the road; the egg is at (-.6, 8.2). "The
building behind him" is the plot at the north-east, x 11..30, y 6..30.
NEXT (draft 2): a machine with its tiny lights, as a prop of its own.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_lathe, make_blob, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

ROAD, WALK, KERB, CHAR, ASH, BRICK, STEELC, FIRE = (0.26, 0.26, 0.27, 1), (0.44, 0.42, 0.40, 1), (0.52, 0.50, 0.47, 1), (0.13, 0.12, 0.12, 1), (0.50, 0.48, 0.46, 1), (0.40, 0.22, 0.17, 1), (0.22, 0.18, 0.17, 1), (1.0, 0.50, 0.14, 1)
HULL, HULL_DK = (0.44, 0.36, 0.28, 1), (0.26, 0.21, 0.18, 1)
EGG = (-.6, 8.2)
# the plots along the street, both sides: side, y0, y1, height of the building that stands (or stood) there
PLOTS = [(-1, -34, -20, 7), (-1, -19, -6, 9), (-1, 8, 22, 6), (-1, 23, 40, 11), (-1, 42, 58, 8), (1, -34, -18, 8), (1, -17, -3, 6), (1, 6, 30, 10), (1, 32, 46, 7), (1, 48, 62, 12)]


def ground_(ruined):
    """the road, its kerbs and pavements, with the hole the pole made at (-8.6, 3.4)"""
    rnd = random.Random(12)
    bx("Land", -90, 90, -70, 130, -.6, -.12, (0.24, 0.22, 0.21, 1) if ruined else (0.36, 0.38, 0.30, 1)); bx("Road", -7, 7, -60, 120, -.3, 0, ROAD); bx("Road_Cross", -80, 80, -5.0, 5.0, -.3, -.002, ROAD)
    for s in (-1, 1):
        for a, b in ((-60, -5.0), (5.0, 120)):
            x0, x1 = (7.0, 10.6) if s > 0 else (-10.6, -7.0); k = (7.0, 7.25) if s > 0 else (-7.25, -7.0); bx(f"Kerb_{s:+d}{a}", *k, a, b, -.2, .17, KERB); bx(f"Walk_{s:+d}{a}", x0 + (.25 if s > 0 else 0), x1 - (0 if s > 0 else .25), a, b, -.2, .16, WALK)
            for i in range(int((b - a) / 1.8)): bx(f"WalkJoint_{s:+d}_Stock_{a}_{i}", x0 + (.25 if s > 0 else 0), x1 - (0 if s > 0 else .25), a + 1.8 * i - .015, a + 1.8 * i + .015, .16, .163, shade(WALK, .7))
    if not ruined:
        for i in range(24): (bx(f"RoadDash_Stock_{i}", -.07, .07, 7 + 4.6 * i, 9.4 + 4.6 * i, 0, .006, (0.80, 0.66, 0.24, 1)) if not 5 < 7 + 4.6 * i < 11 else None)
        for y in (-5.8, 5.8): [bx(f"Crossing_{y}_Stock_{i}", -6.2 + 1.3 * i, -5.6 + 1.3 * i, y - 1.1, y + 1.1, 0, .006, (0.72, 0.72, 0.70, 1)) for i in range(10)] if y < 0 else None


def sign():
    """a big overhead street sign, down: its pole torn out at the kerb, lying up over the egg, the board's edge on the road, cables hanging"""
    base, end = (-8.3, 3.6, .55), (3.1, 10.2, 4.05); G = (0.34, 0.36, 0.37, 1)
    make_tube("Sign_Pole", [base, tuple(p + (q - p) * .5 for p, q in zip(base, end)), end], .19, G, segments=14); make_cyl("Sign_Footing", (-8.62, 3.42, .22), .55, .5, (0.46, 0.45, 0.43, 1), segments=14); make_rot_box("Sign_BasePlate", (-8.22, 3.65, .60), (.09, .72, .72), shade(G, .8), yaw=.53, pitch=.26)
    for i in range(6): a = i * math.tau / 6; rod(f"Sign_Anchor_{i}", (-8.62 + math.cos(a) * .3, 3.42 + math.sin(a) * .3, .4), (-8.62 + math.cos(a) * .3 + .1 * math.sin(i * 3), 3.42 + math.sin(a) * .3, .78 + .06 * (i % 2)), .024, RUST)
    for i in range(7): make_rot_box(f"Sign_TornWalk_{i}", (-8.6 + 1.2 * math.cos(i * 1.1), 3.5 + 1.1 * math.sin(i * 1.1), .30), (.9, .6, .18), shade(WALK, .9 + .04 * i), yaw=i * .8, pitch=.3 * math.sin(i * 2), roll=.35 * math.cos(i * 1.7))
    L = math.hypot(end[0] - base[0], end[1] - base[1]); u = ((end[0] - base[0]) / L, (end[1] - base[1]) / L); n = (-u[1], u[0]); P = lambda t, d, z: (base[0] + u[0] * t + n[0] * d, base[1] + u[1] * t + n[1] * d, z)
    # the board: 4.2 x 1.9 m, hung under the far end of the pole, leaning, its low edge on the road
    c = [P(8.6, .40, 3.55), P(12.8, .40, 4.05), P(12.95, 1.25, .06), P(8.9, 1.25, .30)]; plate("Sign_Board", c, .07, (0.20, 0.32, 0.24, 1))
    f = lambda a, b: tuple(c[0][k] * (1 - a) * (1 - b) + c[1][k] * a * (1 - b) + c[2][k] * a * b + c[3][k] * (1 - a) * b for k in range(3)); off = lambda p, d: (p[0] - n[0] * d, p[1] - n[1] * d, p[2] - .02 * d)
    for i in range(5): a = .06 + .22 * i; rod(f"Sign_Rib_{i}", off(f(a, .02), -.09), off(f(a, .98), -.09), .04, G)
    for nm, (a0, b0, a1, b1) in (("T", (.02, .04, .98, .04)), ("B", (.02, .96, .98, .96)), ("L", (.02, .04, .02, .96)), ("R", (.98, .04, .98, .96))): rod(f"Sign_Edge_{nm}", off(f(a0, b0), .045), off(f(a1, b1), .045), .025, (0.80, 0.80, 0.76, 1))
    for i in range(3): t = 9.0 + 1.6 * i; z = base[2] + (end[2] - base[2]) * t / L; rod(f"Sign_Clamp_{i}", P(t, 0, z), P(t, .42, z - .1), .07, G); make_cyl(f"Sign_Collar_{i}", P(t, 0, z), .24, .16, shade(G, .8), axis="X", segments=12)
    # the cables, thick, at odd angles: off the pole to the ground, and loops still hanging
    for i, (t, d, g, r) in enumerate(((2.2, -1.6, .02, .035), (3.6, 1.9, .02, .04), (4.4, -1.1, .02, .03), (5.4, -2.3, .02, .045), (6.3, 1.8, .02, .03), (7.6, -1.7, .02, .035), (10.8, -1.5, .02, .04))):
        z = base[2] + (end[2] - base[2]) * t / L - .15; make_tube(f"Sign_Cable_{i}", [P(t, 0, z), P(t + .04, d * .05, z * .66), P(t + .10, d * .13, z * .30), P(t + .16, d * .24, z * .10 + .03), P(t + .24, d * .42, g + .03), P(t + .7 * math.sin(i * 2), d * .72, g + .02), P(t + 1.1 * math.sin(i * 2) + .3, d * .98, g + .02), P(t + .8 * math.sin(i * 2) + .8, d * 1.25, g + .02)], r, BLACK, segments=7)
    for i in range(5): t0, t1 = .9 + 1.5 * i, 2.6 + 1.7 * i; z = lambda t: base[2] + (end[2] - base[2]) * t / L - .18; make_tube(f"Sign_Loop_{i}", catenary(P(t0, .05, z(t0)), P(t1, -.05, z(t1)), .35 + .12 * (i % 3)), .03, BLACK, segments=6)


def egg(x, y, tilt=.30, yaw=.40, birds=True):
    """the time pod from outside: a riveted egg 3.1 m across and 3.7 high, its porthole looking south at the road"""
    prof = [(0, 0), (.42, .035), (.80, .16), (1.13, .42), (1.38, .80), (1.52, 1.22), (1.55, 1.58), (1.50, 2.0), (1.36, 2.45), (1.12, 2.90), (.80, 3.28), (.44, 3.55), (.16, 3.66), (0, 3.68)]
    def r_at(z):
        for (a, b), (c, d) in zip(prof, prof[1:]):
            if b <= z <= d: return a + (c - a) * (z - b) / max(1e-6, d - b)
        return 0.0
    def go():
        make_lathe("Egg_Hull", (0, 0, 0), prof, HULL, segments=36); riv = Batch("Egg_Rivets")
        for k in range(12):
            a = math.tau * (k + .5) / 12; pts = [(math.cos(a) * (r + .012), math.sin(a) * (r + .012), z) for r, z in prof[2:-1] if not (abs(math.sin(a) + 1) < .12 and .9 < z < 2.9)]; make_tube(f"Egg_Seam_{k}", pts, .030, HULL_DK, segments=6)
            for i in range(26):
                z = .3 + .12 * i; r = r_at(z)
                for u in (-.09, .09): b = a + u / max(.2, r); (riv.bush(math.cos(b) * r, math.sin(b) * r, z - .016, .024, .034, shade(HULL, 1.25), 6) if not (math.sin(b) < 0 and math.hypot(math.cos(b) * r, z - 1.72) < .78) else None)
        for z in (.80, 2.62): r = r_at(z); make_tube(f"Egg_Belt_{z}", [(math.cos(math.tau * i / 40) * (r + .015), math.sin(math.tau * i / 40) * (r + .015), z) for i in range(41)], .035, HULL_DK, segments=6)
        riv.done(); Y = -1.53
        def ring(name, r0, r1, y0, y1, col): loft(name, [[(math.cos(t) * r0, y0, 1.72 + math.sin(t) * r0), (math.cos(t) * r1, y0, 1.72 + math.sin(t) * r1), (math.cos(t) * r1, y1, 1.72 + math.sin(t) * r1), (math.cos(t) * r0, y1, 1.72 + math.sin(t) * r0)] for t in [math.tau * i / 32 for i in range(32)]], col, closed=True)
        ring("Egg_Port_Rim", .50, .70, Y - .12, Y + .30, HULL_DK); make_cyl("Egg_Port_Glass", (0, Y - .03, 1.72), .51, .06, (0.07, 0.10, 0.14, 1), axis="Y", segments=32)
        for i in range(16): t = math.tau * i / 16; make_cyl(f"Egg_Port_Bolt_Stock_{i}", (math.cos(t) * .61, Y - .135, 1.72 + math.sin(t) * .61), .030, .05, shade(HULL, 1.3), axis="Y", segments=6)
        make_soft_box("Egg_Hatch", (0, 1.46, 1.55), (1.05, .22, 1.35), shade(HULL, .85), round=.5)
        if birds: [make_blob(f"Egg_BirdMark_{i}", p, .07 + .03 * (i % 2), (0.92, 0.92, 0.88, 1), noise=.2, seed=i, squash=.35 + i * .2) for i, p in enumerate(((-.62, -.60, 3.22), (-.80, -.62, 3.04), (-.50, -.42, 3.42), (-.95, -.70, 2.80)))]
    placed(go, (x, y, -.28), yaw, pitch=tilt)


def ruins():
    rnd = random.Random(21); R = [BRICK, CHAR, ASH, (0.32, 0.30, 0.29, 1)]
    for k, (s, y0, y1, h) in enumerate(PLOTS):
        near = -20 < y0 < 40; x0, x1 = (10.9, 10.9 + 15) if s > 0 else (-25.9, -10.9); c = shade((BRICK, (0.36, 0.33, 0.31, 1))[k % 2], .8)
        # the stubbled foundation: broken walls all round, tallest at the corners
        for side in range(4):
            a0, a1 = (y0, y1) if side < 2 else (x0, x1); u = a0; q = .8
            while u < a1 - .2:
                w = min(rnd.uniform(.7, 1.5), a1 - u); f = min(u - a0, a1 - u) / (a1 - a0) * 2; q = max(.45, min(1.0, q + rnd.uniform(-.16, .16))); zz = max(.35, h * (1 - f) ** 2.2 * q + .8 * q + rnd.uniform(-.25, .25)); zz = .3 if k == 7 and side == 0 and 7.2 < u < 14.5 else zz; col = shade(c if rnd.random() < .7 else (CHAR if rnd.random() < .6 else ASH), rnd.uniform(.8, 1.15)); xx = (x0 if s > 0 else x1) if side == 0 else (x1 if s > 0 else x0)
                if side < 2: bx(f"Ruin_{k}_W{side}_Stock_{u:.1f}", xx - .22, xx + .22, u, u + w + .01, -.2, zz, col, chamfer=0.0)
                else: yy = y0 if side == 2 else y1; bx(f"Ruin_{k}_W{side}_Stock_{u:.1f}", u, u + w + .01, yy - .22, yy + .22, -.2, zz, col, chamfer=0.0)
                u += w
        nx = 3; ny = max(2, int((y1 - y0) / 5.5))                                   # the steel frame, bent and half gone
        for i in range(nx + 1):
            for j in range(ny + 1):
                X, Y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; zt = h * rnd.uniform(.35, 1.25) if rnd.random() < .75 else 1.2; dx, dy = rnd.uniform(-.10, .10) * zt, rnd.uniform(-.08, .08) * zt; beam(f"Ruin_{k}_Post_{i}{j}", (X, Y, -.1), (X + dx, Y + dy, zt), .30, .30, STEELC)
                if i < nx and rnd.random() < .62: zz = min(zt, h * .55) * rnd.uniform(.8, 1.0); beam(f"Ruin_{k}_GirderX_{i}{j}", (X + dx * .6, Y + dy * .6, zz), (X + (x1 - x0) / nx, Y, zz + rnd.uniform(-1.6, .4)), .22, .32, STEELC)
                if j < ny and rnd.random() < .55: zz = min(zt, h * .55) * rnd.uniform(.75, 1.0); beam(f"Ruin_{k}_GirderY_{i}{j}", (X + dx * .6, Y + dy * .6, zz), (X, Y + (y1 - y0) / ny, zz + rnd.uniform(-1.8, .3)), .22, .32, STEELC)
        for i in range(3 if near else 2): rubble(f"Ruin_{k}_Heap_{i}", x0 + rnd.uniform(3, 12), y0 + rnd.uniform(2, y1 - y0 - 2), rnd.uniform(2.4, 4.2), rnd.uniform(1.0, 2.4), R, n=34 if near else 14, seed=k * 5 + i, size=.55)
        rubble(f"Ruin_{k}_Spill", s * 10.2, (y0 + y1) / 2 + rnd.uniform(-3, 3), 2.3, .75, R, z=.1, n=26 if near else 10, seed=k + 60, size=.38)
    for i in range(170):                                     # loose stone all over the road
        x, y = rnd.uniform(-10, 10), rnd.uniform(-18, 34)
        if math.hypot(x - EGG[0], y - EGG[1]) < 2.1: continue
        q = rnd.choice([.08, .12, .18, .28]); make_rot_box(f"Road_Rubble_Stock_{i}", (x, y, (.16 if abs(x) > 7 else 0) + q * .2), (q * 1.5, q, q * .6), shade(R[i % 4], rnd.uniform(.8, 1.2)), yaw=rnd.uniform(0, 3), pitch=rnd.uniform(-.3, .3), roll=rnd.uniform(-.3, .3))
    for i, (x, y, w, a) in enumerate(((3.4, 1.5, 3.0, .3), (-3.4, 13.5, 2.6, 1.2), (4.6, 15, 3.4, -.4), (-4.5, -4.5, 2.8, .8))): make_rot_box(f"Road_Slab_{i}", (x, y, .16), (w, w * .7, .24), shade(ROAD, 1.15), yaw=a, pitch=.10, roll=-.08); make_rot_box(f"Road_Slab_{i}b", (x + w * .55, y + .4, .10), (w * .6, w * .6, .2), shade(ROAD, 1.05), yaw=a + .5, pitch=-.12)
    car("Wreck_A", 4.4, -7.5, 0, 1.2, (0.20, 0.16, 0.15, 1), burnt=True); car("Wreck_B", -4.6, 19.5, 0, .3, (0.24, 0.19, 0.16, 1), burnt=True); car("Wreck_C", 5.0, 27, 0, 2.6, (0.18, 0.16, 0.16, 1), burnt=True)
    # the children's small fires, well off from the egg, each with its ring of things to sit on
    for i, (x, y, z) in enumerate(((13.6, 9.6, 0), (6.0, 19.6, 0), (-13.4, 12.4, 0), (17.5, 17.5, 0), (-8.9, 27, .16), (9.2, -10.6, .16))):
        for j in range(5): a = j * math.tau / 5; beam(f"Fire_{i}_Log_{j}", (x + math.cos(a) * .42, y + math.sin(a) * .42, z + .05), (x + math.cos(a) * .05, y + math.sin(a) * .05, z + .22), .08, .08, CHAR)
        for j, (r, hh) in enumerate(((.20, .52), (.13, .70), (.10, .42))): make_taper_cyl(f"Fire_{i}_Flame_{j}", (x + .10 * math.cos(j * 2.1), y + .10 * math.sin(j * 2.1), z + .10 + hh / 2), r, .015, hh, shade(FIRE, 1 + .1 * j), segments=7)
        for j in range(8): a = j * math.tau / 8; make_rot_box(f"Fire_{i}_Stone_{j}", (x + math.cos(a) * .55, y + math.sin(a) * .55, z + .07), (.24, .16, .15), ASH, yaw=a)
        for j in range(4): a = .5 + j * 1.55; make_rot_box(f"Fire_{i}_Seat_{j}", (x + math.cos(a) * 1.45, y + math.sin(a) * 1.45, z + .16), (.34, .95 if j % 2 else .5, .34), shade((BRICK, STEELC, (0.34, 0.26, 0.18, 1), ASH)[j], .9), yaw=a)
    # what is left of the towers, far off, and a line of poles with their wires down
    for i in range(34):
        a = -1.9 + i * .125; r = 62 + 26 * ((i * 7) % 5) / 5; x, y = math.sin(a) * r * 1.1, 10 + math.cos(a) * r; h = 12 + 26 * ((i * 11) % 7) / 7; w = 6 + (i % 4); c = shade((0.20, 0.18, 0.20, 1), .9 + .06 * (i % 4))
        if abs(x) < 9: continue
        make_box(f"Tower_{i}", (x, y, h / 2), (w, w, h), c)
        for j in range(5): make_box(f"Tower_{i}_Stub_{j}", (x + (j - 2) * w * .2, y + ((j * 3) % 5 - 2) * w * .18, h + rnd.uniform(.5, 3.4)), (w * .16, w * .2, rnd.uniform(3, 7)), c)
        for j in range(int(h / 4)): (make_box(f"Tower_{i}_Gap_{j}", (x, y - w / 2 - .02, 2 + 4 * j), (w * .7, .1, 1.7), shade(c, .55 if (i + j) % 5 else 1.0) if (i + j) % 9 else FIRE))


def main():
    clear_scene(); ground_(True); sign(); egg(*EGG, birds=False); ruins(); out("ruined_city", gamma=.62)


if __name__ == "__main__": main()
