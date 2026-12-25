"""The Hall of Ratifications — vol 1 ch 12, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol1_ch12_history.json:
  node 15 "It's a hangar the size of a sky. Hanging from the rafters on wires,
          like a museum, are aircraft, one for every year anybody can remember:
          biplanes, a silver Clipper, bombers with names painted on the noses, a
          crop duster, a passenger jet frozen mid-bank."
  node 16 "Under them are long tables piled with ledgers, and the ledgers stretch
          off further than anyone can see."
  node 17 "At the tables sit clerks with eyeshades and no faces, signing."
  node 38 "Somewhere overhead, one of the hanging planes, a small one, single prop,
          unpainted, starts its engine."
  node 44 "Jacob climbs a rolling stair to the plane, which hangs from its wires …
          banks once around the hangar and out through a wall that turns out to be
          sky."
The look follows the painting the scene shows (vol1_hall_of_ratifications.jpg):
an arched steel hangar, a wall of glass at the far end, rows of tables with small
brass lamps. The clerks are not built; their chairs are.

x -46..46, y -26..150; the arch springs from z 14 and is 40 m high in the middle.
The tables run across (x) in rows from y 4 on; the aisle is x -2..2. The small
unpainted plane hangs at (13, 0) with the rolling stair beside it.
NEXT (draft 2): the plane down on a table, nose in the paperwork (node 88).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube
from _props.stage_kit import *
from _props.stage_kit_b import *

HW, Y0, Y1, SPRING, TOP = 46.0, -26.0, 150.0, 14.0, 40.0
IRON, FLOOR, WALLC, WOOD, WOOD_DK = (0.34, 0.36, 0.38, 1), (0.46, 0.42, 0.38, 1), (0.50, 0.49, 0.47, 1), (0.40, 0.27, 0.17, 1), (0.26, 0.17, 0.11, 1)
SILVER, CREAM, OLIVE, BARE = (0.70, 0.73, 0.76, 1), (0.80, 0.78, 0.72, 1), (0.44, 0.44, 0.36, 1), (0.66, 0.66, 0.64, 1)
LEDGER = [(0.42, 0.18, 0.14, 1), (0.22, 0.30, 0.24, 1), (0.52, 0.38, 0.22, 1), (0.24, 0.24, 0.30, 1), (0.62, 0.54, 0.40, 1), (0.34, 0.22, 0.16, 1)]


def roof_z(x): return SPRING + (TOP - SPRING) * math.sqrt(max(0.0, 1 - (x / HW) ** 2))


def shell():
    bx("Hall_Floor", -HW - 1, HW + 1, Y0 - 1, Y1 + 1, -.3, 0, FLOOR)
    for i in range(int((Y1 - Y0) / 8)): bx(f"Floor_Joint_Stock_{i}", -HW, HW, Y0 + 8 * i - .02, Y0 + 8 * i + .02, 0, .004, shade(FLOOR, .75))
    n = 22; xs = [-HW * math.cos(math.pi * i / n) for i in range(n + 1)]
    for i in range(n):                                       # the roof: steel sheets with strips of glass
        a, b = xs[i], xs[i + 1]; za, zb = roof_z(a), roof_z(b); glass = i in (7, 14)
        loft(f"Roof_{'Glass' if glass else 'Sheet'}_{i}", [[(a, y, za), (b, y, zb), (b, y, zb + .25), (a, y, za + .25)] for y in (Y0, Y1)], (0.70, 0.76, 0.80, .35) if glass else shade(IRON, .95 + .1 * (i % 2)))
    for s in (-1, 1):                                        # the side walls: brick below, a long band of windows, steel above
        x = s * HW; f = lambda nm, z0, z1, t0, t1, c, y0=Y0, y1=Y1: bx(f"Side{s:+d}_{nm}", min(x + s * t0, x + s * t1), max(x + s * t0, x + s * t1), y0, y1, z0, z1, c)
        f("Low", 0, 4.0, 0, .5, WALLC); f("Glass", 4.0, 11.5, .1, .16, GLASS); f("High", 11.5, SPRING + .3, 0, .5, IRON); f("Rail", 7.6, 7.85, -.05, .2, IRON)
        for i in range(int((Y1 - Y0) / 2.0)): bx(f"Side{s:+d}_Mull_Stock_{i}", x - .09, x + .09, Y0 + 2 * i - .06, Y0 + 2 * i + .06, 4, 11.5, IRON)
    k = 0
    for y in range(int(Y0) + 2, int(Y1), 12):                # the trusses: two chords and a lattice, and the columns they stand on
        out_, in_ = [(x, y, roof_z(x) - .1) for x in xs], [(x * .955, y, roof_z(x) * (1 - .055) - .5) for x in xs]; make_tube(f"Truss_{k}_Upper", out_, .16, IRON); make_tube(f"Truss_{k}_Lower", in_, .16, IRON)
        for i in range(n): rod(f"Truss_{k}_Web_Stock_{i}", out_[i] if i % 2 else in_[i], in_[i + 1] if i % 2 else out_[i + 1], .08, IRON, 5); rod(f"Truss_{k}_Post_Stock_{i}", out_[i], in_[i], .07, IRON, 5)
        for s in (-1, 1):
            for q in (.35, 2.05): beam(f"Column_{k}_{s:+d}{q}", (s * (HW - q), y, 0), (s * (HW - q), y, SPRING - 1.2), .28, .28, IRON)
            for j in range(6): zz = 1.0 + 2.0 * j; rod(f"Column_{k}_{s:+d}_Web_Stock_{j}", (s * (HW - .35), y, zz), (s * (HW - 2.05), y, zz + 2.0), .06, IRON, 5)
        k += 1
    for i in (3, 6, 9, 11, 13, 16, 19): beam(f"Purlin_{i}", (xs[i], Y0, roof_z(xs[i]) - .3), (xs[i], Y1, roof_z(xs[i]) - .3), .2, .3, IRON)
    # the two ends: a great arched wall of glass to the north, brick and hangar doors to the south
    for i in range(-22, 22):
        a, b = i * 2.0, i * 2.0 + 2.0; h = roof_z((a + b) / 2) - .6
        bx(f"North_Glass_{i}", a, b, Y1 - .05, Y1 + .02, 3.0, h, (0.82, 0.80, 0.74, .32)); bx(f"North_Mull_Stock_{i}", a - .10, a + .10, Y1 - .2, Y1 + .1, 3.0, h, IRON); bx(f"South_Wall_{i}", a, b, Y0 - .5, Y0, 11.0 if abs(a + 1) < 18 else 0, h + 1.6, shade(WALLC, .96 + .04 * (i % 2)))
    for j in range(9): z = 3 + 4 * j; hw = HW * math.sqrt(max(0, 1 - max(0, (z - SPRING) / (TOP - SPRING)) ** 2)) - .5; bx(f"North_Bar_{j}", -hw, hw, Y1 - .25, Y1 + .1, z - .15, z + .15, IRON)
    bx("North_Base", -HW, HW, Y1 - .4, Y1 + .2, 0, 3.0, WALLC)
    for i in range(6): x = -18 + 6 * i; bx(f"HangarDoor_{i}", x + .04, x + 5.96, Y0 - (.35 if i % 2 else .7), Y0 - (.05 if i % 2 else .4), 0, 11.1, shade(IRON, 1.15)); [bx(f"HangarDoor_{i}_Rib_Stock_{j}", x + .04, x + 5.96, Y0 - .08, Y0 + .03, .6 + 2.0 * j, .8 + 2.0 * j, IRON) for j in range(5)]
    for i in range(-3, 4): bx(f"Sky_Cloudbank_{i}", i * 22 - 12, i * 22 + 12, Y1 + 60, Y1 + 70, -6, 6 + 5 * math.sin(i * 1.7), (0.78, 0.72, 0.66, 1))


def tables():
    """rows of tables across the hall, ledgers piled on them, a chair and a lamp at every place"""
    rnd = random.Random(8); wood, led, iron = Batch("Tables_all"), Batch("Ledgers_all"), Batch("Lamps_all")
    rows = [4 + 3.1 * i for i in range(20)] + [66 + 3.6 * i for i in range(22)]
    for r, y in enumerate(rows):
        near = r < 9; far = r > 14; dim = r > 21
        for s in (-1, 1):
            for t in range(4):
                x0 = 2.4 + 10.0 * t; L = 9.2; cx = s * (x0 + L / 2)
                if y < 9 and s > 0 and t == 0 and r < 1: continue                # floor kept clear for the rolling stair
                wood.box(cx, y, .74, L, 1.15, .06, WOOD); wood.box(cx, y, .60, L - .3, .9, .14, WOOD_DK)
                for q in ((-.46, .46) if far else (-.46, -.16, .16, .46)): wood.box(cx + q * L, y - .42, 0, .10, .10, .62, WOOD_DK); wood.box(cx + q * L, y + .42, 0, .10, .10, .62, WOOD_DK)
                for p in range(4):
                    x = cx + (-L * .375 + L * .25 * p)
                    if not far:                                  # the clerk's chair, pushed back a little, on the south side facing north
                        cy = y - .92 - rnd.uniform(0, .15); wood.box(x, cy, .43, .44, .44, .05, WOOD); wood.box(x, cy - .20, .48, .42, .05, .46, WOOD_DK); [wood.box(x + a * .19, cy + b * .19, 0, .045, .045, .44, WOOD_DK) for a in (-1, 1) for b in (-1, 1)]
                        led.box(x, y - .26, .80, .46, .33, .035, (0.84, 0.80, 0.70, 1), yaw=rnd.uniform(-.08, .08)); led.box(x, y - .26, .795, .50, .37, .012, LEDGER[(p + r) % 6]) ; iron.cone(x + .30, y - .05, .80, .03, .05, BLACK, 8)
                    for k in range(2):
                        X, Y = x + (-.72 if k else .72) + rnd.uniform(-.12, .12), y + rnd.uniform(-.05, .28); z = .80
                        for _ in range(2 if dim else rnd.randrange(2, 8 if near else 7)): h = rnd.uniform(.05, .11) * (2 if dim else 1); led.box(X, Y, z, rnd.uniform(.40, .50), rnd.uniform(.30, .36), h, LEDGER[rnd.randrange(6)], yaw=rnd.uniform(-.18, .18)); z += h
                    lx, ly = x + .36, y + .30
                    if dim: iron.box(lx, ly - .04, .82, .24, .10, .42, (0.98, 0.82, 0.46, 1)); continue
                    iron.cone(lx, ly, .80, .09, .03, (0.62, 0.48, 0.22, 1), 10, r1=.08); iron.box(lx, ly, .83, .02, .02, .34, (0.62, 0.48, 0.22, 1)); iron.box(lx, ly - .04, 1.15, .26, .12, .07, (0.98, 0.82, 0.46, 1)); iron.box(lx, ly - .04, 1.22, .28, .14, .02, (0.20, 0.34, 0.24, 1))
        if r % 4 == 1: [led.box(-1.75 + 3.5 * (r % 8 == 1), y - 1.1, .16 * k, .5, .36, .15, LEDGER[(k + r) % 6], yaw=.1 * k) for k in range(5)]
    wood.done(); led.done(); iron.done()


def hang(name, fn, at, yaw=0.0, pitch=0.0, roll=0.0, points=((-.3, .1), (.3, .1), (0, -.35)), span=12.0, L=9.0, up=.3):
    """an aircraft on its wires: from two places on the wing and one on the tail, straight up to the rafters"""
    placed(fn, at, yaw, pitch, roll); cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    for i, (u, v) in enumerate(points):
        x, y, z = u * span, v * L, up; x, z = x * cr + z * sr, -x * sr + z * cr; y, z = y * cp - z * sp, y * sp + z * cp; X, Y, Z = at[0] + x * cy - y * sy, at[1] + x * sy + y * cy, at[2] + z
        rod(f"{name}_Hanger_{i}", (X, Y, Z), (X, Y, roof_z(X) - .4), .028, (0.24, 0.25, 0.27, 1), 5)


def aircraft():
    A = aeroplane
    hang("SmallPlane", lambda: A("SmallPlane", 7.2, .58, 10.6, 1.5, BARE, prop=1.9, blades=2, wing_z=.55, dihedral=.03, gear=.55, trim=STEEL, cockpit=.20), (13.0, 0.0, 5.6), yaw=.35, span=10.6, L=7.2, up=.75)
    placed(lambda: rolling_stair("RollingStair", 4.35), (10.95, -.55, 0), yaw=-.35 - .3)
    hang("BiplaneA", lambda: A("BiplaneA", 7.4, .50, 9.6, 1.45, (0.62, 0.50, 0.30, 1), prop=2.4, blades=2, bi=1.55, gear=.6, dihedral=.02), (-19, 6, 9.5), yaw=-.7, roll=.10, span=9.6, L=7.4, up=1.1)
    hang("BiplaneB", lambda: A("BiplaneB", 7.8, .55, 10.8, 1.5, (0.58, 0.24, 0.18, 1), prop=2.5, blades=2, bi=1.6, gear=.6, dihedral=.02, stripe=CREAM), (-31, 30, 12), yaw=.5, roll=-.12, span=10.8, L=7.8, up=1.15)
    hang("BiplaneC", lambda: A("BiplaneC", 8.2, .55, 11.5, 1.6, OLIVE, prop=2.6, blades=2, bi=1.7, gear=.6, dihedral=.02), (24, 48, 13), yaw=-.9, roll=.1, span=11.5, L=8.2, up=1.2)
    hang("CropDuster", lambda: A("CropDuster", 8.3, .62, 12.6, 1.9, (0.82, 0.62, 0.16, 1), prop=2.7, blades=3, wing_z=-.42, dihedral=.10, gear=.5, trim=(.30, .32, .34, 1)), (3.0, 21, 9.2), yaw=.9, roll=-.16, pitch=.05, span=12.6, L=8.3, up=.2)
    hang("Clipper", lambda: A("Clipper", 27.0, 1.75, 39.0, 4.6, SILVER, tip=1.9, wing_z=2.05, engines=(5.2, 10.6), er=.72, prop=3.6, float_hull=True, portholes=12, dihedral=.03, trim=shade(SILVER, .85)), (-16, 26, 21), yaw=-.55, roll=.05, span=39, L=27, up=2.4)
    hang("BomberA", lambda: A("BomberA", 21.5, 1.15, 30.5, 4.2, OLIVE, tip=1.8, wing_z=-.45, engines=(4.4, 8.6), er=.66, prop=3.4, nose=False, glassnose=True, dihedral=.08, trim=shade(OLIVE, .75), tail=1.2), (19, 27, 19.5), yaw=.55, roll=-.08, span=30.5, L=21.5, up=.4)
    hang("BomberB", lambda: A("BomberB", 16.0, .95, 20.5, 3.2, SILVER, tip=1.4, wing_z=0, engines=(2.9,), er=.72, prop=3.5, nose=False, glassnose=True, dihedral=.05), (-4, 50, 21), yaw=-.5, roll=.08, span=20.5, L=16, up=.4)
    hang("BomberC", lambda: A("BomberC", 20.0, 1.1, 29.0, 4.0, shade(OLIVE, .85), tip=1.8, wing_z=.6, engines=(4.2, 8.2), er=.62, prop=3.3, nose=False, glassnose=True, dihedral=.05, tail=1.3), (-26, 66, 20), yaw=.35, roll=.06, span=29, L=20, up=.8)
    hang("Jet", lambda: A("Jet", 38.0, 1.85, 38.0, 6.4, CREAM, tip=2.4, sweep=12.5, wing_z=-1.0, wing_y=5.0, engines=(6.6, 11.6), er=.62, jet=True, nose=False, portholes=20, stripe=(0.24, 0.34, 0.50, 1), dihedral=.10, tail=1.35), (19, 62, 25), yaw=.95, roll=-.42, pitch=.10, span=20, L=38, up=.5, points=((-.3, -.1), (.3, -.1), (0, .28), (0, -.42)))
    for i, (x, y, z, w) in enumerate(((-12, 88, 24, -.4), (8, 96, 21, .5), (-30, 104, 19, .2), (30, 100, 22, -.6), (0, 122, 24, .3), (-18, 128, 21, -.5), (22, 130, 20, .6))):
        if i % 2: hang(f"Far_{i}", lambda i=i: A(f"Far_{i}", 11, .7, 14, 2.1, (SILVER, OLIVE, CREAM)[i % 3], prop=3, dihedral=.07, wing_z=-.3), (x, y, z), yaw=w, span=14, L=11)
        else: hang(f"Far_{i}", lambda i=i: A(f"Far_{i}", 18, 1.0, 26, 3.4, (SILVER, OLIVE, CREAM)[i % 3], tip=1.5, engines=(3.6, 7.0), er=.6, prop=3.2, nose=False, dihedral=.06), (x, y, z), yaw=w, span=26, L=18)


def main():
    clear_scene(); shell(); tables(); aircraft()
    bx("VisitorDesk_Top", -3.6, -1.6, .2, 1.0, 1.02, 1.08, WOOD); bx("VisitorDesk_Body", -3.5, -1.7, .28, .92, 0, 1.02, WOOD_DK); make_rot_box("VisitorLog", (-2.6, .56, 1.10), (.52, .36, .04), (0.86, 0.82, 0.72, 1), yaw=.1); make_rot_box("VisitorLog_Pen", (-2.25, .5, 1.095), (.17, .014, .014), BLACK, yaw=.5)
    out("hall_of_ratifications", gamma=.55)


if __name__ == "__main__": main()
