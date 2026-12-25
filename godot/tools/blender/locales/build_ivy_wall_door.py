"""The ivy wall, its metal door and the walled park — vol 4, "video tests", short scene 3,
draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from vol4_video_tests.json:
  node 25 "The young woman is walking along a red-bricked wall covered in ivy. It reaches
          all around her, high into the sky."
  node 26 "She pulls out a key and inserts it into a metal door. Upon opening the door,
          she enters a giant walled park, overgrown and dark."
The look follows vol4_ivy_wall_door.jpg: the wall running away out of sight, the grey
steel door in its brick reveal, a gravel path, wild verge, trees leaning in.

The wall is the line y 0..1, 17 m high. Outside is south (y < 0): the path along it.
The door is at x 0, 1.1 wide, 2.35 high, shut, the key in its lock on the outside.
Inside (y > 1) is the park, 66 by 64 metres, walled all round: a path nearly gone under
grass, great trees, hanging vines, fallen trunk, brambles. Two plans: v4_ivy_wall_door
outside by day, v4_ivy_wall_park inside and dark.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

BR, G1, G2 = (0.58, 0.31, 0.24, 1), (0.26, 0.40, 0.17, 1), (0.17, 0.28, 0.12, 1); HT = 17.0
def nz(a, b): return math.sin(a * .83 + 1.7 * math.sin(b * .41)) * math.sin(b * .67 + 1.1 * math.sin(a * .33 + 2)) * .6 + .3 * math.sin(a * 2.3 + b * .9) * math.sin(b * 1.9 - a * .5) + .16 * math.sin(a * 5.1 + 1) * math.sin(b * 4.3)
def ivy_wall(n, at, axis, s, u0, u1, z0, z1, seed, cell=.42, bare=-.30, leaves=0, near=0):
    """a brick wall with its ivy as one bent skin; s: the way it faces"""
    nu, nv = max(2, int((u1 - u0) / cell)), max(2, int((z1 - z0) / cell)); f = lambda u, z: nz(u + seed * 7, z + seed) + .10 * math.sin(u * 1.1)
    def P(i, j):
        u, z = u0 + (u1 - u0) * i / nu, z0 + (z1 - z0) * j / nv; k = f(u, z); d = 0 if k < bare else .10 + .30 * min(1, (k - bare) * .9) + .10 * abs(math.sin(u * 7.3 + z * 5.1)); d *= 1 if 0 < i < nu else .3
        return (u, at + s * d, z) if axis == "X" else (at + s * d, u, z)
    def col(x, y, z, i, j): u = u0 + (u1 - u0) * (i + .5) / nu; k = f(u, z0 + (z1 - z0) * (j + .5) / nv); return shade(BR, .9 + .12 * ((i * 3 + j * 5) % 3)) if k < bare else shade(G1 if (i * 7 + j * 11) % 5 > 1 else G2, .85 + .30 * abs(math.sin(i * 2.1 + j * 1.3)))
    sheet(n, [[P(i, j) for j in range(nv + 1)] for i in range(nu + 1)], col, flip=(axis == "X") != (s > 0)); rnd = random.Random(seed); b = Batch(f"{n}_Leaves")
    for q in range(leaves):
        u, z = rnd.uniform(u0, u1), rnd.uniform(z0, min(z1, near or z1)); k = f(u, z)
        if k < bare - .05: continue
        d = .13 + .30 * min(1, (max(k, bare) - bare) * .9) + rnd.uniform(.0, .12); w = rnd.uniform(.07, .125); a = rnd.uniform(-.5, .5) - 1.571; t = rnd.uniform(.02, .06); c = shade((G1, G2, (0.36, 0.50, 0.22, 1))[q % 3], rnd.uniform(.85, 1.25)); L = lambda o: [(u + w * r * math.cos(a + h), z + w * r * math.sin(a + h), d + o + t * (r > .8) * (1 if q % 2 else -1)) for h, r in ((0, 1.4), (1.15, 1.0), (3.14, .45), (5.13, 1.0))]; W = lambda p: (p[0], at + s * p[2], p[1]) if axis == "X" else (at + s * p[2], p[0], p[1]); A, B = [W(p) for p in L(0)], [W(p) for p in L(.012)]; b.hexa(*((A, B) if (axis == "X") != (s > 0) else (A[::-1], B[::-1])), c)
    b.done()
def land(x, y):
    if y < 1.2: return .03 * math.sin(x * .9) * math.sin(y * 1.3) + (.0 if y > -5.2 else .10 * min(6, -5.2 - y)) + (.12 if -1.3 < y < 1 and abs(x) > 1.4 else 0)
    return .16 * math.sin(x * .31) * math.sin(y * .27) + .9 * math.exp(-((x + 17) ** 2 + (y - 26) ** 2) / 60) + .7 * math.exp(-((x - 16) ** 2 + (y - 36) ** 2) / 70)
def pathx(y): return 2.6 * math.sin((y - 1) * .13)
def paint(x, y, z):
    k = .96 + .04 * math.sin(x * 2.2) * math.sin(y * 1.9)
    if y < 1.2: return shade((0.62, 0.55, 0.44, 1), k) if -4.1 + .3 * math.sin(x * .7) < y < -1.5 + .25 * math.sin(x * 1.1) or (abs(x) < 1.0 and y > -2) else shade((0.34, 0.42, 0.20, 1), k)
    return shade((0.42, 0.36, 0.27, 1) if abs(x - pathx(y)) < .75 + .3 * math.sin(y * .9) else (0.22, 0.30, 0.15, 1), k)
def main():
    clear_scene(); rnd = random.Random(6); painted_ground("Ground_Out", -60, 110, -24, 1.2, .8, land, paint, skirt=1); painted_ground("Ground_In", -33, 34, .8, 66, .8, land, paint, skirt=1); bx("Land", -190, 240, -120, 200, -3, -1.0, (0.26, 0.32, 0.17, 1))
    # the front wall, open for the door; its outside, its inside
    bx("Wall_Core_L", -60, -.72, .02, .98, -1, HT, BR); bx("Wall_Core_R", .72, 110, .02, .98, -1, HT, BR); bx("Wall_Core_T", -.72, .72, .02, .98, 2.55, HT, BR); bx("Wall_Cope", -60, 110, -.12, 1.12, HT, HT + .3, (0.52, 0.46, 0.40, 1))
    for n, a, b, z0, z1, c, lv in (("A", -60, -9, -.2, HT, .8, 0), ("B", -9, -1.02, -.2, HT, .30, 1700), ("C", -1.02, 1.02, 2.95, HT, .30, 700), ("D", 1.02, 12, -.2, HT, .30, 2100), ("E", 12, 40, -.2, HT, .55, 700), ("F", 40, 110, -.2, HT, 1.1, 0)): ivy_wall(f"Ivy_Out_{n}", 0, "X", -1, a, b, z0, z1, 1, c, -.34, lv, 5.5)
    for n, a, b, z0, z1, c, lv in (("A", -33, -9, -.2, HT, .7, 0), ("B", -9, -1.02, -.2, HT, .36, 750), ("C", -1.02, 1.02, 2.95, HT, .36, 300), ("D", 1.02, 10, -.2, HT, .36, 750), ("E", 10, 34, -.2, HT, .7, 0)): ivy_wall(f"Ivy_In_{n}", 1, "X", 1, a, b, z0, z1, 3, c, -.42, lv, 5)
    ivy_wall("Ivy_ParkW", -33, "Y", 1, 1, 66, -.3, HT, 5, .9, -.5); ivy_wall("Ivy_ParkE", 34, "Y", -1, 1, 66, -.3, HT, 7, .9, -.5); ivy_wall("Ivy_ParkN", 66, "X", -1, -33, 34, -.3, HT, 9, .9, -.5); bx("Park_W", -34, -33, 1, 67, -1, HT, BR); bx("Park_E", 34, 35, 1, 67, -1, HT, BR); bx("Park_N", -34, 35, 66, 67, -1, HT, BR)
    # the reveal, the frame, the steel door with its rivets, the lock and the key
    for s, y in ((-1, -.02), (1, 1.02)):
        b = Batch(f"Reveal_Bricks_{s}")
        for k in (-1, 1):
            for i in range(33): w = .30 if i % 2 else .22; b.box(k * (.70 + w / 2), y, .0 + .0775 * i, w, .10, .068, shade(BR, .9 + .14 * ((i * 5 + k) % 3)))
        for i in range(19): x = -.92 + .1022 * i; b.box(x, y, 2.55 + .06 * (1 - (x / 1.0) ** 2), .09, .10, .30, shade(BR, .92 + .12 * (i % 3)), roll=x * .25)
        b.done()
    F, S = (0.40, 0.38, 0.36, 1), (0.58, 0.61, 0.63, 1); [bx(f"Door_Jamb_{k}", k * .64 - .08, k * .64 + .08, .02, .98, -.1, 2.55, F) for k in (-1, 1)]; bx("Door_Head", -.72, .72, .02, .98, 2.40, 2.56, F); bx("Door_Sill", -.72, .72, -.22, 1.2, -.3, .06, (0.56, 0.53, 0.49, 1)); bx("Door_Leaf", -.56, .56, .26, .34, .06, 2.40, S)
    for y, s in ((.255, -1), (.345, 1)):
        for k, (x0, x1, z0, z1) in enumerate(((-.56, .56, .06, .20), (-.56, .56, 2.26, 2.40), (-.56, -.44, .06, 2.40), (.44, .56, .06, 2.40), (-.56, .56, 1.24, 1.36))): bx(f"Door_Strap_{s}{k}", x0, x1, y - .012, y + .012, z0, z1, shade(S, .86))
        [ball(f"Door_Rivet_{s}{i}", x, y + s * .014, z, .016, shade(S, .75)) for i, (x, z) in enumerate([(a, .13 + .2115 * j) for a in (-.50, .50) for j in range(11)])]
    [make_cyl(f"Door_Hinge_{i}", (.575, .25, z), .026, .22, F, segments=10) for i, z in enumerate((.42, 1.25, 2.08))]; bx("Door_LockPlate", -.47, -.35, .222, .245, .96, 1.24, (0.36, 0.34, 0.32, 1)); rod("Door_Handle_Neck", (-.41, .24, 1.16), (-.41, .16, 1.16), .013, STEEL); rod("Door_Handle", (-.41, .165, 1.16), (-.27, .165, 1.155), .013, STEEL, 8); rod("Key_Stem", (-.41, .235, 1.02), (-.41, .150, 1.02), .006, (0.72, 0.56, 0.28, 1), 8); make_tube("Key_Bow", [(-.41, .128 + .024 * math.cos(t), 1.02 + .024 * math.sin(t)) for t in [math.tau * q / 14 for q in range(15)]], .005, (0.72, 0.56, 0.28, 1), segments=6); rod("Door_HandleIn_Neck", (-.41, .35, 1.16), (-.41, .44, 1.16), .013, STEEL); rod("Door_HandleIn", (-.41, .435, 1.16), (-.27, .435, 1.155), .013, STEEL, 8); rod("Door_Bolt", (-.60, .40, 1.62), (-.20, .40, 1.62), .018, F, 8)
    # outside: gravel, verge, brambles and trees on the far side of the path
    b = Batch("Verge")
    for i in range(4200):
        x, y = rnd.uniform(-16, 34), rnd.choice((rnd.uniform(-1.5, -.45), rnd.uniform(-7.5, -4.0)))
        if y > -2 and abs(x) < .95: continue
        b.cone(x, y, land(x, y) - .02, rnd.uniform(.015, .035), rnd.uniform(.12, .42), shade((0.36, 0.48, 0.20, 1), rnd.uniform(.75, 1.25)), n=4, yaw=rnd.random() * 3)
    for i in range(700):
        x = rnd.uniform(-24, 48); y = -4.7 - abs(rnd.gauss(0, 1.6)); r = rnd.uniform(.18, .5) * (1 + .25 * (-4.7 - y)); b.bush(x, y, land(x, y) - .1, r, r * rnd.uniform(.9, 1.5), shade((0.26, 0.38, 0.17, 1), rnd.uniform(.7, 1.3)), n=7, yaw=rnd.random())
    for i in range(500): x, y = rnd.uniform(-10, 26), rnd.uniform(-4, -1.4); b.bush(x, y, land(x, y) - .01, rnd.uniform(.015, .05), .03, (0.56, 0.51, 0.43, 1), n=5)
    b.done(); [tree(f"OutTree_{i}", x, y, h, h * .34, land(x, y), (0.28, 0.38, 0.17, 1), seed=i) for i, (x, y, h) in enumerate(((-13, -9.5, 11), (-5, -11, 13), (3.5, -10, 11), (9.5, -8.6, 9), (15, -10.5, 13), (23, -9, 11), (31, -10, 13), (40, -9.5, 11), (50, -10, 13), (-22, -9, 12), (-32, -11, 13), (62, -10, 12), (-1, -16, 14), (9, -17, 14), (20, -17, 14), (-14, -17, 14), (75, -11, 13), (-43, -10, 12), (90, -11, 13)))]
    [ball(f"Hill_{i}", x, y, -4, r, (0.32, 0.40, 0.26, 1), squash=.35, seed=i, noise=.1) for i, (x, y, r) in enumerate(((190, -40, 60), (150, -90, 55), (60, -110, 60), (-60, -105, 60), (-140, -50, 60)))]
    # inside: the park gone wild
    T = [(-7.5, 9, 15, .55), (8.5, 12, 17, .62), (-13.5, 19, 18, .7), (4.6, 22, 16, .55), (14.5, 25, 18, .66), (-5.8, 31, 19, .75), (9.8, 37, 17, .6), (-18, 37, 18, .7), (0.5, 46, 18, .65), (21.5, 14, 15, .55), (-23.5, 9, 15, .5), (22, 43, 18, .65), (-12, 51, 17, .6), (12, 54, 18, .6), (-26, 26, 16, .55), (27.5, 31, 16, .55), (-26, 54, 16, .5), (26, 57, 16, .5)]
    for i, (x, y, h, r) in enumerate(T):
        z = land(x, y); B = (0.30, 0.25, 0.20, 1); top = (x + 1.2 * math.sin(i * 2), y + 1.0 * math.cos(i * 3), z + h * .62); make_tube(f"Oak_{i}_Trunk", [(x, y, z - .3), (x + .15 * math.sin(i), y, z + h * .2), (x + .6 * math.sin(i * 2), y + .4, z + h * .42), top], r, B, segments=10)
        for k in range(6): a = k * 1.05 + i; make_tube(f"Oak_{i}_Root_{k}", [(x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), z + r * .9), (x + r * 1.7 * math.cos(a), y + r * 1.7 * math.sin(a), land(x + r * 1.7 * math.cos(a), y + r * 1.7 * math.sin(a)) + .10), (x + r * 3.0 * math.cos(a + .2), y + r * 3.0 * math.sin(a + .2), land(x + r * 3 * math.cos(a), y + r * 3 * math.sin(a)) - .12)], r * .28, B, segments=6)
        for k in range(5):
            a = k * 1.257 + i * .7; z0 = z + h * (.34 + .055 * k); L = h * .28; c, s = math.cos(a), math.sin(a); X, Y = x + .5 * math.sin(i * 2), y + .3; e = (X + c * L, Y + s * L, z0 + h * .20); make_tube(f"Oak_{i}_Limb_{k}", [(X, Y, z0), (X + c * L * .5, Y + s * L * .5, z0 + h * .13), e], r * .34, B, segments=7); ball(f"Oak_{i}_Leaf_{k}", *e, h * .165, shade((0.18, 0.26, 0.13, 1), .85 + .07 * k), noise=.22, squash=.7, seed=i * 7 + k)
            if k % 2 == 0 and i < 10:                          # vines hanging from the limbs
                for q in range(2): t = .55 + .3 * q; vx, vy, vz = X + c * L * t, Y + s * L * t, z0 + h * .14 * t * 1.2; D_ = vz - land(vx, vy) - rnd.uniform(.8, 3.2); make_tube(f"Vine_{i}{k}{q}", [(vx, vy, vz), (vx + .12, vy + .05, vz - D_ * .5), (vx + .05, vy - .06, vz - D_)], .028, (0.24, 0.27, 0.14, 1), segments=5); [ball(f"Vine_{i}{k}{q}_Leaf_{m}", vx + .09, vy, vz - D_ * (.25 + .18 * m), .13, (0.22, 0.33, 0.15, 1), noise=.25, squash=.8, seed=m) for m in range(4)]
        ball(f"Oak_{i}_Crown", top[0], top[1], z + h * .80, h * .22, (0.17, 0.25, 0.12, 1), noise=.2, squash=.75, seed=i)
        for m in range(6 if i < 9 else 0): a = m * 2.4; zz = z + .5 + .42 * m; ball(f"Oak_{i}_Ivy_{m}", x + r * .85 * math.cos(a), y + r * .85 * math.sin(a), zz, r * .55, (0.20, 0.32, 0.14, 1), noise=.25, squash=1.1, seed=m + i)
    b = Batch("Undergrowth")
    for i in range(6500):
        x, y = rnd.uniform(-22, 23), 1.6 + 44 * rnd.random() ** 1.5; q = abs(x - pathx(y))
        if q < .55 or (q < 1.0 and rnd.random() < .7) or (y < 2.6 and abs(x) < 1.1): continue
        b.cone(x, y, land(x, y) - .02, rnd.uniform(.02, .045), rnd.uniform(.25, .85) * (1 if q > 1.5 else .5), shade((0.26, 0.38, 0.16, 1), rnd.uniform(.7, 1.25)), n=4, yaw=rnd.random() * 3)
    for i in range(800):
        x, y = rnd.uniform(-30, 31), rnd.uniform(2.0, 63); q = abs(x - pathx(y))
        if q > 1.7: r = rnd.uniform(.25, .85) * (1.2 if q > 7 else .8); b.bush(x, y, land(x, y) - .1, r, r * rnd.uniform(.8, 1.7), shade((0.20, 0.30, 0.14, 1), rnd.uniform(.7, 1.25)), n=8, yaw=rnd.random())
    b.done()
    for i in range(26):                                        # ferns by the path
        y = 3.4 + 1.1 * i; x = pathx(y) + (1.5 + .4 * math.sin(i * 2)) * (1 if i % 2 else -1); z = land(x, y); [loft(f"Fern_{i}_{k}", [[(x + math.cos(a) * L * t - math.sin(a) * w, y + math.sin(a) * L * t + math.cos(a) * w, z + h_ - .015), (x + math.cos(a) * L * t, y + math.sin(a) * L * t, z + h_ + .02), (x + math.cos(a) * L * t + math.sin(a) * w, y + math.sin(a) * L * t - math.cos(a) * w, z + h_ - .015), (x + math.cos(a) * L * t, y + math.sin(a) * L * t, z + h_ - .02)] for t, w, h_ in ((.05, .02, .02), (.35, .10, .36), (.7, .075, .42), (1.0, .01, .26))], (0.30, 0.46, 0.18, 1)) for k in range(7) for a, L in ((k * .9 + i, .75 + .1 * (k % 3)),)]
    make_tube("Fallen_Trunk", [(-4.6, 13.6, .5), (-1.2, 14.6, .55), (2.2, 15.4, .75), (5.4, 16.0, 1.3)], .42, (0.32, 0.27, 0.21, 1), segments=10); [ball(f"Fallen_Moss_{i}", -4.2 + 1.1 * i, 13.75 + .28 * i, .88 + .05 * i, .30, (0.28, 0.40, 0.16, 1), squash=.45, noise=.2, seed=i) for i in range(8)]; [make_tube(f"Fallen_Limb_{i}", [(3 + i, 15.5 + .2 * i, 1.0), (3.4 + 1.1 * i, 15.0 - .6 * i, 1.9 + .3 * i), (4 + 1.3 * i, 14.8 - i, 2.6 + .3 * i)], .10, (0.32, 0.27, 0.21, 1), segments=6) for i in range(3)]; [rock(f"ParkRock_{i}", x, y, land(x, y), r, (0.44, 0.44, 0.40, 1), i) for i, (x, y, r) in enumerate(((-2.4, 5.0, .4), (3.1, 7.2, .55), (-3.4, 20, .7), (6.0, 18.6, .5), (3.2, 28, .6)))]
    out("ivy_wall_door", gamma=.8)


if __name__ == "__main__": main()
