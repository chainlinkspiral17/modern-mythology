"""The time pod, the egg, inside — vol 3 (and vol 4 ch 9), draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
meld_seam_2_3.json:
  node 14 "Inside the pod it was quiet the way the inside of an egg is quiet. One
          seat, one button, the instruments breathing their green lights."
  node 16 "On the floor of the pod, against the riveted seam, lay a feather.
          Blue-grey, long as a hand."
meld_kaleidoscope_e.json (vol 4):
  node 7  "Rivets around the rim. Thick glass."
  node 11 "Through the glass, a room on a top floor."
  node 21 "Jack puts his hand flat on the glass." (so the porthole is in reach)
vol3_ch1_boy_from_pasadena.json:
  node 13 "built his egg with a team of other young, passionate like-minded
          scientists … sealed himself inside … dared himself to push a button" —
          1940s: brass, steel, Bakelite, dials.
The look follows the painting (vol3_meld_time_pod_interior.jpg): riveted ribs, the
porthole behind the seat, a bank of green dials on either side.
The same egg lies in the street in build_ruined_city.py / build_pod_street_dawn.py
(egg() there): 3.1 m across and 3.7 m high outside, 2.8 and 3.4 inside.

The egg's axis is at (0, 0); the grating floor at z 0, radius 1.22; the porthole in
the north wall, its middle at z 1.62; the hatch in the south.
NEXT (draft 2): what is seen through the glass (dark now; the hospital room, the
street): the game can put it there.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_soft_box, make_tube, make_lathe, make_blob
from _props.stage_kit import *
from _props.stage_kit_b import *

BRASS, STEELD, IRON, LEATHER, GREEN, BAKE = (0.46, 0.34, 0.20, 1), (0.34, 0.31, 0.27, 1), (0.20, 0.18, 0.17, 1), (0.34, 0.19, 0.11, 1), (0.40, 1.0, 0.50, 1), (0.10, 0.08, 0.07, 1)
PZ, PR = 1.62, .50                                        # the porthole


def radius(z, grow=0.0):
    """the inside of the egg: widest a little under the middle, from z -0.55 to 2.85"""
    m = 1.02; h = (2.85 - m) if z > m else (m + .55); return (1.40 + grow) * math.sqrt(max(0.0, 1 - ((z - m) / (h + grow)) ** 2))


def Q(a, z, d=0.0):
    """a point on the inner skin: a = 0 north, + east; d metres in from it"""
    r = radius(z) - d; return (math.sin(a) * r, math.cos(a) * r, z)


def shell():
    n = 36; zs = [-.53, -.40, -.2, .02, .28, .54, .80, 1.02, 1.12, 1.37, 1.62, 1.87, 2.12, 2.32, 2.50, 2.64, 2.75, 2.82, 2.845]
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
            mid = Q((a + b) / 2, (z0 + z1) / 2)
            if mid[1] > 0 and math.hypot(mid[0], mid[2] - PZ) < PR + .02: continue
            def P(q, z, o): r = max(.01, radius(z) + o); return (math.sin(q) * r, math.cos(q) * r, z)
            loft(f"Shell_{i // 9}_Stock_{i}_{j}", [[P(a, z0, 0), P(b, z0, 0), P(b, z1, 0), P(a, z1, 0)], [P(a, z0, .12), P(b, z0, .12), P(b, z1, .12), P(a, z1, .12)]], shade(BRASS if (i // 3 + j // 5) % 2 else (0.41, 0.33, 0.22, 1), .92 + .05 * ((i * 5 + j * 3) % 4)))
    make_cyl("Shell_Cap", (0, 0, 2.87), .30, .08, IRON, segments=18); make_lathe("Shell_Crown", (0, 0, 2.62), [(0, 0), (.16, 0), (.20, .05), (.20, .16), (0, .16)], IRON, segments=18); make_lathe("Shell_Crown_Lamp", (0, 0, 2.565), [(0, 0), (.09, .01), (.12, .06), (0, .06)], (0.85, 0.95, 0.70, 1), segments=14)
    riv = Batch("Rivets_all")
    for k in range(12):                                      # the ribs and their rivets
        a = math.tau * (k + .5) / 12
        if abs(math.sin(a)) < .45 and math.cos(a) > 0:       # the two beside the porthole start above and below it
            spans = [[z for z in zs if z < .82], [z for z in zs if z > 2.4]]
        else: spans = [zs]
        for s, span in enumerate(spans):
            rr = []
            for z in span: c, d = math.cos(a), math.sin(a); r = max(.03, radius(z)); w = .045; rr.append([(d * (r + .02) - c * w, c * (r + .02) + d * w, z), (d * (r + .02) + c * w, c * (r + .02) - d * w, z), (d * (r - .055) + c * w, c * (r - .055) - d * w, z), (d * (r - .055) - c * w, c * (r - .055) + d * w, z)])
            loft(f"Rib_{k}_{s}", rr, IRON)
        for i in range(24):
            z = -.05 + .118 * i
            for u in (-.10, .10):
                if radius(z) < .25: continue
                p = Q(a + u / radius(z), z, .012)
                if p[1] > 0 and math.hypot(p[0], z - PZ) < PR + .18: continue
                riv.bush(p[0], p[1], z - .013, .019, .026, shade(BRASS, 1.25), 6)
    for z in (.30, 2.12):                                    # the seams that run round
        pts = [Q(math.tau * i / 48, z, .01) for i in range(49)]; make_tube(f"Seam_{z}", pts, .028, IRON, segments=6)
        for i in range(60): a = math.tau * (i + .5) / 60; [(lambda p: riv.bush(p[0], p[1], z + dz - .013, .018, .025, shade(BRASS, 1.25), 6))(Q(a, z + dz, .012)) for dz in (-.075, .075)]
    ry = radius(PZ)                                          # the porthole: a thick rim, bolts, a deep pane, the dark outside
    def ring(name, r0, r1, y0, y1, col, n=40): loft(name, [[(math.cos(t) * r0, y0, PZ + math.sin(t) * r0), (math.cos(t) * r1, y0, PZ + math.sin(t) * r1), (math.cos(t) * r1, y1, PZ + math.sin(t) * r1), (math.cos(t) * r0, y1, PZ + math.sin(t) * r0)] for t in [math.tau * k / n for k in range(n)]], col, closed=True)
    ring("Porthole_Rim", PR - .02, PR + .19, ry - .20, ry + .10, IRON); ring("Porthole_Bead", PR - .05, PR + .02, ry - .235, ry - .16, BRASS)
    for i in range(20): t = math.tau * (i + .5) / 20; make_cyl(f"Porthole_Bolt_Stock_{i}", (math.cos(t) * (PR + .10), ry - .215, PZ + math.sin(t) * (PR + .10)), .026, .04, shade(BRASS, 1.3), axis="Y", segments=6)
    make_cyl("Porthole_Glass", (0, ry - .09, PZ), PR, .05, (0.40, 0.52, 0.60, .30), axis="Y", segments=40); make_cyl("Porthole_Dark", (0, ry + .75, PZ), 1.3, .05, (0.03, 0.04, 0.06, 1), axis="Y", segments=24)
    # the hatch he sealed himself in by, in the south wall
    for nm, r0, c, d in (("Rim", .56, IRON, .02), ("Leaf", .49, STEELD, .06)):
        pts = []
        for i in range(28): t = math.tau * i / 28; u, v = math.cos(t) * r0, math.sin(t) * r0 * 1.25; z = 1.12 + v; pts.append((u, -max(.4, radius(z)) + d, z))
        loft(f"Hatch_{nm}", [pts, [(x, y + .05, z) for x, y, z in pts]], c)
    make_tube("Hatch_Wheel", [(math.cos(math.tau * i / 24) * .17, -1.21, 1.12 + math.sin(math.tau * i / 24) * .17) for i in range(25)], .018, BRASS, segments=8); [rod(f"Hatch_Spoke_{i}", (0, -1.21, 1.12), (math.cos(i * math.tau / 3) * .17, -1.21, 1.12 + math.sin(i * math.tau / 3) * .17), .012, BRASS) for i in range(3)]; rod("Hatch_Hub", (0, -1.36, 1.12), (0, -1.19, 1.12), .035, BRASS, 10)
    for i in range(6): t = math.tau * (i + .5) / 6; z = 1.12 + math.sin(t) * .66; x = math.cos(t) * .53; make_box(f"Hatch_Dog_{i}", (x, -math.sqrt(max(.01, radius(z) ** 2 - x * x)) + .07, z), (.10, .07, .06), BRASS)
    riv.done()
    make_cyl("Floor_Plate", (0, 0, -.03), 1.24, .06, IRON, segments=40)
    for i in range(23): y = -1.1 + .1 * i; w = math.sqrt(max(0, 1.2 ** 2 - y * y)); bx(f"Floor_Grate_Stock_{i}", -w, w, y - .012, y + .012, 0, .022, STEELD)
    rod("Floor_Rim", (0, 0, -.06), (0, 0, -.05), .02, IRON); make_tube("Floor_Kerb", [(math.sin(math.tau * i / 40) * 1.23, math.cos(math.tau * i / 40) * 1.23, .02) for i in range(41)], .035, IRON, segments=6)


def dial(name, a, z, r, d=.10, needle=.6):
    """a round gauge that breathes green, standing off the wall on its panel, facing the seat"""
    p = Q(a, z, d); f = lambda u, v, o: (p[0] * (1 - o) + math.cos(a) * u, p[1] * (1 - o) - math.sin(a) * u, z + v); k = 18; ln = math.hypot(p[0], p[1]); o = .03 / ln
    for nm, rr, c, o0, o1 in (("Case", r * 1.18, BRASS, -o, o), ("Face", r, (0.05, 0.13, 0.07, 1), o, o * 1.25)): loft(f"{name}_{nm}", [[f(math.cos(math.tau * i / k) * rr, math.sin(math.tau * i / k) * rr, q) for i in range(k)] for q in (o0, o1)], c)
    q = o * 1.5
    for i in range(9): t = math.pi * (1.25 - 1.5 * i / 8); loft(f"{name}_Tick_{i}", [[f(math.cos(t) * r * s + math.sin(t) * w, math.sin(t) * r * s - math.cos(t) * w, qq) for s, w in ((.72, -.004), (.90, -.004), (.90, .004), (.72, .004))] for qq in (o * 1.2, q)], GREEN)
    t = math.pi * (1.25 - 1.5 * needle); loft(f"{name}_Needle", [[f(math.cos(t) * r * s + math.sin(t) * w, math.sin(t) * r * s - math.cos(t) * w, qq) for s, w in ((-.15, -.008), (.80, -.003), (.80, .003), (-.15, .008))] for qq in (o * 1.3, q * 1.1)], GREEN)


def banks():
    """a bank of instruments either side of the seat, on panels that follow the wall"""
    for s in (-1, 1):
        def panel(nm, a0, a1, z0, z1, d, col):
            n = 5; loft(nm, [[Q(s * (a0 + (a1 - a0) * i / n), z, dd) for z, dd in ((z0, -.02), (z0, d), ((z0 + z1) / 2, d), (z1, d), (z1, -.02))] for i in range(n + 1)], col)
        S = "W" if s < 0 else "E"; panel(f"Bank_{S}_Upper", .80, 1.62, 1.22, 2.04, .085, STEELD); panel(f"Bank_{S}_Desk", .74, 1.70, .72, 1.04, .30, IRON); panel(f"Bank_{S}_Lower", .80, 1.62, .12, .62, .14, STEELD)
        for i, (a, z, r, k) in enumerate(((.94, 1.76, .105, .3), (1.20, 1.66, .15, .7), (1.47, 1.79, .095, .5), (.96, 1.42, .085, .8), (1.47, 1.45, .11, .2))): dial(f"Dial_{S}_{i}", s * a, z, r, needle=k)
        L = Batch(f"Lights_{S}"); K = Batch(f"Knobs_{S}")
        for i in range(7): p = Q(s * (1.10 + .045 * i), 1.38, .095); L.box(p[0], p[1], 1.36, .030, .030, .038, GREEN if i % 3 else shade(GREEN, .5), yaw=-s * (1.1 + .045 * i))
        for i in range(5): p = Q(s * (.84 + .16 * i), 1.97, .095); L.bush(p[0], p[1], 1.95, .017, .034, GREEN, 8)
        for i in range(8):
            a = s * (.82 + .115 * i)
            for j, d in enumerate((.25, .15)): p = Q(a, 1.045, d); K.cone(p[0], p[1], 1.035, .021, .045 if j else .07, BAKE if (i + j) % 3 else (0.50, 0.12, 0.08, 1), 8, r1=.016)
        for i in range(4): p = Q(s * (.92 + .2 * i), .40, .145); K.box(p[0], p[1], .32, .16, .03, .16, BAKE, yaw=-s * (.92 + .2 * i)); L.box(p[0] * .985, p[1] * .985, .39, .05, .03, .02, GREEN, yaw=-s * (.92 + .2 * i))
        L.done(); K.done()
        for i, (a, b) in enumerate(((.70, .40), (1.76, .55))): make_tube(f"Pipe_{S}_{i}", [Q(s * a, .03, .07), Q(s * a, .9, .06), Q(s * a, 1.9, .06), Q(s * (a + (.12 if i else -.10)), 2.25, .06), Q(s * (a + (.2 if i else -.16)), 2.55, .06)], .028, BRASS, segments=8); [make_tube(f"Pipe_{S}_{i}_Collar_{z}", [Q(s * a, z - .02, .06), Q(s * a, z + .02, .06)], .042, IRON, segments=8) for z in (.45, 1.2, 1.7)]
        p = Q(s * 2.15, .42, .26); make_cyl(f"Cylinder_{S}", (p[0], p[1], .40), .13, .78, (0.30, 0.36, 0.28, 1), segments=16); make_blob(f"Cylinder_{S}_Dome", (p[0], p[1], .79), .13, (0.30, 0.36, 0.28, 1), noise=0, squash=.6, rings=8, segments=16); make_cyl(f"Cylinder_{S}_Valve", (p[0], p[1], .91), .03, .10, BRASS, segments=8); make_tube(f"Cylinder_{S}_Hose", [(p[0], p[1], .95), Q(s * 2.1, 1.15, .10), Q(s * 1.9, 1.3, .07), Q(s * 1.76, 1.2, .07)], .016, BAKE)
        rod(f"Cylinder_{S}_Strap", (p[0], p[1], .5), (p[0], p[1], .54), .14, IRON, 16)


def seat():
    """the one seat, facing south, its back to the glass; the one button on its east arm"""
    y = .10
    make_cyl("Seat_Post", (0, y, .17), .10, .34, IRON, segments=14); make_cyl("Seat_Foot", (0, y, .035), .26, .06, IRON, segments=20); bx("Seat_Pan", -.29, .29, y - .29, y + .27, .32, .38, IRON); make_soft_box("Seat_Cushion", (0, y - .02, .45), (.60, .58, .17), LEATHER, round=.3, puff=.08)
    make_rot_box("Seat_BackPlate", (0, y + .37, .82), (.60, .05, .86), IRON, roll=-.14)
    for i, z in enumerate((.62, .86, 1.10)): make_soft_box(f"Seat_Back_{i}", (0, y + .275 + .034 * i, z), (.56, .13, .25), shade(LEATHER, 1.05 - .05 * i), round=.35, puff=.1)
    make_soft_box("Seat_HeadRest", (0, y + .39, 1.34), (.34, .11, .20), LEATHER, round=.4)
    for s in (-1, 1): rod(f"Seat_ArmPost_{s:+d}", (s * .36, y - .18, .34), (s * .36, y - .18, .66), .022, BRASS); rod(f"Seat_ArmPostB_{s:+d}", (s * .36, y + .24, .34), (s * .36, y + .27, .66), .022, BRASS); bx(f"Seat_ArmIron_{s:+d}", min(s * .27, s * .40), max(s * .27, s * .40), y - .2, y - .16, .33, .37, IRON); bx(f"Seat_ArmIronB_{s:+d}", min(s * .27, s * .40), max(s * .27, s * .40), y + .22, y + .26, .33, .37, IRON); make_soft_box(f"Seat_Arm_{s:+d}", (s * .36, y + .02, .685), (.10, .56, .07), LEATHER, round=.35)
    x = .37; bx("Button_Box", x - .075, x + .075, y - .44, y - .22, .56, .72, IRON); make_cyl("Button_Collar", (x, y - .33, .73), .058, .03, BRASS, segments=20); make_cyl("Button", (x, y - .33, .757), .040, .035, (0.72, 1.0, 0.76, 1), segments=20); make_tube("Button_Cable", [(x, y - .33, .56), (x + .03, y - .30, .30), (x + .25, y - .2, .06), (.95, -.15, .03)], .014, BAKE)
    for s in (-1, 1): make_tube(f"Seat_Strap_{s:+d}", [(s * .16, y + .28, 1.18), (s * .17, y + .20, .95), (s * .20, y + .16, .60), (s * .31, y + .02, .52), (s * .36, y - .12, .30)], .016, (0.50, 0.42, 0.28, 1), segments=6)


def feather():
    """blue-grey, long as a hand, on the floor against the seam"""
    p = (-.30, -.98); a = .30; C = (0.50, 0.62, 0.78, 1); f = lambda t, w, z: (p[0] + math.cos(a) * t - math.sin(a) * w, p[1] + math.sin(a) * t + math.cos(a) * w, .050 + z)
    rr = [[f(t, -w, .004), f(t, 0, .012 + h), f(t, w, .004), f(t, 0, h)] for t, w, h in ((-.03, .003, .0), (.02, .012, .004), (.07, .024, .010), (.12, .025, .012), (.16, .015, .010), (.185, .003, .004))]; loft("Feather", rr, C); make_tube("Feather_Quill", [f(-.06, 0, .004), f(.05, 0, .012), f(.17, 0, .018)], .0025, (0.82, 0.82, 0.78, 1), segments=5)


def main():
    clear_scene(); shell(); banks(); seat(); feather(); out("time_pod", gamma=.62)


if __name__ == "__main__": main()
