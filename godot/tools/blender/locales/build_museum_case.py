"""The museum case and the machine in it — vol 4 ch 6, "static electric", draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from
vol4_story_static_electric.json:
  node 31 "A boy whose name is Adam comes to look upon me and read the inscription in
          front of the window. His father holds him back … I sit still because I want to
          look good. If I move it may frighten him away, a monster mother machine such as
          me."
  node 32 "I have no ears and mouth … The museum guards sit in the wings, the attendants
          tell my history and the progress made to my surface restoration."
  node 33 "I sit and I stare back out when all I want to do is tear their progress from my
          skin and coat the walls with the fresh paint of my love."
  and later: "I batter down the door … I tower above them, ten feet above them."
The look follows vol4_museum_case.jpg: the tall glass case on a black plinth in a dim
marble hall, the reading desk before it, lit cases and a guard's chair in each wing, long
banners. THE TEXT SEATS HER; the painting stands her up. The set follows the text: she
sits on a block, 4.1 m high as she sits, about 5 m if she stood ("ten feet above them").
She has no ears and no mouth. Worn yellow paint half cleaned to bare metal: the
restoration.

Hall x -13..13, y -11..9, 10.5 high; the case x -3.3..3.3, y 1.0..6.4, its plinth .75
high, glass to 6.1. The desk is at (0, -.9). Banners carry only a plain gear ring.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

X, YS, YN, H = 13.0, -11.0, 9.0, 10.5
STONE, DARK, FLOORC, BLK, YEL, MET, DK, LITE = (0.68, 0.60, 0.50, 1), (0.40, 0.33, 0.27, 1), (0.60, 0.54, 0.47, 1), (0.16, 0.14, 0.13, 1), (0.78, 0.62, 0.24, 1), (0.58, 0.57, 0.55, 1), (0.24, 0.23, 0.23, 1), (1.0, 0.88, 0.64, 1)


def hall():
    room("Hall", -X, X, YS, YN, H, STONE, FLOORC, (0.52, 0.46, 0.40, 1), {"S": [(0, 0, 4.2, 3.2)], "W": [(-6.5, 0, 3.4, 2.6)], "E": [(-6.5, 0, 3.4, 2.6)]}, base=DARK, t=.5); q = Batch("Marble")
    for i in range(20):
        for j in range(16): q.box(-X + .65 + 1.3 * i, YS + .625 + 1.25 * j, 0, 1.285, 1.235, .008, shade(FLOORC, 1.0 + .10 * ((i + j) % 2) - .04 * ((i * 3 + j) % 4 == 0)))
    q.done()
    for i, (x, y) in enumerate([(sx * 9.0, y) for sx in (-1, 1) for y in (-7.6, -1.6, 4.4)]): bx(f"Pier_{i}", x - .62, x + .62, y - .62, y + .62, 0, H, shade(STONE, .92)); bx(f"Pier_{i}_Foot", x - .74, x + .74, y - .74, y + .74, 0, .55, DARK); bx(f"Pier_{i}_Head", x - .82, x + .82, y - .82, y + .82, H - 1.0, H - .5, shade(STONE, 1.1)); [bx(f"Pier_{i}_Flute_{k}", x - .64 - .02, x + .66, y - .36 + .3 * k, y - .26 + .3 * k, .7, H - 1.2, shade(STONE, .78)) for k in range(3)]
    for sx in (-1, 1): bx(f"Beam_{sx}", sx * 9 - .7, sx * 9 + .7, YS, YN, H - .6, H, shade(STONE, .85))
    [bx(f"CrossBeam_{i}", -X, X, y - .35, y + .35, H - .45, H - .01, shade(STONE, .80)) for i, y in enumerate((-7.6, -1.6, 4.4))]
    for i, (x0, x1) in enumerate(((-7.6, -5.0), (-3.6, -.9), (.9, 3.6), (5.0, 7.6))): [bx(f"Coffer_{i}{j}", x0, x1, y - .9, y + .9, H - .06, H - .01, (0.66, 0.60, 0.52, 1)) for j, y in enumerate((-9.4, -4.6, 1.4, 6.8))]
    bx("BackPanel", -7.6, 7.6, YN - .12, YN, .5, 9.0, (0.30, 0.23, 0.19, 1)); [bx(f"BackPanel_Rib_{i}", -7.6 + 1.9 * i - .06, -7.6 + 1.9 * i + .06, YN - .18, YN - .1, .5, 9.0, (0.24, 0.18, 0.15, 1)) for i in range(9)]; bx("BackPanel_Cap", -7.8, 7.8, YN - .25, YN, 9.0, 9.25, DARK)
    # banners with a plain ring of teeth, no letters
    for i, (x, y) in enumerate(((-6.4, YN - .35), (6.4, YN - .35), (-11.0, YN - .35), (11.0, YN - .35))):
        bx(f"Banner_{i}", x - .8, x + .8, y, y + .05, 3.6, 8.6, (0.26, 0.26, 0.30, 1)); rod(f"Banner_{i}_Rod", (x - .95, y + .02, 8.62), (x + .95, y + .02, 8.62), .035, (0.60, 0.48, 0.28, 1), 8); make_tube(f"Banner_{i}_Ring", [(x + .36 * math.cos(t), y - .02, 6.9 + .36 * math.sin(t)) for t in [math.tau * k / 24 for k in range(25)]], .05, (0.62, 0.56, 0.46, 1), segments=6); [make_rot_box(f"Banner_{i}_Tooth_{k}", (x + .47 * math.cos(k * math.tau / 10), y - .02, 6.9 + .47 * math.sin(k * math.tau / 10)), (.12, .05, .11), (0.62, 0.56, 0.46, 1), pitch=-k * math.tau / 10) for k in range(10)]
    # the way in: great doors standing open on a dim vestibule; doorways to the wings
    bx("Vestibule_Floor", -3, 3, -17, YS, -.12, 0, DARK); bx("Vestibule_End", -3.2, 3.2, -17.2, -17, 0, 5, (0.44, 0.38, 0.32, 1)); [bx(f"Vestibule_Side_{k}", k * 3.0 - .1, k * 3.0 + .1, -17, YS - .5, 0, 5, (0.48, 0.42, 0.35, 1)) for k in (-1, 1)]; bx("Vestibule_Top", -3.2, 3.2, -17, YS - .5, 4.6, 4.8, (0.40, 0.34, 0.30, 1)); [bx(f"Entry_Leaf_{k}", k * 1.62 - .05, k * 1.62 + .05, YS - 2.0, YS - .5, 0, 4.15, (0.32, 0.20, 0.13, 1)) for k in (-1, 1)]; [bx(f"Entry_Case_{k}", k * 1.78 - .18, k * 1.78 + .18, YS, YS + .10, 0, 4.45, DARK) for k in (-1, 1)]; bx("Entry_Case_T", -1.96, 1.96, YS, YS + .12, 4.2, 4.65, DARK)
    for s in (-1, 1):
        a, b = sorted((s * (X + .5), s * (X + 6))); bx(f"Wing_{s}_Floor", a, b, -8.6, -4.4, -.12, 0, FLOORC); bx(f"Wing_{s}_End", *sorted((s * (X + 6), s * (X + 6.2))), -8.8, -4.2, 0, 4, (0.60, 0.50, 0.38, 1)); [bx(f"Wing_{s}_Side_{k}", a, b, y - .1, y + .1, 0, 4, (0.54, 0.46, 0.38, 1)) for k, y in enumerate((-8.7, -4.3))]; bx(f"Wing_{s}_Top", a, b, -8.8, -4.2, 3.8, 4.0, (0.46, 0.40, 0.34, 1)); u = s * X; [bx(f"Wing_{s}_Case_{k}", *sorted((u, u - s * .10)), y - .16, y + .16, 0, 3.6, DARK) for k, y in enumerate((-7.96, -5.04))]; bx(f"Wing_{s}_CaseT", *sorted((u, u - s * .12)), -8.12, -4.88, 3.4, 3.75, DARK)


def case():
    x0, x1, y0, y1, z0, z1 = -3.3, 3.3, 1.0, 6.4, .75, 6.1; bx("Case_Plinth", x0 - .25, x1 + .25, y0 - .25, y1 + .25, 0, .62, BLK); bx("Case_Step", x0 - .7, x1 + .7, y0 - .7, y1 + .7, 0, .12, (0.50, 0.45, 0.40, 1)); bx("Case_Deck", x0 - .32, x1 + .32, y0 - .32, y1 + .32, .62, .75, shade(BLK, 1.5)); bx("Case_Bed", x0 + .1, x1 - .1, y0 + .1, y1 - .1, .75, .79, (0.38, 0.36, 0.34, 1))
    F = (0.44, 0.37, 0.27, 1); [bx(f"Case_Post_{i}", x - .05, x + .05, y - .05, y + .05, z0, z1, F) for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1)))]
    for z in (z0, z1 - .10): [bx(f"Case_Rail_{z:.1f}{i}", *a, z, z + .10, F) for i, a in enumerate(((x0, x1, y0 - .05, y0 + .05), (x0, x1, y1 - .05, y1 + .05), (x0 - .05, x0 + .05, y0, y1), (x1 - .05, x1 + .05, y0, y1)))]
    [bx(f"Case_Glass_{n}_Pane", *a, z0 + .1, z1 - .1, GLASS) for n, a in (("S", (x0 + .05, x1 - .05, y0 - .010, y0 + .010)), ("N", (x0 + .05, x1 - .05, y1 - .010, y1 + .010)), ("W", (x0 - .010, x0 + .010, y0 + .05, y1 - .05)), ("E", (x1 - .010, x1 + .010, y0 + .05, y1 - .05)))]; bx("Case_Lid", x0 - .1, x1 + .1, y0 - .1, y1 + .1, z1, z1 + .22, BLK)
    for i, x in enumerate((-2.2, 0, 2.2)): [bx(f"Case_Light_{i}{j}", x - .5, x + .5, y - .10, y + .10, z1 - .05, z1 + .01, LITE) for j, y in enumerate((1.6, 5.8))]
    # the inscription before the window
    make_rot_box("Desk_Post", (0, -.9, .48), (.46, .30, .96), BLK); bx("Desk_Foot", -.38, .38, -1.18, -.62, 0, .06, shade(BLK, 1.5)); make_rot_box("Desk_Top", (0, -.93, 1.03), (.86, .56, .06), shade(BLK, 1.6), roll=.45); make_rot_box("Desk_Plate", (0, -.945, 1.068), (.74, .44, .012), (0.72, 0.62, 0.42, 1), roll=.45)
    for i in range(7): v = .15 - .05 * i; w = .60 - (.18 if i in (0, 6) else .04 * (i % 2)); make_rot_box(f"Desk_Line_{i}", (0, -.948 + v * math.cos(.45), 1.076 + v * math.sin(.45)), (w, .014 if i else .03, .006), (0.26, 0.20, 0.13, 1), roll=.45)
    P = [(-4.6, -.6), (-2.6, -2.1), (2.6, -2.1), (4.6, -.6)]       # the rope that keeps the boy back is open in the middle, at the desk
    for i, (x, y) in enumerate(P): make_lathe(f"Stanchion_{i}", (x, y, 0), [(0, 0), (.16, 0), (.16, .03), (.03, .06), (.025, .92), (.05, .95), (.045, 1.02), (0, 1.03)], (0.66, 0.52, 0.28, 1), segments=14)
    for i, (a, b) in enumerate(((P[0], P[1]), (P[2], P[3]))): make_tube(f"Rope_{i}", catenary((*a, .90), (*b, .90), .22), .022, (0.42, 0.12, 0.12, 1), segments=7)


def machine():
    # she sits on a block, hands on her knees, looking out over the desk. South is her front.
    R = random.Random(4); P = lambda i: (YEL, MET, YEL, shade(YEL, .82), MET)[i % 5]; z0 = .79
    bx("Her_Block", -1.15, 1.15, 3.3, 5.1, z0, z0 + 1.15, (0.46, 0.42, 0.38, 1)); z = z0 + 1.15
    loft("Her_Pelvis", [[(x * w, y, zz) for x, y in ((-.62, 3.35), (.62, 3.35), (.70, 3.9), (.55, 4.45), (-.55, 4.45), (-.70, 3.9))] for w, zz in ((.85, z), (1.0, z + .20), (.80, z + .50))], MET); make_lathe("Her_Waist", (0, 3.95, z + .45), [(0, 0), (.40, 0), (.34, .10), (.42, .18), (.34, .27), (.42, .36), (.36, .45), (0, .45)], DK, segments=18); [make_tube(f"Her_Hose_{i}", [(sx * .30, 3.72, z + .30), (sx * .52, 3.62, z + .62), (sx * .42, 3.68, z + .98)], .035, DK, segments=6) for i, sx in enumerate((-1, 1, -.55, .55))]
    loft("Her_Chest", [[(sx * w, y_, zz) for sx, y_ in ((-1, yb), (-.86, yf), (-.32, yf - .10), (.32, yf - .10), (.86, yf), (1, yb), (.7, yb + .34), (-.7, yb + .34))] for zz, w, yf, yb in ((z + .85, .48, 3.62, 4.05), (z + 1.15, .74, 3.34, 4.05), (z + 1.62, .92, 3.26, 4.05), (z + 1.95, .84, 3.42, 4.08), (z + 2.05, .50, 3.66, 4.05))], YEL)
    [make_rot_box(f"Her_Chest_Seam_{i}", (0, 3.20 + .02 * i, z + 1.25 + .24 * i), (1.0 - .1 * i, .05, .03), DK) for i in range(3)]; make_cyl("Her_Core", (0, 3.19, z + 1.48), .19, .10, DK, axis="Y", segments=20); make_cyl("Her_Core_Lens", (0, 3.13, z + 1.48), .13, .04, (0.86, 0.66, 0.36, 1), axis="Y", segments=18)
    for i in range(16): make_rot_box(f"Her_Worn_{i}", (R.uniform(-.62, .62), 3.205 + .10 * R.random(), z + R.uniform(1.15, 1.75)), (R.uniform(.08, .26), .05, R.uniform(.05, .20)), MET if i % 3 else shade(YEL, .7), pitch=R.uniform(-.5, .5))
    make_lathe("Her_Neck", (0, 3.86, z + 2.0), [(0, 0), (.24, 0), (.16, .06), (.18, .12), (.14, .18), (.17, .25), (.14, .32), (0, .32)], DK, segments=16); make_blob("Her_Head", (0, 3.80, z + 2.62), .33, YEL, noise=0, squash=1.18, rings=12, segments=20); make_soft_box("Her_Brow", (0, 3.55, z + 2.76), (.46, .16, .11), shade(YEL, .8), round=.4); [(make_cyl(f"Her_Eye_{k}_Ring", (k * .125, 3.49, z + 2.63), .085, .09, DK, axis="Y", segments=18), make_cyl(f"Her_Eye_{k}", (k * .125, 3.44, z + 2.63), .058, .03, LITE, axis="Y", segments=16)) for k in (-1, 1)]; make_soft_box("Her_Face", (0, 3.55, z + 2.42), (.30, .14, .24), MET, round=.45); bx("Her_Crown_Seam", -.012, .012, 3.5, 4.1, z + 2.99, z + 3.015, DK)      # no ears, no mouth
    for k in (-1, 1):
        S, E, W = (k * 1.12, 3.90, z + 1.68), (k * 1.34, 3.62, z + .74), (k * .98, 2.62, z + .62); ball(f"Her_Shoulder_{k}", *S, .36, YEL, squash=.95); make_soft_box(f"Her_Pauldron_{k}", (k * 1.18, 3.88, z + 1.92), (.62, .70, .26), P(k + 3), round=.45, yaw=0)
        make_tube(f"Her_UpperArm_{k}", [S, tuple((a + b) / 2 for a, b in zip(S, E)), E], .17, DK, segments=12); make_tube(f"Her_UpperArm_{k}_Shell", [tuple(a + (b - a) * t for a, b in zip(S, E)) for t in (.30, .55, .80)], .23, YEL if k > 0 else MET, segments=12); ball(f"Her_Elbow_{k}", *E, .20, MET); make_tube(f"Her_Forearm_{k}", [E, W], .13, DK, segments=12); make_tube(f"Her_Forearm_{k}_Shell", [tuple(a + (b - a) * t for a, b in zip(E, W)) for t in (.15, .5, .85)], .205, YEL if k < 0 else shade(YEL, .85), segments=12); ball(f"Her_Wrist_{k}", *W, .12, DK)
        make_soft_box(f"Her_Palm_{k}", (k * .94, 2.40, z + .58), (.30, .34, .14), MET, round=.35)
        for f in range(4): xx = k * .94 + (-.11 + .073 * f); make_tube(f"Her_Finger_{k}{f}", [(xx, 2.26, z + .60), (xx, 2.10, z + .56), (xx, 2.02, z + .44), (xx, 2.03, z + .34)], .034, DK if f % 2 else MET, segments=7)
        make_tube(f"Her_Thumb_{k}", [(k * .80, 2.46, z + .58), (k * .72, 2.34, z + .50), (k * .70, 2.24, z + .42)], .038, MET, segments=7)
        HP, K, A = (k * .52, 3.78, z + .24), (k * .84, 2.24, z + .20), (k * .84, 2.30, z0 + .30); make_tube(f"Her_Thigh_{k}", [HP, K], .20, DK, segments=12); make_tube(f"Her_Thigh_{k}_Shell", [tuple(a + (b - a) * t for a, b in zip(HP, K)) for t in (.22, .5, .84)], .29, YEL if k > 0 else MET, segments=14); make_cyl(f"Her_Knee_{k}", K, .27, .52, MET, axis="X", segments=20); make_cyl(f"Her_Knee_{k}_Cap", (K[0] + k * .28, K[1], K[2]), .16, .06, DK, axis="X", segments=16); make_soft_box(f"Her_KneePlate_{k}", (K[0], K[1] - .22, K[2]), (.42, .18, .44), YEL, round=.4)
        make_tube(f"Her_Shin_{k}", [K, A], .17, DK, segments=12); make_tube(f"Her_Shin_{k}_Shell", [tuple(a + (b - a) * t for a, b in zip(K, A)) for t in (.28, .55, .88)], .25, shade(YEL, .9) if k < 0 else MET, segments=14); [rod(f"Her_Piston_{k}{q}", (k * .84 + q * .17, 2.50, z + .05), (k * .84 + q * .17, 2.48, z0 + .24), .035, STEEL, 8) for q in (-1, 1)]; loft(f"Her_Foot_{k}", [[(k * .84 + sx * w, y_, zz) for sx, y_ in ((-1, 2.72), (-1, 1.86), (-.6, 1.58), (.6, 1.58), (1, 1.86), (1, 2.72))] for zz, w in ((z0, .32), (z0 + .16, .30), (z0 + .32, .20))], YEL if k > 0 else MET); ball(f"Her_Ankle_{k}", *A, .19, DK)
    # the restorers' things on the bed of the case
    make_cyl("Restorer_Tin", (2.35, 2.2, z0 + .10), .09, .20, YEL, segments=14); rod("Restorer_Brush", (2.1, 2.05, z0 + .015), (2.32, 1.92, z0 + .02), .012, (0.52, 0.36, 0.22, 1)); make_soft_box("Restorer_Cloth", (2.55, 2.55, z0 + .03), (.34, .26, .06), (0.80, 0.77, 0.70, 1), yaw=.4, round=.5); [rod(f"Restorer_Lamp_{i}", a, b, .018, DK, 7) for i, (a, b) in enumerate((((-2.6, 2.3, z0), (-2.6, 2.3, z0 + 1.7)), ((-2.85, 2.15, z0), (-2.6, 2.3, z0 + .5)), ((-2.35, 2.15, z0), (-2.6, 2.3, z0 + .5)), ((-2.6, 2.6, z0), (-2.6, 2.3, z0 + .5))))]; make_taper_cyl("Restorer_Lamp_Head", (-2.5, 2.42, z0 + 1.76), .14, .07, .20, DK, segments=14)


def wings():
    from _props.furniture import make_chair
    for s in (-1, 1):
        make_chair(f"Guard_Chair_{s}", s * 6.6, 2.3, yaw=math.pi + s * .30, wood=(0.36, 0.20, 0.14, 1), z0=0)
        for i, (x, y, w, d) in enumerate(((s * 6.6, 7.6, 1.7, .9), (s * 11.6, 6.2, 1.5, 1.2), (s * 11.6, 1.2, 1.5, 1.2), (s * 11.6, -2.4, 1.3, 1.1), (s * 5.4, -8.6, 1.5, 1.0))):
            n = f"Show_{s}{i}"; bx(f"{n}_Base", x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0, .85, (0.28, 0.21, 0.17, 1)); bx(f"{n}_Bed", x - w / 2 + .03, x + w / 2 - .03, y - d / 2 + .03, y + d / 2 - .03, .85, .90, (0.90, 0.78, 0.56, 1)); bx(f"{n}_Top", x - w / 2, x + w / 2, y - d / 2, y + d / 2, 2.25, 2.42, (0.28, 0.21, 0.17, 1)); bx(f"{n}_Light", x - w / 2 + .1, x + w / 2 - .1, y - .1, y + .1, 2.21, 2.25, LITE); [bx(f"{n}_Post_{k}", x + a * (w / 2 - .025) - .025, x + a * (w / 2 - .025) + .025, y + c * (d / 2 - .025) - .025, y + c * (d / 2 - .025) + .025, .85, 2.25, (0.44, 0.35, 0.22, 1)) for k, (a, c) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
            [bx(f"{n}_Glass_{k}_Pane", *q, .92, 2.24, GLASS) for k, q in enumerate(((x - w / 2 + .05, x + w / 2 - .05, y - d / 2 + .02, y - d / 2 + .035), (x - w / 2 + .05, x + w / 2 - .05, y + d / 2 - .035, y + d / 2 - .02), (x - w / 2 + .02, x - w / 2 + .035, y - d / 2 + .05, y + d / 2 - .05), (x + w / 2 - .035, x + w / 2 - .02, y - d / 2 + .05, y + d / 2 - .05)))]
            C = (YEL, MET, (0.62, 0.40, 0.24, 1))[i % 3]
            if i % 3 == 0: make_cyl(f"{n}_Wheel", (x, y, 1.48), .40, .10, C, axis="Y", segments=22); [make_rot_box(f"{n}_Wheel_Tooth_{k}", (x + .44 * math.cos(k * math.tau / 14), y, 1.48 + .44 * math.sin(k * math.tau / 14)), (.10, .10, .09), C, pitch=-k * math.tau / 14) for k in range(14)]; make_cyl(f"{n}_Wheel_Hub", (x, y, 1.48), .12, .24, DK, axis="Y", segments=14); bx(f"{n}_Wheel_Foot", x - .25, x + .25, y - .14, y + .14, .90, 1.06, DK)
            elif i % 3 == 1: bx(f"{n}_Foot", x - .2, x + .2, y - .2, y + .2, .90, .98, DK); make_tube(f"{n}_Arm", [(x, y, .96), (x, y, 1.40)], .10, C, segments=12); make_soft_box(f"{n}_Palm", (x, y, 1.50), (.26, .14, .26), C, round=.3); [make_tube(f"{n}_Finger_{k}", [(x - .09 + .06 * k, y, 1.60), (x - .10 + .068 * k, y - .02, 1.78), (x - .10 + .072 * k, y - .07, 1.92)], .026, DK, segments=6) for k in range(4)]
            else: make_lathe(f"{n}_Boiler", (x, y, .90), [(0, 0), (.26, 0), (.30, .12), (.30, .62), (.20, .78), (.08, .84), (.08, 1.0), (0, 1.0)], C, segments=20); [make_tube(f"{n}_Boiler_Pipe_{k}", [(x + k * .28, y, 1.1), (x + k * .42, y, 1.2), (x + k * .42, y, 1.55), (x + k * .10, y, 1.76)], .03, DK, segments=7) for k in (-1, 1)]
    for s in (-1, 1): make_soft_box(f"Hall_Bench_{s}", (s * 4.8, -5.2, .42), (2.0, .55, .10), (0.34, 0.16, 0.13, 1), round=.3); [bx(f"Hall_Bench_{s}_Leg_{k}", s * 4.8 + k * .8 - .05, s * 4.8 + k * .8 + .05, -5.42, -4.98, 0, .38, DK) for k in (-1, 1)]
    for i, (x, y) in enumerate(((-9, -.95), (9, -.95), (-9, -6.95), (9, -6.95))): make_taper_cyl(f"PierLamp_{i}", (x, y + .13 if y > -3 else y + .13, 3.6), .20, .12, .34, LITE, segments=14)


def main(): clear_scene(); hall(); case(); machine(); wings(); out("museum_case", gamma=.75)


if __name__ == "__main__": main()
