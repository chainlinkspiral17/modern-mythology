"""The east hill on the way to Tulsa — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep20_sisters_wyrd.json:
  8  "Wind came fast down the east hill shear, something of a howl also eager to
      rip the wrap from fingers, the blanket from back. The pack animals huffed
      displeasure with detached quizzical instinct, hoof stomping in multiples"
  9  "The Padre … holy relics in waiting"
  13 "He was on the way to Tulsa, where it all began."
Laid out after the painting the scene shows (vol5_prelude_ep20_sisters_wyrd.jpg):
the hill going up steep on the left to its broken crest, the narrow trail across
its face, rocks and blown grass, the plain far below on the right.
The Padre is not built (people stand in the game). His four loaded mules are, as
the text names them: every part begins "PackMule_", so a preset's "strip" takes
them out if they are to be live figures instead.

The trail runs north (+y) from (0, -22) to (0, 40) at about z 0 rising to 4; the
hill goes up to the west (-x), the drop is east (+x).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob, make_taper_cyl
from _props.stage_kit import *

ROCK, EARTH, STRAW, PLAIN = (0.48, 0.46, 0.44, 1), (0.52, 0.45, 0.37, 1), (0.66, 0.57, 0.38, 1), (0.56, 0.52, 0.40, 1)


def trail_x(y): return 1.5 * math.sin(y * .11) + .5 * math.sin(y * .31)
def trail_z(y): return .055 * (y + 10) + .35 * math.sin(y * .13)


def height(x, y):
    u = x - trail_x(y); z = trail_z(y); w = .95
    ridge = 15.5 + 3.2 * math.sin(y * .10 + 1) + 1.8 * math.sin(y * .27) - .10 * y
    if u < -w: d = -u - w; z += min(ridge + (max(0, d - 24)) * -.35, .28 * d + .042 * d * d * (1 - min(1, d / 60)))      # up to the crest
    elif u > w: d = u - w; z -= .22 * d + .030 * d * d if d < 16 else .22 * 16 + .030 * 256 + min(34, (d - 16) * .85)       # and down
    k = max(0, min(1, (abs(u) - w) / 2.5)); z += k * (.42 * math.sin(x * .8 + y * .5) * math.sin(y * .62 - x * .3) + .22 * math.sin(x * 1.7 + 1) * math.sin(y * 1.45)) + .035 * math.sin(y * 2.1) * (1 - k)
    return max(-38.0, z)


def mule(n, y, s, coat, load, lean=0.0):
    """a loaded mule on the trail, its nose to the south (-y)"""
    P0 = "PackMule_%d" % n; x0 = trail_x(y) + lean; dk, nose = shade(coat, .6), shade(coat, 1.5); g = lambda dy: height(trail_x(y + dy) + lean, y + dy); z0 = (g(-.6 * s) + g(.6 * s)) / 2; tilt = math.atan2(g(-.6 * s) - g(.6 * s), 1.2 * s)
    P = lambda u, v, z: (x0 + u * s, y + (v * math.cos(tilt)) * s, z0 + (z - v * math.sin(tilt)) * s)
    body = make_soft_box(f"{P0}_Barrel", P(0, .02, 1.02), (.50 * s, 1.30 * s, .56 * s), coat, round=.7, puff=.05); make_soft_box(f"{P0}_Rump", P(0, .52, 1.08), (.48 * s, .52 * s, .56 * s), coat, round=.8); make_soft_box(f"{P0}_Chest", P(0, -.52, 1.02), (.42 * s, .46 * s, .58 * s), coat, round=.8)
    make_tube(f"{P0}_Neck", [P(0, -.55, 1.08), P(0, -.82, 1.22), P(0, -1.04, 1.32)], .15 * s, coat, segments=10); make_tube(f"{P0}_Mane", [P(0, -.55, 1.26), P(0, -.78, 1.38), P(0, -.98, 1.48)], .045 * s, dk, segments=6)
    make_tube(f"{P0}_Head", [P(0, -1.00, 1.36), P(0, -1.20, 1.24), P(0, -1.42, 1.02)], .105 * s, coat, segments=10); ball(f"{P0}_Muzzle", *P(0, -1.45, .99), .098 * s, nose, squash=.95); ball(f"{P0}_Poll", *P(0, -1.01, 1.37), .125 * s, coat)
    for k in (-1, 1):
        make_tube(f"{P0}_Ear{k:+d}", [P(k * .06, -.98, 1.45), P(k * .10, -.93, 1.62), P(k * .11, -.88, 1.74)], .032 * s, dk, segments=6); ball(f"{P0}_Eye{k:+d}", *P(k * .095, -1.13, 1.32), .022 * s, (0.08, 0.07, 0.06, 1))
        for nm, v, step in (("Fore", -.50, .14 * k), ("Hind", .56, -.12 * k)):
            u = k * .15; foot_y = y + (v + step) * s; fz = height(x0 + u * s, foot_y); top = P(u, v, .92); foot = (x0 + u * s, foot_y, fz + .05 * s); knee = (top[0], (top[1] + foot[1]) / 2 - (.03 if nm == "Fore" else -.05) * s, top[2] * .45 + foot[2] * .55)
            make_tube(f"{P0}_{nm}{k:+d}_Upper", [top, knee], .078 * s, coat, segments=8); make_tube(f"{P0}_{nm}{k:+d}_Lower", [knee, foot], .046 * s, dk, segments=8); make_taper_cyl(f"{P0}_{nm}{k:+d}_Hoof", (foot[0], foot[1], fz + .045 * s), .07 * s, .055 * s, .10 * s, (0.16, 0.14, 0.13, 1), segments=10)
    make_tube(f"{P0}_Tail", [P(0, .78, 1.20), P(0, .92, .98), P(.06, .98, .62)], .035 * s, dk, segments=6)
    # the pack: a blanket, two canvas panniers, a roll across the top, its ropes
    make_soft_box(f"{P0}_Blanket", P(0, .06, 1.22), (.56 * s, .92 * s, .22 * s), (0.50, 0.32, 0.24, 1), round=.5)
    for k in (-1, 1): make_soft_box(f"{P0}_Pannier{k:+d}", P(k * .36, .06, 1.10), (.28 * s, .74 * s, .52 * s), load, round=.35, puff=.05); [make_tube(f"{P0}_Strap{k:+d}{q}", [P(k * .10, v, 1.42), P(k * .42, v, 1.38), P(k * .525, v, 1.12), P(k * .40, v, .84)], .016 * s, dk, segments=5) for q, v in enumerate((-.12, .24))]
    make_soft_box(f"{P0}_Top", P(0, .06, 1.44), (.62 * s, .66 * s, .26 * s), shade(load, 1.08), round=.5, puff=.1); make_cyl(f"{P0}_Roll", P(0, .06, 1.61), .085 * s, .78 * s, (0.46, 0.36, 0.28, 1), axis="X", segments=12)
    make_tube(f"{P0}_Halter", [P(-.115, -1.27, 1.16), P(0, -1.23, 1.30), P(.115, -1.27, 1.16)], .012, dk, segments=5)
    return P(0, -1.36, 1.0), P(0, .74, 1.1)


def main():
    clear_scene(); rnd = random.Random(11)
    def tint(x, y, z):
        u = x - trail_x(y); e = .5; sl = abs(height(x + e, y) - height(x - e, y)) + abs(height(x, y + e) - height(x, y - e)); n = .94 + .07 * math.sin(x * 2.3) * math.sin(y * 1.9)
        if abs(u) < 1.05: return shade(EARTH, 1.12 * n)
        if z < -30: return PLAIN
        return shade(ROCK if sl > 1.75 else STRAW if sl < 1.05 else EARTH, n)
    painted_ground("Hill", -46, 58, -40, 62, 1.0, height, tint, skirt=44)   # the skirt below the lowest land, or the whole sheet is turned inside out
    bx("Plain", 30, 500, -300, 400, -40, -37.7, PLAIN); [make_blob(f"Plain_Butte_{i}", (150 + 40 * i, 60 + 70 * (i % 3) - 40 * i, -38), 16 + 4 * i, (0.44, 0.43, 0.44, 1), noise=.12, seed=i, squash=.45) for i in range(4)]
    # the string of mules, a lead rope from tail to nose
    ends = [mule(i, y, s, c, l) for i, (y, s, c, l) in enumerate(((1.0, 1.0, (0.34, 0.25, 0.19, 1), (0.66, 0.60, 0.48, 1)), (4.6, .96, (0.40, 0.29, 0.21, 1), (0.60, 0.55, 0.46, 1)), (8.3, .98, (0.30, 0.27, 0.25, 1), (0.64, 0.57, 0.44, 1)), (12.2, .92, (0.44, 0.34, 0.25, 1), (0.58, 0.54, 0.46, 1))))]
    for i in range(3): make_tube(f"PackMule_Rope_{i}", catenary(ends[i + 1][0], ends[i][1], .22), .013, (0.62, 0.54, 0.40, 1), segments=5)
    # outcrops: the shear above the trail, broken ribs of rock, boulders on the edge
    for i, (u, y, r, sq) in enumerate(((-3.6, -5.5, 1.5, .8), (-4.6, -2.6, 1.2, .9), (-3.4, 6.0, 1.0, .7), (-5.2, 10.5, 1.7, .9), (-4.2, 16.5, 1.4, .8), (-7.5, 2.5, 2.0, .9), (-9.0, 8.0, 2.4, .9), (-8.0, -8.0, 2.1, .8), (2.4, -4.5, .8, .7), (2.9, 3.2, .7, .7), (2.5, 9.6, .9, .7), (3.2, 15.5, 1.0, .7), (-3.0, 22, 1.3, .8), (4.6, -9, 1.3, .7), (-12.5, 14, 2.8, .9), (-13, -2, 2.8, 1.0), (6.5, 6, 1.4, .7), (-6, 24, 2.0, .9))): x = trail_x(y) + u; rock(f"Outcrop_{i}", x, y, height(x, y) - .15 * r, r, shade(ROCK, rnd.uniform(.85, 1.12)), i, sq); rock(f"Outcrop_{i}_b", x + r * .7, y + r * .5, height(x + r * .7, y + r * .5) - .1, r * .55, shade(ROCK, rnd.uniform(.85, 1.12)), i + 40, sq)
    for i in range(26):                                   # the crest, slabs leaning out of the wind
        y = -26 + 3.1 * i; x = trail_x(y) - 19 - 2.5 * math.sin(i * 1.3); z = height(x, y); make_rot_box(f"Crest_Slab_{i}", (x, y, z + .6), (2.0 + rnd.random(), 1.6 + rnd.random() * 1.4, 2.4 + 2.2 * rnd.random()), shade(ROCK, rnd.uniform(.75, 1.05)), yaw=rnd.uniform(-.6, .6), pitch=rnd.uniform(-.35, -.05), roll=rnd.uniform(-.2, .2))
    for i in range(120): y = rnd.uniform(-14, 26); u = rnd.uniform(-1.25, 1.35); x = trail_x(y) + u; rock(f"Trail_Stone_Stock_{i}", x, y, height(x, y), rnd.choice([.05, .07, .09, .13]), shade(ROCK, rnd.uniform(.85, 1.2)), i)
    for i in range(110):                                  # grass, all blown one way: down the hill, east
        y = rnd.uniform(-14, 30); u = rnd.choice([-1, 1]) * (1.3 + abs(rnd.gauss(0, 3.2))); x = trail_x(y) + u; z = height(x, y); h = rnd.uniform(.35, .75); c = shade(STRAW, rnd.uniform(.9, 1.25))
        for k in range(8): a = k * 2.399; q = .16 * math.sqrt((k + .5) / 8); X, Y = x + math.cos(a) * q, y + math.sin(a) * q; make_tube(f"Blown_Grass_{i}_Stock_{k}", [(X, Y, z - .05), (X + .10 * h, Y + .03, z + h * .55), (X + .55 * h, Y + .10 * math.sin(a), z + h * (.72 + .1 * math.sin(k)))], .014, c, segments=4)
    for i, (u, y, h) in enumerate(((-6.5, 19, 2.6), (5.5, 13, 2.2), (-10.5, -11, 3.0))):     # three bare bent trees
        x = trail_x(y) + u; z = height(x, y); B = (0.36, 0.32, 0.29, 1); make_tube(f"Bent_Tree_{i}", [(x, y, z - .2), (x + .12 * h, y, z + .4 * h), (x + .38 * h, y + .05, z + .74 * h), (x + .75 * h, y + .1, z + .92 * h)], .07 * h ** .5, B, segments=8)
        for k in range(5): t = .42 + .12 * k; bxx, bz = x + (.12 + (t - .4) * .95) * h, z + (.4 + (t - .4) * .95) * h; make_tube(f"Bent_Tree_{i}_Limb_{k}", [(bxx, y, bz), (bxx + .28 * h, y + (.18 if k % 2 else -.18) * h, bz + .12 * h), (bxx + .55 * h, y + (.28 if k % 2 else -.24) * h, bz + .10 * h)], .028 * h ** .5, B, segments=6)
    for i, y in enumerate((-9, 18.5)):                    # cairns that mark the way
        x = trail_x(y) + 1.5; z = height(x, y); [rock(f"Cairn_{i}_{k}", x + .04 * math.sin(k * 2), y + .04 * math.cos(k * 3), z + .17 * k, .30 - .045 * k, shade(ROCK, .95 + .05 * (k % 3)), k + i * 7, .6) for k in range(5)]
    out("sisters_wyrd_hill", gamma=.72)
    print("EYES", [(round(trail_x(y) + u, 2), y, round(height(trail_x(y) + u, y) + 1.65, 2)) for u, y in ((.2, -7), (-.3, -4), (3.2, -1), (2.6, 6), (.4, 18), (-2.8, 3.5), (-5.5, -3), (.1, 24), (-6.5, 14), (.3, -13), (-6, 19), (-4.5, 21), (-6, 21.5), (3.4, 21))])


if __name__ == "__main__": main()
