"""The Ark on the hillside — vol 2 ch 6, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol2_ch6_sacrificial_pair.json:
  node 28 "The wooden dreadnaught was empty of animals, fallen to ruin, sitting
          unused and hollow on the side of a hill."
  node 29 "The man who had grown old building it … still resided in a small shack
          workshop nearby. Animal cages were many and empty, the scale of the
          project staggering in how wasteful. He gave tours for free"
  node 31 "Members of the football team razed the place every year, stealing
          supplies, pissing on it, breaking stuff for the hell of it."
  node 32 "There were advertisements and announcement signs off the road,
          handpainted pointing the way."
vol2_ch6_ark.json:
  node 24 "He couldn't afford raw lumber so he began by felling small trees by
          himself, alone and away from the house."
The look follows the painting both scenes show (vol2_ark_hillside.jpg): the hull on
its timbers at the top of a slope of cages, the shack below, firs, the Pacific to
the west under a low sun.

The hill rises north (+y) from the road at y -8 (z 0) to about z 15 at y 44. The
hull lies along x -6..34 on y 35, keel about z 10.6: 40 m long, 11 m in the beam,
its bow to the east. The way in, for the tours, is a hole in its south side at
the lowest deck with a long ramp, x 9..12. The shack is at (-10, 13). The sea is west, 60 m down.
NEXT (draft 2): the stalls inside the hull as rooms one can walk.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob
from _props.stage_kit import *
from _props.stage_kit_b import *

TURF, DIRT, WOOD, WOOD_DK, WOOD_LT, ROOF, SEA = (0.27, 0.32, 0.17, 1), (0.42, 0.33, 0.24, 1), (0.42, 0.31, 0.22, 1), (0.25, 0.19, 0.15, 1), (0.56, 0.45, 0.34, 1), (0.46, 0.30, 0.24, 1), (0.36, 0.42, 0.46, 1)
AX0, AL, AY, AZ, BEAM, DEEP = -6.0, 40.0, 35.0, 10.7, 5.5, 8.2


def path_x(y): return 3.2 + 3.6 * math.sin(y * .16 + .4) + .10 * y


def height(x, y):
    z = .34 * max(0, y + 2) - .0006 * max(0, y + 2) ** 2 if y < 30 else .34 * 32 - .0006 * 32 ** 2 + .16 * (y - 30) if y < 60 else 14.9 + .02 * (y - 60)
    z += (.45 * math.sin(x * .23 + 1) * math.sin(y * .21) + .16 * math.sin(x * .8 + y * .3)) * min(1, max(0, y - 1) / 6)
    if x < -24: z -= .9 * (-24 - x) + .02 * (-24 - x) ** 2                    # the cliff side, down to the sea
    if y > 27 and -10 < x < 38: f = min(1, (y - 27) / 5) * min(1, (x + 10) / 4) * min(1, (38 - x) / 4); z = z * (1 - f) + (AZ - .75 + .05 * (y - 35)) * f
    if y < -2: z = min(z, .0) + (0 if x > -26 else 0)
    u = abs(x - path_x(y)); 
    if 0 < y < 31: z -= .16 * math.exp(-(u / 1.1) ** 2)
    return max(-60.5, z)


def tint(x, y, z):
    n = .90 + .14 * math.sin(x * 1.7 + 1) * math.sin(y * 1.3)
    if z < -58: return SEA
    if y < 31 and y > -4 and abs(x - path_x(y)) < 1.15: return shade(DIRT, n)
    if y < -4.5: return shade((0.36, 0.35, 0.30, 1), n) if y > -5.6 else shade(TURF, n)
    if 28 < y < 43 and -8 < x < 36: return shade((0.36, 0.30, 0.21, 1), n)
    if x < -34: return shade((0.36, 0.33, 0.29, 1), n)
    return shade(TURF if math.sin(x * .5) * math.sin(y * .43 + 1) > -.45 else (0.38, 0.38, 0.20, 1), n)


def hull(t, s):
    """a point of the hull: t from stern 0 to bow 1, s from keel 0 to gunwale 1; the south side (y is taken off the middle line)"""
    if t < .12: f = .72 + .28 * math.sin(t / .12 * math.pi / 2)
    elif t > .62: f = max(0.0, 1 - ((t - .62) / .38) ** 2.3)
    else: f = 1.0
    bilge = math.sin(min(1.0, s * 1.75 + .06) * math.pi / 2) ** .75; b = BEAM * f * (.16 + .84 * bilge) * (1 + .06 * s)
    sheer = DEEP * (1 + .28 * max(0, (t - .55) / .45) ** 2 + .10 * max(0, (.25 - t) / .25) ** 2); rake = 3.4 * s ** 1.3 * max(0, (t - .8) / .2) - 1.0 * s * max(0, (.1 - t) / .1)
    return AX0 + AL * t + rake, b, AZ + sheer * s + .8 * max(0, (t - .86) / .14) ** 2 * (1 - s)


def ark():
    rnd = random.Random(17); N, M = 40, 15; b = Batch("Ark_Planking"); gone = set()
    for side in (-1, 1):
        for i in range(N):
            for j in range(M):
                t, s = (i + .5) / N, (j + .5) / M; miss = rnd.random() < .04 + .10 * (s > .62) + .5 * (s > .90)
                if side < 0 and .46 < t < .57 and .40 < s < .86 and not (t > .55 and s < .5): miss = rnd.random() < .92      # the great breach in the south side
                if side < 0 and .372 < t < .455 and .32 < s < .60: miss = True                                                # the way in for the tours
                if side > 0 and .20 < t < .30 and .5 < s < .9: miss = rnd.random() < .85
                if s < .25: miss = False
                if miss: gone.add((side, i, j)); continue
                a = [hull(i / N, j / M + .006), hull((i + 1) / N, j / M + .006), hull((i + 1) / N, (j + 1) / M - .004), hull(i / N, (j + 1) / M - .004)]; d = rnd.uniform(-.035, .035)
                o = [(x, AY + side * (y + .09 + d), z) for x, y, z in a]; q = [(x, AY + side * (y - .01 + d), z) for x, y, z in a]; b.hexa(o, q, shade(WOOD if rnd.random() < .7 else (0.36, 0.31, 0.26, 1), rnd.uniform(.72, 1.22)))
    b.done()
    for i in range(0, N + 1, 1):                              # the ribs, one at every plank end
        for side in (-1, 1):
            top = 1.0 + (.10 if (i * 7) % 5 else -.12) * (i % 2); pts = [(lambda p: (p[0], AY + side * max(.02, p[1] - .16), p[2]))(hull(i / N, min(1.12, top) * k / 8)) for k in range(9)]; [make_tube(f"Ark_Rib_{side:+d}_Stock_{i}{q}", part, .13, WOOD_DK, segments=5) for q, part in enumerate((pts[:3], pts[5:]) if side < 0 and i in (15, 16, 17, 18) else (pts,))]
    make_tube("Ark_Keel", [(lambda p: (p[0], AY, p[2] - .16))(hull(k / 20, 0)) for k in range(21)], .32, WOOD_DK, segments=8); make_tube("Ark_Stem", [(lambda p: (p[0] + .15, AY, p[2]))(hull(1.0, k / 8 * 1.12)) for k in range(9)], .34, WOOD_DK, segments=8); make_tube("Ark_SternPost", [(lambda p: (p[0] - .15, AY, p[2]))(hull(0, k / 6 * 1.06)) for k in range(7)], .30, WOOD_DK, segments=8)
    for side in (-1, 1):
        for s in (.5, .985): make_tube(f"Ark_Wale_{side:+d}{s}", [(lambda p: (p[0], AY + side * (p[1] + .12), p[2]))(hull(k / 24, s)) for k in range(25 if s < .6 else 23)], .16, shade(WOOD, .85), segments=6)
    st = Batch("Ark_Stern")                                    # the flat stern, half its boards gone
    for j in range(M):
        x, y, z = hull(0, j / M); x1, y1, z1 = hull(0, (j + 1) / M)
        if rnd.random() < .8: st.box((x + x1) / 2 - .05, AY, z + .02, .10, y + y1 - .05, z1 - z - .05, shade(WOOD, rnd.uniform(.7, 1.2)))
    st.done(); d = Batch("Ark_Decks")
    for lv, s in ((0, .30), (1, .62), (2, .95)):              # its decks: beams right through, boards in patches, stalls below
        for i in range(2, N - 2): x, y, z = hull(i / N, s); (d.box(x, AY, z - .24, .20, max(.3, 2 * y - .3), .22, WOOD_DK) if not (lv == 2 and i % 7 == 3) else None)
        for i in range(2, N - 3):
            x, y, z = hull((i + .5) / N, s)
            for k in range(-9, 9):
                if abs(k * .6 + .3) < y - .35 and rnd.random() < (.94, .72, .34)[lv] and not (14 < i < 20 and lv == 1 and -4 < k < 4): d.box(x, AY + k * .6 + .3, z - .02, AL / N + .02, .56, .06, shade(WOOD_LT, rnd.uniform(.6, 1.05)))
    for i in range(5, 30, 3):
        for lv, s in ((0, .30), (1, .62)):
            for side in (-1, 1): x, y, z = hull(i / N, s); [d.box(x, AY + side * (y - .6 - .28 * k), z, .07, .07, 1.9, WOOD) for k in range(8)]; d.box(x, AY + side * (y - 1.6), z + 1.85, .09, 2.3, .10, WOOD)
    d.done()
    for i in range(6):                                        # what is left of the house on the top deck
        x = 4 + 2.6 * i; z = hull(.4, .95)[2]; [beam(f"Ark_House_Post_{i}{k:+d}", (x, AY + k * 1.9, z), (x + .1 * i, AY + k * (1.9 - .12 * (i % 3)), z + 2.0), .18, .18, WOOD_DK) for k in (-1, 1)]; (beam(f"Ark_House_Rafter_{i}a", (x, AY - 1.9, z + 2.0), (x, AY, z + 3.1), .14, .16, WOOD_DK), beam(f"Ark_House_Rafter_{i}b", (x, AY + 1.9, z + 2.0), (x, AY, z + 3.1), .14, .16, WOOD_DK)) if i != 3 else None
    for k in (-1, 1): beam(f"Ark_House_Plate_{k:+d}", (4, AY + k * 1.9, hull(.4, .95)[2] + 2.0), (17, AY + k * 1.8, hull(.4, .95)[2] + 2.0), .14, .16, WOOD_DK)
    b = Batch("Ark_HouseRoof"); [b.box(4.2 + .42 * i, AY - 1.0, hull(.4, .95)[2] + 2.48, .38, 2.3, .05, shade(WOOD_LT, .6 + .1 * (i % 4)), pitch=.52) for i in range(18) if i % 5 != 2]; b.done()
    for i in range(12):                                       # the cradle: props from the ground to the bilge, blocks under the keel
        t = .06 + .078 * i; x = AX0 + AL * t; bx(f"Ark_Block_{i}", x - .35, x + .35, AY - .7, AY + .7, height(x, AY) - .4, AZ - .42, WOOD_DK)
        for side in (-1, 1): p = hull(t, .42); q = (p[0] + .3 * math.sin(i), AY + side * (p[1] + 2.0)); make_tube(f"Ark_Shore_{i}{side:+d}", [(q[0], q[1], height(*q) - .3), (p[0], AY + side * (p[1] + .05), p[2])], .15, WOOD, segments=7); bx(f"Ark_ShorePad_{i}{side:+d}", q[0] - .4, q[0] + .4, q[1] - .3, q[1] + .3, height(*q) - .3, height(*q) + .10, WOOD_DK)
    x0, x1 = AX0 + AL * .374, AX0 + AL * .453; p = hull(.41, .02); gz = height((x0 + x1) / 2, 21.0)
    b = Batch("Ark_Ramp"); n = 26; ya, yb, za, zb = 21.0, AY - 4.3, gz + .02, hull(.4, .30)[2] - .02
    for i in range(n): t = (i + .5) / n; b.box((x0 + x1) / 2, ya + (yb - ya) * t, za + (zb - za) * t, x1 - x0 - .4, (yb - ya) / n - .03, .07, shade(WOOD_LT, .7 + .1 * (i % 4)), pitch=math.atan2(zb - za, yb - ya))
    b.done(); [make_tube(f"Ark_Ramp_Rail_{k}", [(x, ya, za + 1.0), (x, yb, zb + 1.0)], .05, WOOD, segments=6) for k, x in enumerate((x0 + .15, x1 - .15))]; [rod(f"Ark_Ramp_Post_{k}{i}", (x, ya + (yb - ya) * t, height(x, ya + (yb - ya) * t) - .2), (x, ya + (yb - ya) * t, za + (zb - za) * t + 1.02), .05, WOOD) for k, x in enumerate((x0 + .15, x1 - .15)) for i, t in enumerate((0.02, .25, .5, .75, .92))]; [beam(f"Ark_Ramp_Bearer_{k}", (x, ya, za - .12), (x, yb, zb - .12), .12, .18, WOOD_DK) for k, x in enumerate((x0 + .35, x1 - .35))]; b = Batch("Ark_Ramp_Cleats"); [b.box((x0 + x1) / 2, ya + (yb - ya) * (i + .5) / 20, za + (zb - za) * (i + .5) / 20 + .07, x1 - x0 - .7, .05, .04, WOOD_DK, pitch=math.atan2(zb - za, yb - ya)) for i in range(20)]; b.done()


def cage(k, x, y, w, d, h, yaw, broken=False):
    """an animal cage of rough poles: a floor, corner posts, bars, a slatted top, its door hanging"""
    z = min(height(x + a * w / 2 * math.cos(yaw) - b * d / 2 * math.sin(yaw), y + a * w / 2 * math.sin(yaw) + b * d / 2 * math.cos(yaw)) for a in (-1, 1) for b in (-1, 1)); top = height(x, y) + .25; rnd = random.Random(k)
    def go():
        b = Batch(f"Cage_{k}"); c = shade(WOOD, .85 + .1 * (k % 3)); b.box(0, 0, top - z - .12, w, d, .12, WOOD_DK)
        for a in (-1, 0, 1):
            for e in (-1, 1): b.box(a * (w / 2 - .08), e * (d / 2 - .08), -.35, .16, .16, h + top - z + .35, WOOD_DK)
        for e in (-1, 1):
            for zz in (.05, h * .5, h - .12): b.box(0, e * (d / 2 - .06), top - z + zz, w, .12, .12, c); b.box(e * (w / 2 - .06), 0, top - z + zz, .12, d, .12, c)
            n = int(w / .26)
            for i in range(n):
                if e < 0 and abs((i + .5) / n - .5) < .16: continue                     # the doorway
                if rnd.random() < (.16 if broken else .05): continue
                b.box(-w / 2 + (i + .5) * w / n, e * (d / 2 - .06), top - z, .07, .07, h - .05, shade(c, rnd.uniform(.8, 1.2)))
            m = int(d / .26); [b.box(e * (w / 2 - .06), -d / 2 + (i + .5) * d / m, top - z, .07, .07, h - .05, shade(c, rnd.uniform(.8, 1.2))) for i in range(m) if rnd.random() > .06]
        n = int(w / .34); [b.box(-w / 2 + (i + .5) * w / n, 0, top - z + h - .02, .22, d + .15, .06, shade(WOOD_LT, rnd.uniform(.5, .9))) for i in range(n) if rnd.random() > (.35 if broken else .12)]
        dw = w * .30; a = 1.1; ox, oy = -dw / 2 + math.cos(-a) * dw / 2, -d / 2 + math.sin(-a) * dw / 2; [b.box(-dw / 2 + math.cos(-a) * dw * t, -d / 2 + math.sin(-a) * dw * t, top - z + .06, .06, .06, h - .3, c, yaw=-a) for t in (.05, .28, .5, .72, .95)]; [b.box(ox, oy, top - z + zz, dw, .08, .10, c, yaw=-a) for zz in (.10, h - .40)]; b.done()
    placed(go, (x, y, z), yaw)


def shack():
    x0, x1, y0, y1 = -13.2, -6.8, 10.8, 15.6; z = height(-10, 11); S = (0.44, 0.35, 0.27, 1); H = 2.7
    room("Shack", x0, x1, y0, y1, H, S, WOOD_DK, WOOD_DK, {"S": [(-8.2, 0, 2.05, .95), (-11.0, .9, 1.9, 1.4)], "E": [(13.4, .9, 1.9, 1.1)]}, z=z, t=.15); bx("Shack_Footing", x0 - .2, x1 + .2, y0 - .2, y1 + .2, z - 2.6, z - .1, (0.40, 0.38, 0.35, 1))
    window("Shack_Win_S", "S", y0, -11.0, z + .9, z + 1.9, 1.4, WOOD_LT, 3, 2, t=.15); window("Shack_Win_E", "E", x1, 13.4, z + .9, z + 1.9, 1.1, WOOD_LT, 2, 2, t=.15); door("Shack_Door", "S", y0, -8.2, (0.30, 0.34, 0.32, 1), w=.95, z=z, t=.15)
    loft("Shack_Roof", [[(x, y0 - 2.6, z + H - .15), (x, y0 - .2, z + H + .35), (x, (y0 + y1) / 2, z + H + 1.7), (x, y1 + .5, z + H - .05), (x, y1 + .5, z + H - .15), (x, (y0 + y1) / 2, z + H + 1.58), (x, y0 - .2, z + H + .23), (x, y0 - 2.6, z + H - .27)] for x in (x0 - .5, x1 + .5)], ROOF)
    for k, x in enumerate((x0 - .3, x1 + .3)): loft(f"Shack_Gable_{k}", [[(q, y0, z + H), (q, y1, z + H), (q, (y0 + y1) / 2, z + H + 1.5)] for q in ((x0 - .15, x0) if k == 0 else (x1, x1 + .15))], S)
    b = Batch("Shack_Boards"); [b.box(x0 + .1 + .32 * i, y0 - .17, z, .03, .04, H, shade(S, .6)) for i in range(20) if not (-8.75 < x0 + .1 + .32 * i < -7.65 or -11.8 < x0 + .1 + .32 * i < -10.2)]; [b.box(x1 + .17, y0 + .1 + .32 * i, z, .04, .03, H, shade(S, .6)) for i in range(15) if not 12.7 < y0 + .1 + .32 * i < 14.1]; [b.box(x0 - .4 + .45 * i, y0 - 2.75 + .35 * j, z + H - .10 + .073 * j, .05, .34, .04, shade(ROOF, .8)) for i in range(16) for j in range(7)]; b.done()
    bx("Shack_Porch", x0 - .4, x1 + .4, y0 - 2.5, y0 - .1, z - .16, z - .02, WOOD_LT); [beam(f"Shack_Post_{i}", (x, y0 - 2.35, height(x, y0 - 2.35) - .3), (x, y0 - 2.35, z + H - .25), .15, .15, WOOD) for i, x in enumerate((x0 - .2, -10.6, -9.2, x1 + .2))]; [bx(f"Shack_Step_{i}", -8.8, -7.6, y0 - 2.9 - .35 * i, y0 - 2.5 - .35 * i, z - 2.2, z - .25 - .22 * i, WOOD) for i in range(4)]
    make_cyl("Shack_Stove", (-12.2, 14.6, z + H + 1.4), .12, 2.0, (0.24, 0.23, 0.23, 1), segments=10)
    table("Workbench", -10.9, y0 - 1.0, 2.0, .7, .88, WOOD_LT, leg=.09, z=z - .02); make_rot_box("Workbench_Saw", (-11.2, y0 - 1.0, z + .89), (.70, .14, .02), STEEL, yaw=.2); make_rot_box("Workbench_SawGrip", (-10.82, y0 - .92, z + .90), (.14, .12, .035), WOOD, yaw=.2); make_rot_box("Workbench_Mallet", (-10.3, y0 - .95, z + .92), (.12, .24, .10), WOOD, yaw=.7)
    for i in range(26): r = i // 9; bx(f"Lumber_{i}", -5.4 + .02 * (i % 3), -1.0 - .1 * (i % 4), 12.2 + .24 * (i % 9), 12.42 + .24 * (i % 9), height(-3, 13) + .16 * r + .05, height(-3, 13) + .16 * r + .19, shade(WOOD_LT, .7 + .05 * (i % 7)))
    [bx(f"Lumber_Bearer_{i}", -4.8 + 1.6 * i, -4.6 + 1.6 * i, 12.1, 14.5, height(-3, 13) - .5, height(-3, 13) + .05, WOOD_DK) for i in range(3)]
    for i, (x, y) in enumerate(((-15.2, 9.6), (-15.6, 8.6), (-14.4, 9.0), (-4.6, 16.4), (-3.9, 17.1))): make_cyl(f"Stump_{i}", (x, y, height(x, y) + .16), .24 + .04 * (i % 3), .6, (0.44, 0.35, 0.26, 1), segments=12)


def board(k, x, y, w, h, yaw, col, arrow=0, post=1.3):
    """a hand-painted sign on two stakes; its words are left to the game, its arrow points the way"""
    z = height(x, y); c, s = math.cos(yaw), math.sin(yaw); [make_rot_box(f"Sign_{k}_Stake_{q:+d}", (x + c * q * w * .36, y + s * q * w * .36, z + (post + h) / 2 - .2), (.09, .09, post + h + .4), WOOD_DK, yaw=yaw) for q in (-1, 1)]
    F = lambda nm, u, zz, ww, hh, d, cc, r=0.0: make_rot_box(f"Sign_{k}_{nm}", (x + c * u + s * d, y + s * u - c * d, z + post + zz), (ww, .035, hh), cc, yaw=yaw, pitch=r)
    F("Board", 0, h / 2, w, h, .07, col); F("Batten", 0, h * .92, w * 1.02, .06, .10, shade(col, .6)); [F(f"Line_{i}", -w * .06 + .04 * (i % 2), h * (.70 - .22 * i), w * (.66 - .1 * i), h * .10, .095, (0.52, 0.14, 0.10, 1) if i == 0 else (0.16, 0.16, 0.15, 1)) for i in range(3)]
    if arrow: F("Shaft", arrow * w * .06, h * .10, w * .4, .07, .097, (0.52, 0.14, 0.10, 1)); [F(f"Head_{q:+d}", arrow * w * .24, h * .10 + q * .05, .20, .06, .097, (0.52, 0.14, 0.10, 1), r=-q * arrow * .7) for q in (-1, 1)]


def main():
    clear_scene(); rnd = random.Random(23)
    painted_ground("Hill", -40, 46, -8, 60, 1.0, height, tint, skirt=70)
    painted_ground("Hill_West", -130, -40, -8, 60, 5.0, height, tint, skirt=12); bx("Sea", -600, -78, -300, 400, -62, -60.2, SEA); bx("Land_South", -52, 200, -200, -8, -3, -.12, TURF); bx("Land_North", -60, 200, 60, 260, 0, 14.8, TURF); bx("Land_East", 46, 200, -8, 60, -2, 6, TURF)
    bx("Road", -200, 200, -13.4, -7.6, -.4, .02, (0.30, 0.30, 0.31, 1)); [bx(f"Road_Dash_Stock_{i}", -60 + 5 * i, -57.6 + 5 * i, -10.56, -10.44, .02, .03, (0.76, 0.66, 0.30, 1)) for i in range(24)]
    ark(); shack()
    for k, (x, y, w, d, h, a, br) in enumerate(((13.0, 3.8, 4.2, 2.6, 2.3, -.08, False), (18.5, 9.5, 4.6, 3.0, 2.5, .05, True), (8.6, 9.8, 2.8, 2.0, 1.6, .12, False), (13.0, 14.6, 3.4, 2.4, 2.0, -.05, True), (19.0, 18.6, 3.8, 2.6, 2.2, .1, False), (-1.6, 6.8, 2.6, 1.8, 1.3, .2, False), (9.6, 17.2, 2.8, 2.0, 1.7, .0, False), (-2.6, 21.4, 2.6, 2.0, 1.6, -.15, True), (25.5, 14.0, 4.4, 2.8, 2.4, .1, False), (26.0, 23.0, 4.0, 2.6, 2.2, .0, True), (14.5, 24.0, 2.6, 2.0, 1.5, .1, False), (-9.4, 23.4, 3.0, 2.2, 1.8, .1, False), (31.5, 5.0, 4.0, 2.8, 2.4, -.1, False), (2.0, 26.0, 2.2, 1.8, 1.3, .2, True))): cage(k, x, y, w, d, h, a, br)
    board(0, -2.4, -4.6, 1.9, 1.15, .22, (0.80, 0.76, 0.66, 1), 1); board(1, -9.6, -4.9, 1.4, .8, .15, (0.56, 0.62, 0.62, 1), 1, 1.0); board(2, 6.8, -3.6, 1.1, .7, -.3, (0.74, 0.62, 0.40, 1), 0, 1.1); board(3, 6.6, 24.6, 1.2, .7, .1, (0.80, 0.76, 0.66, 1), 1, 1.0); board(4, 5.8, 10.6, .9, .5, -.1, (0.70, 0.66, 0.58, 1), 1, .9)
    make_rot_box("OfferingBox", (-1.0, -3.9, height(-1, -3.9) + .95), (.34, .28, .30), (0.42, 0.24, 0.18, 1), yaw=.2); bx("OfferingBox_Post", -1.05, -.95, -3.95, -3.85, height(-1, -3.9) - .3, height(-1, -3.9) + .82, WOOD_DK)
    pts = [(-22 + 2.6 * i, -4.2 + .1 * math.sin(i), 0) for i in range(9)] ; P = [(x, y, height(x, y)) for x, y, _ in pts]
    for i, p in enumerate(P): beam(f"RailFence_Post_{i}", (p[0], p[1], p[2] - .3), (p[0], p[1], p[2] + 1.15), .15, .15, WOOD_DK)
    for i, (a, b) in enumerate(zip(P, P[1:])): [beam(f"RailFence_Rail_{i}{z}", (a[0], a[1], a[2] + z), (b[0], b[1], b[2] + z + (.12 if i == 4 else 0)), .07, .13, WOOD) for z in (.5, .95) if not (i == 5 and z > .6)]
    for i, (x, y, h, r) in enumerate(((-17, 24, 13, 2.6), (-14, 28, 15, 2.8), (-20, 30, 14, 2.6), (-12, 33, 12, 2.4), (-17, 14, 9, 2.0), (-20, 8, 11, 2.2), (-22, 18, 10, 2.1), (-15.5, 3.6, 7, 1.6), (38, 30, 16, 3), (41, 38, 18, 3.2), (36, 47, 15, 2.8), (39, 22, 14, 2.6), (28, 48, 13, 2.6), (15, 49, 14, 2.6), (3, 48, 15, 2.8), (-8, 45, 14, 2.6), (43, 12, 13, 2.6), (40, 3, 11, 2.3), (-24, 1, 8, 1.8), (22, 52, 16, 3), (-3, 52, 17, 3), (9, 54, 16, 3))): fir(f"Fir_{i}", x, y, height(x, y) - .2, h, r, seed=i)
    for i in range(26): x = -46 + 4.2 * i; fir(f"FarFir_{i}", x, 64 + 5 * (i % 3), 14.6 if x > -30 else height(x, 58), 14 + 3 * (i % 4), 3.0, seed=i + 40)
    for i in range(150):
        x, y = rnd.uniform(-21, 34), rnd.uniform(-5, 28)
        if abs(x - path_x(y)) < 1.7 or (-14 < x < -5.6 and 7 < y < 17): continue
        z = height(x, y)
        if i % 3 == 0: ball(f"Brush_{i}", x, y, z + .22, rnd.uniform(.4, .85), shade((0.24, 0.30, 0.15, 1), rnd.uniform(.8, 1.25)), squash=.7, noise=.25, seed=i)
        else: grass(f"Tussock_{i}", x, y, z, rnd.uniform(.3, .7), rnd.uniform(.25, .45), shade((0.42, 0.42, 0.20, 1), rnd.uniform(.7, 1.2)), 10, i)
    from _props.trees import make_fern
    for i, (x, y) in enumerate(((-5.5, -3.6), (-6.6, -2.8), (.6, -3.2), (3.8, -1.8), (-12, -3), (9.4, -1.2), (1.0, 3.4), (-4.4, 2.4))): make_fern(f"Fern_{i}", x, y, 1.0, 9, (0.28, 0.40, 0.20, 1), height(x, y))
    for i, (x, y, r) in enumerate(((-120, 60, 9), (-150, 90, 14), (-135, 20, 7), (-190, 130, 20), (-230, 60, 12))): make_blob(f"SeaStack_{i}", (x, y, -58), r, (0.26, 0.25, 0.27, 1), noise=.24, seed=i, squash=1.1)
    for i in range(7): make_blob(f"Headland_{i}", (-70 - 30 * i, 180 + 22 * i, -50), 46, (0.24, 0.29, 0.26, 1), noise=.14, seed=i, squash=.95 - .06 * i, rings=6, segments=10)
    out("ark_hillside", gamma=.68)


if __name__ == "__main__": main()
