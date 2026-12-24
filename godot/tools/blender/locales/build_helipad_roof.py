"""The hospital roof with the helicopter — vol 3 ch 17, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch17_pulp_earthman.json:
  node 20 "Outside the great machines have stopped. Jack goes to the real window,
          past the lake still flickering with its birds, and pulls back the curtain
          and the pink is going out of the sky. It is morning."
  node 21 "On the roof below a machine sits with its long blades drooping and its
          lights gone dark, and two of the figures in green sit on its runner in
          the cold sharing a cigarette"
vol3_ch8_pulp_the_catwalk.json: "On a near roof a vent breathes steam up into the
          dark"; "Towers of lit windows … between the towers the machines … setting
          themselves down soft on the rooftops."
vol3_ch5_md_anderson.json: "MD Anderson · now · Houston", the ward on the "top floor".
The look follows the painting (vol3_pulp_helipad_dawn.jpg): window frame, wet roof,
machine, city at first light. The painting looks out level and shows hills; the
text looks DOWN on the roof, and Houston is flat, so the window stands 7 m above
the pad and there are no hills. The two in green are not built.

The roof x -4..34, y -16..16 at z 0; the pad's middle and the helicopter at
(15, 0). The tower with Jack's window is on the west; his room is x -8.6..-4.2,
y -3..2, floor z 6.4. The street is 40 m down.
NEXT (draft 2): the whole of the hospital room behind him (it has its own painting).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_soft_box, make_tube, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import *

ROOF, PAD, CONC, PANEL, DK, WHITE = (0.36, 0.37, 0.39, 1), (0.28, 0.29, 0.31, 1), (0.56, 0.54, 0.52, 1), (0.62, 0.61, 0.60, 1), (0.20, 0.22, 0.25, 1), (0.80, 0.80, 0.78, 1)
X0, X1, YS, YN, FZ, WX = -4.0, 34.0, -16.0, 16.0, 6.4, -4.2


def roof():
    bx("Roof_Slab", X0, X1, YS, YN, -.5, 0, ROOF); bx("Block_Below", X0 + .1, X1 - .1, YS + .1, YN - .1, -40, -.5, PANEL)
    for i in range(11): z = -3.4 - 3.5 * i; bx(f"Block_Band_{i}", X0 + .05, X1 - .02, YS + .04, YN - .04, z - 1.7, z, DK)
    for nm, a in (("S", (X0, X1, YS, YS + .35)), ("N", (X0, X1, YN - .35, YN)), ("E", (X1 - .35, X1, YS, YN))): bx(f"Parapet_{nm}", *a, 0, .85, CONC); bx(f"Parapet_{nm}_Cap", a[0] - .05, a[1] + .05, a[2] - .05, a[3] + .05, .85, .93, shade(CONC, 1.2))
    for i in range(6): x = 1.5 + 6 * i; bx(f"RoofJoint_Stock_{i}", x - .02, x + .02, YS + .35, YN - .35, 0, .006, shade(ROOF, .7)); 
    for i in range(5): y = -12.5 + 6 * i; bx(f"RoofJointY_Stock_{i}", X0, X1 - .35, y - .02, y + .02, 0, .006, shade(ROOF, .7))
    # the pad: a raised square, a ring and a cross painted on it, lights round its edge, a ramp
    bx("Pad", 6.5, 23.5, -8.5, 8.5, 0, .28, PAD); 
    def ring(nm, r0, r1, c, z0=.28, z1=.288, n=64): loft(nm, [[(15 + math.cos(t) * r0, math.sin(t) * r0, z0), (15 + math.cos(t) * r1, math.sin(t) * r1, z0), (15 + math.cos(t) * r1, math.sin(t) * r1, z1), (15 + math.cos(t) * r0, math.sin(t) * r0, z1)] for t in [math.tau * k / n for k in range(n)]], c, closed=True)
    ring("Pad_Ring", 6.0, 6.4, WHITE); [bx(f"Pad_Edge_{i}", *a, .28, .286, WHITE) for i, a in enumerate(((6.7, 23.3, -8.3, -8.05), (6.7, 23.3, 8.05, 8.3), (6.7, 6.95, -8.05, 8.05), (23.05, 23.3, -8.05, 8.05)))]
    bx("Pad_Cross_A", 14.2, 15.8, -4.2, 4.2, .28, .287, (0.62, 0.20, 0.18, 1)); bx("Pad_Cross_B", 10.8, 19.2, -.8, .8, .28, .286, (0.62, 0.20, 0.18, 1))
    for i in range(20):
        a, b = (-1, 1)[i % 2], -7.8 + 3.9 * (i // 4); x, y = ((15 + a * 8.35, b) if (i // 2) % 2 else (15 + b * 1.04, a * 8.35)); make_cyl(f"Pad_Light_{i}", (x, y, .34), .10, .12, DK, segments=10); ball(f"Pad_Light_{i}_Lens", x, y, .42, .085, (1.0, .74, .32, 1))
    for y0, y1 in ((-8.5, 8.5),): plate("Pad_Ramp", [(4.6, -1.6, .02), (6.5, -1.6, .27), (6.5, 1.6, .27), (4.6, 1.6, .02)], .04, shade(PAD, 1.2))
    for i, (x, y, a, b) in enumerate(((3.0, -9.5, 1.9, 1.0), (4.6, 5.0, 1.2, 2.4), (11.5, -5.6, 2.4, 1.0), (19.5, 5.4, 1.6, 1.2), (26.5, -3, 1.4, 3.0), (17, -11.5, 3.4, 1.0), (9, 11.5, 3.0, 1.2))): z = .28 if 6.5 < x < 23.5 and abs(y) < 8.5 else 0; loft(f"Wet_{i}", [[(x + math.cos(t) * a * (1 + .2 * math.sin(3 * t + i)), y + math.sin(t) * b * (1 + .16 * math.cos(2 * t + i)), zz) for t in [math.tau * k / 20 for k in range(20)]] for zz in (z, z + .010)], (0.40, 0.41, 0.48, 1))
    # things a hospital roof has: air units, the vent that breathes steam, the lift house and its door, ducts, a wind sock
    for i, (x, y) in enumerate(((28.6, 11.4), (28.6, 7.8), (28.8, -11.6))):
        bx(f"Unit_{i}_Curb", x - 1.6, x + 1.6, y - 1.3, y + 1.3, 0, .30, CONC); bx(f"Unit_{i}", x - 1.5, x + 1.5, y - 1.2, y + 1.2, .30, 1.75, PANEL); [make_cyl(f"Unit_{i}_Fan_{k}", (x + k * .75, y, 1.82), .55, .16, DK, segments=18) for k in (-1, 1)]; [bx(f"Unit_{i}_Louvre_Stock_{j}", x - 1.35, x + 1.35, y - 1.24, y - 1.18, .45 + .13 * j, .52 + .13 * j, DK) for j in range(9)]
    make_cyl("SteamVent", (25.8, 13.2, .9), .42, 1.8, PANEL, segments=18); make_lathe("SteamVent_Hood", (25.8, 13.2, 1.95), [(0, 0), (.62, 0), (.58, .10), (0, .42)], PANEL, segments=18); [rod(f"SteamVent_Leg_{k}", (25.8 + .35 * math.cos(k * 2.1), 13.2 + .35 * math.sin(k * 2.1), 1.75), (25.8 + .45 * math.cos(k * 2.1), 13.2 + .45 * math.sin(k * 2.1), 2.0), .025, DK) for k in range(3)]
    bx("LiftHouse", -4, 2.2, 9.6, 15.6, 0, 3.4, CONC); bx("LiftHouse_Cap", -4.0, 2.4, 9.4, 15.65, 3.4, 3.6, shade(CONC, .8)); bx("LiftHouse_DoorFrame", -1.95, .55, 9.5, 9.6, 0, 2.55, DK); [bx(f"LiftHouse_Door_{k}", -1.85 + 1.18 * k, -.71 + 1.18 * k, 9.46, 9.54, .05, 2.45, (0.44, 0.47, 0.50, 1)) for k in (0, 1)]; bx("LiftHouse_Lamp", -.95, -.45, 9.3, 9.6, 2.75, 2.92, (1.0, .84, .55, 1)); bx("LiftHouse_Path", -1.6, .2, 1.6, 9.5, 0, .012, (0.62, 0.56, 0.26, 1))
    beam("Duct_A", (24.6, -14.4, .5), (32.8, -14.4, .5), .55, .5, PANEL); beam("Duct_B", (32.6, -14.4, .5), (32.6, 5.8, .5), .55, .5, PANEL); [bx(f"Duct_Foot_{i}", 32.3, 32.9, -12 + 4 * i, -11.7 + 4 * i, 0, .28, DK) for i in range(5)]
    make_cyl("Sock_Mast", (30.8, 2.0, 2.4), .05, 4.8, WHITE, segments=8); loft("Sock_Cone", [ring_y(y, r, 4.40 - d - r, 4.40 - d + r, 12, x=30.8) for y, r, d in ((2.05, .24, 0), (2.8, .20, .16), (3.5, .15, .48), (3.95, .11, .86))], (0.86, 0.44, 0.16, 1))
    make_soft_box("Kit_Bag", (9.6, -5.6, .46), (.62, .36, .34), (0.60, 0.20, 0.14, 1), round=.3); table("Gurney", 8.2, 5.6, .62, 1.95, .86, (0.66, 0.69, 0.72, 1), leg=.04, top=.05, apron=False, z=.28); make_soft_box("Gurney_Pad", (8.2, 5.6, 1.20), (.56, 1.85, .10), (0.24, 0.30, 0.32, 1), round=.3)


def tower():
    """the taller tower on the west: its face with rows of windows, and one room of it"""
    ceil = FZ + 2.75; W = (0.70, 0.70, 0.68, 1); wy0, wy1, wz0, wz1 = -2.2, 1.2, FZ + .72, FZ + 2.35
    rows = [(-1 + 3.5 * i) for i in range(-10, 9)]
    for i, z in enumerate(rows):
        for j in range(9):
            y = -15 + 3.75 * j; mine = abs(z - (FZ - .9)) < 1.6 and -3 < y + 1.4 < 3.2
            if mine: continue
            bx(f"Tower_Win_Stock_{i}_{j}", WX + .19, WX + .25, y - 1.3, y + 1.3, z + 1.0, z + 2.7, (0.24, 0.28, 0.34, 1) if (i * 5 + j * 3) % 7 else (0.95, 0.80, 0.52, 1)); bx(f"Tower_Mul_Stock_{i}_{j}", WX + .20, WX + .30, y - .04, y + .04, z + 1.0, z + 2.7, PANEL)
    bx("Tower_Face_S", -22, WX + .2, -18, -3.2, -40, 30, PANEL); bx("Tower_Face_N", -22, WX + .2, 2.2, 18, -40, 30, PANEL); bx("Tower_Face_Low", -22, WX + .2, -3.2, 2.2, -40, FZ - .15, PANEL); bx("Tower_Face_High", -22, WX + .2, -3.2, 2.2, ceil + .1, 30, PANEL)
    # his room: only the end of it with the window
    bx("Room_Floor", -9.4, WX, -3, 2, FZ - .15, FZ, (0.50, 0.50, 0.48, 1)); bx("Room_Ceiling", -9.4, WX, -3, 2, ceil, ceil + .1, (0.72, 0.72, 0.70, 1)); bx("Room_Wall_S", -9.4, WX, -3.2, -3, FZ - .15, ceil + .1, W); bx("Room_Wall_N", -9.4, WX, 2, 2.2, FZ - .15, ceil + .1, W); bx("Room_Wall_W", -9.6, -9.4, -3.2, 2.2, FZ - .15, ceil + .1, W)
    for nm, a, b, c, d in (("Sill", -3, 2, FZ - .1, wz0), ("Head", -3, 2, wz1, ceil + .05), ("L", -3, wy0, wz0, wz1), ("R", wy1, 2, wz0, wz1)): bx(f"Room_Front_{nm}", WX, WX + .2, a, b, c, d, W); bx(f"Room_Skin_{nm}", WX + .2, WX + .24, a - .2 * (a == -3), b + .2 * (b == 2), c, d, PANEL)
    for nm, y in (("L", wy0), ("M", (wy0 + wy1) / 2 - .03), ("R", wy1 - .06)): bx(f"Window_Jamb_{nm}", WX + .04, WX + .14, y, y + .06, wz0, wz1, DK)
    for nm, z in (("B", wz0), ("T", wz1 - .06)): bx(f"Window_Rail_{nm}", WX + .04, WX + .14, wy0, wy1, z, z + .06, DK)
    bx("Window_Glass", WX + .085, WX + .10, wy0, wy1, wz0, wz1, GLASS); bx("Window_Sill", WX - .16, WX + .05, wy0 - .1, wy1 + .1, wz0 - .05, wz0, (0.80, 0.80, 0.78, 1))
    curtain("Curtain_Back", "E", WX, -2.95, -2.1, FZ + .15, FZ + 2.55, (0.56, 0.60, 0.58, 1), folds=6, depth=.07); curtain("Curtain_N", "E", WX, 1.35, 1.92, FZ + .15, FZ + 2.55, (0.56, 0.60, 0.58, 1), folds=5, depth=.07); rod("Curtain_Rail", (WX - .11, -2.95, FZ + 2.58), (WX - .11, 1.95, FZ + 2.58), .018, STEEL)
    make_tube("TV_Arm", [(-7.0, 1.98, FZ + 2.3), (-6.9, 1.6, FZ + 2.35), (-6.8, 1.45, FZ + 2.15)], .025, DK); make_rot_box("TV_Case", (-6.8, 1.38, FZ + 1.90), (.72, .12, .46), (0.12, 0.12, 0.13, 1), yaw=.5, roll=.12); make_rot_box("TV_LakeWithBirds", (-6.768, 1.322, FZ + 1.895), (.64, .02, .38), (0.36, 0.56, 0.66, 1), yaw=.5, roll=.12)
    bx("AirUnit", WX - .38, WX, wy0 + .1, wy1 - .3, FZ, FZ + .52, (0.74, 0.73, 0.70, 1)); [bx(f"AirUnit_Slat_Stock_{i}", WX - .36, WX - .04, wy0 + .2 + .1 * i, wy0 + .25 + .1 * i, FZ + .52, FZ + .535, DK) for i in range(28)]
    bx("Chair_Seat", -5.9, -5.35, -2.5, -1.95, FZ + .40, FZ + .47, (0.34, 0.40, 0.42, 1)); bx("Chair_Back", -5.95, -5.88, -2.5, -1.95, FZ + .47, FZ + .95, (0.34, 0.40, 0.42, 1)); [rod(f"Chair_Leg_{i}", (x, y, FZ), (x, y, FZ + .42), .016, STEEL) for i, (x, y) in enumerate(((-5.9, -2.46), (-5.4, -2.46), (-5.9, -2.0), (-5.4, -2.0)))]


def city():
    bx("Ground", -160, 200, -170, 170, -41, -40, (0.24, 0.27, 0.24, 1)); rnd = random.Random(3); b = Batch("City_Low")
    for i in range(420):
        x, y = rnd.uniform(-40, 170), rnd.uniform(-150, 150)
        if -30 < x < 40 and -24 < y < 24: continue
        w, d = rnd.uniform(8, 20), rnd.uniform(8, 20); h = rnd.uniform(5, 13); b.box(x, y, -40, w, d, h, shade((0.40, 0.39, 0.40, 1), rnd.uniform(.7, 1.2)));  (b.box(x, y - d / 2 - .05, -38, w * .8, .1, 1.2, (0.98, 0.78, 0.44, 1)) if i % 3 == 0 else None)
    for i in range(900): x, y = rnd.uniform(38, 170), rnd.uniform(-150, 150); b.bush(x, y, -40, rnd.uniform(2.5, 5), rnd.uniform(5, 9), shade((0.16, 0.22, 0.15, 1), rnd.uniform(.8, 1.2)), 6)
    b.done()
    for i, (x, y, w, d, h) in enumerate(((58, 34, 22, 18, 47), (62, -30, 18, 24, 38), (84, 6, 20, 20, 30), (92, 52, 24, 18, 58), (96, -58, 22, 26, 44), (22, 52, 26, 18, 36), (18, -48, 24, 16, 34))):       # the other towers of the medical centre
        bx(f"Medical_{i}", x - w / 2, x + w / 2, y - d / 2, y + d / 2, -40, -40 + h, shade(PANEL, .82 + .05 * (i % 4)))
        for f in range(int(h / 3.6)): bx(f"Medical_{i}_Band_{f}", x - w / 2 - .05, x + w / 2 + .05, y - d / 2 - .05, y + d / 2 + .05, -38.6 + 3.6 * f, -36.9 + 3.6 * f, DK if (f + i) % 5 else (0.92, 0.78, 0.50, 1))
    skyline("Downtown", 150, 162, -34, 40, seed=4, hmin=40, hmax=88, col=(0.40, 0.38, 0.44, 1), z=-41, step=8, along="Y")
    bx("Highway", 44, 48, -170, 170, -36, -35, CONC); [bx(f"Highway_Pier_{i}", 45.4, 46.6, -160 + 20 * i, -158.6 + 20 * i, -40, -36, CONC) for i in range(17)]


def main():
    clear_scene(); roof(); tower(); city(); placed(lambda: helicopter("Machine", (0.20, 0.23, 0.29, 1)), (15.4, .2, .28), yaw=-1.95); out("helipad_roof", gamma=.62)


if __name__ == "__main__": main()
