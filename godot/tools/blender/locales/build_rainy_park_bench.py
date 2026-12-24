"""The park bench with the field guide, in the rain — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep21_field_guide.json:
  7  "A field guide written by a student, left on a park bench. Plasteek pages,
      slick and glowy with rain, animated menus and transitions unspooling in an
      endless loop."
Laid out after the painting the scene shows (vol5_prelude_ep21_field_guide.jpg):
the iron and board bench at the edge of a paved walk, the open glowing book on
its boards, one lamp post, autumn trees, a low iron rail on a lake, lit towers
across the water. The text names no park and no hour; dusk is the painting's.
The bench faces south (-y) with its back to the lake's side trees; the lake lies
east (+x). The walk runs east-west in front of it.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob, make_prism
from _props.stage_kit import *

IRON, BOARD, PAVE, GRASS, WATER, LAMP = (0.18, 0.19, 0.20, 1), (0.30, 0.26, 0.23, 1), (0.40, 0.38, 0.37, 1), (0.30, 0.34, 0.22, 1), (0.28, 0.33, 0.40, 1), (1.0, 0.84, 0.52, 1)
LEAF = [(0.66, 0.40, 0.16, 1), (0.74, 0.54, 0.22, 1), (0.52, 0.28, 0.15, 1), (0.44, 0.40, 0.22, 1)]


def bench(name, x, y, yaw=0.0, L=1.95):
    """cast scrolled ends, boards for the seat and the back; it faces local -y"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
    for i in range(5): v = -.24 + .115 * i; make_rot_box(f"{name}_Seat_{i}", P(0, v, .445 - .05 * (v + .24) * .6), (L, .095, .04), BOARD, yaw=yaw, roll=-.05)
    for i in range(4): make_rot_box(f"{name}_Back_{i}", P(0, .285 + .035 * i, .56 + .125 * i), (L, .035, .10), BOARD, yaw=yaw, roll=-.28)
    for k in (-1, 0, 1):
        u = k * (L / 2 - .10); t = .028 if k else .022
        make_tube(f"{name}_End{k:+d}_Back", [P(u, .34, .0), P(u, .24, .20), P(u, .25, .42), P(u, .33, .62), P(u, .43, .98), P(u, .47, 1.02)], t, IRON, segments=8); make_tube(f"{name}_End{k:+d}_Front", [P(u, -.36, .0), P(u, -.27, .10), P(u, -.24, .26), P(u, -.30, .40)], t, IRON, segments=8); make_tube(f"{name}_End{k:+d}_Rail", [P(u, -.30, .405), P(u, 0, .395), P(u, .25, .375)], t, IRON, segments=8); make_tube(f"{name}_End{k:+d}_Brace", [P(u, -.25, .16), P(u, 0, .25), P(u, .24, .17)], .016, IRON, segments=6)
        if k: make_tube(f"{name}_Arm{k:+d}", [P(u, .34, .66), P(u, .10, .70), P(u, -.22, .69), P(u, -.33, .63), P(u, -.32, .55), P(u, -.24, .54), P(u, -.23, .60)], .024, IRON, segments=8); rod(f"{name}_ArmPost{k:+d}", P(u, -.26, .40), P(u, -.24, .68), .018, IRON)
    return P


def lamp_post(name, x, y, h=3.7):
    make_lathe(name, (x, y, 0), [(0, 0), (.22, 0), (.22, .10), (.16, .16), (.14, .50), (.09, .62), (.10, .70), (.055, .80), (.045, h - .55), (.08, h - .50), (.04, h - .42), (.05, h - .30), (.13, h - .22), (.13, h - .18), (0, h - .18)], IRON, segments=16)
    make_lathe(f"{name}_Lantern", (x, y, h - .18), [(0, 0), (.10, 0), (.17, .34), (.13, .42), (0, .42)], LAMP, segments=8); make_lathe(f"{name}_Cap", (x, y, h + .22), [(0, 0), (.20, 0), (.12, .10), (.04, .16), (.03, .24), (0, .28)], IRON, segments=8)
    for k in range(4): a = k * math.pi / 2 + .4; rod(f"{name}_Bar_{k}", (x + math.cos(a) * .105, y + math.sin(a) * .105, h - .18), (x + math.cos(a) * .175, y + math.sin(a) * .175, h + .17), .010, IRON, 5)


def main():
    clear_scene(); rnd = random.Random(9)
    def h(x, y):
        if x > 9.6: return max(-1.2, -.05 - (x - 9.6) * .5)
        north = max(0, y - 1.4); return (.0 if y < 1.0 else 0) + min(1.5, .045 * north ** 1.35) * max(0, min(1, (8.5 - x) / 4)) + .03 * math.sin(x * .9) * math.sin(y * 1.1) * min(1, north) - (.02 if -5.4 < y < 1.2 else 0)
    painted_ground("Park", -40, 14, -36, 40, 1.0, h, lambda x, y, z: shade(GRASS, .95 + .08 * math.sin(x * 1.9) * math.sin(y * 1.4)), skirt=3)
    # the walk of flat stones, wet; a round of it under the lamp; puddles
    bx("Walk", -40, 8.6, -3.9, -.95, -.10, .012, shade(PAVE, .72)); 
    for i in range(54):
        for j in range(3): x = -39.6 + .9 * i + .45 * (j % 2); (x < 8.1) and make_box(f"Walk_Stone_Stock_{i}{j}", (x, -3.42 + .98 * j, .014), (.87, .95, .016), shade(PAVE, rnd.uniform(.88, 1.10)))
    bx("Bench_Pad", -1.9, 1.9, -.97, .85, -.10, .014, shade(PAVE, .85)); [make_box(f"Bench_Pad_Stone_Stock_{i}{j}", (-1.52 + .76 * i, -.67 + .60 * j, .016), (.73, .57, .016), shade(PAVE, rnd.uniform(.88, 1.08))) for i in range(5) for j in range(3)]
    bx("Shore_Walk", 5.6, 8.6, -36, 40, -.10, .012, shade(PAVE, .72)); [make_box(f"Shore_Stone_Stock_{i}{j}", (6.1 + .98 * j, -35.5 + .9 * i + .45 * (j % 2), .014), (.95, .87, .016), shade(PAVE, rnd.uniform(.88, 1.10))) for i in range(83) for j in range(3)]
    for i, (x, y, a, b) in enumerate(((-1.2, -2.1, .8, .4), (2.6, -2.9, 1.0, .5), (.7, -1.5, .5, .28), (6.9, -1.0, .8, .6), (-4.6, -2.7, 1.1, .45), (6.6, 4.4, .7, .9))): make_prism(f"Puddle_{i}", (x, y, .024), [(math.cos(t * math.tau / 18) * a * (1 + .15 * math.sin(t * 2.2)), math.sin(t * math.tau / 18) * b * (1 + .15 * math.cos(t * 1.7))) for t in range(18)], .006, WATER)
    # the bench and the book left open on it
    P = bench("Bench", 0, 0); a = .22; c, s = math.cos(a), math.sin(a); B = lambda u, v, z: (-.18 + u * c - v * s, -.03 + u * s + v * c, z)
    make_rot_box("FieldGuide_Cover", B(0, 0, .467), (.64, .42, .012), (0.20, 0.24, 0.28, 1), yaw=a)
    for k in (-1, 1):
        make_rot_box(f"FieldGuide_Pages{k:+d}", B(k * .155, 0, .488), (.305, .39, .028), (0.86, 0.92, 0.94, 1), yaw=a, pitch=k * .07); make_rot_box(f"FieldGuide_Screen{k:+d}", B(k * .155, 0, .5045), (.275, .35, .006), (0.46, 0.80, 0.86, 1), yaw=a, pitch=k * .07)
        make_rot_box(f"FieldGuide_Plate{k:+d}", B(k * .155, .05, .5085), (.20, .17, .004), (0.34, 0.62, 0.46, 1) if k < 0 else (0.62, 0.52, 0.80, 1), yaw=a, pitch=k * .07); [make_rot_box(f"FieldGuide_Menu{k:+d}_{i}", B(k * .155 - .04, -.09 - .03 * i, .5085), (.15, .012, .004), (0.92, 0.97, 0.98, 1), yaw=a, pitch=k * .07) for i in range(3)]
    bench("Bench_Far", -9.5, 0.1); bench("Bench_Shore", 5.0, 9.0, yaw=math.pi / 2)
    lamp_post("Lamp", 2.75, .55); lamp_post("Lamp_W", -7.0, .55); lamp_post("Lamp_Shore", 5.2, 12.5); lamp_post("Lamp_S", 5.2, -9.5); lamp_post("Lamp_FarW", -18, .55)
    make_lathe("Litter_Bin", (-2.75, .35, 0), [(0, 0), (.23, 0), (.27, .78), (.29, .80), (.27, .84), (.22, .84), (.20, .10), (0, .10)], IRON, segments=20)
    # fallen leaves on the boards and the stones
    for i in range(16): u, v = rnd.uniform(-.9, .9), rnd.uniform(-.22, .2); (abs(u + .18) > .38) and make_rot_box(f"Bench_Leaf_{i}", P(u, v, .474), (.075, .06, .008), LEAF[i % 4], yaw=rnd.uniform(0, 6), pitch=.1)
    for i in range(330): x, y = rnd.uniform(-10, 8.6), rnd.choice([rnd.uniform(-4.2, .9), rnd.uniform(-9, 9)]); make_rot_box(f"Leaf_Stock_{i}", (x, y, max(.03, h(x, y) + .02)), (.09, .07, .010), LEAF[i % 4], yaw=rnd.uniform(0, 6), pitch=rnd.uniform(-.15, .15), roll=rnd.uniform(-.15, .15))
    # the rail along the water, the lake, the far bank and the lit towers
    for i in range(38): y = -36 + 2.0 * i; make_lathe(f"Shore_Post_{i}", (8.85, y, 0), [(0, -.1), (.05, -.1), (.05, .78), (.07, .82), (.05, .88), (.06, .94), (0, 1.0)], IRON, segments=8)
    for z in (.14, .78): rod(f"Shore_Rail_{z}", (8.85, -36, z), (8.85, 38, z), .020, IRON)
    for i in range(296): make_cyl(f"Shore_Rail_Stock_{i}", (8.85, -35.9 + .25 * i, .46), .009, .64, IRON, segments=5)
    bx("Shore_Edge", 8.6, 9.6, -36, 40, -.6, .02, (0.34, 0.33, 0.32, 1)); bx("Water_Lake", 9.4, 120, -120, 120, -1.0, -.42, WATER)
    bx("Far_Bank", 44, 90, -90, 90, -1, .6, (0.22, 0.25, 0.20, 1)); [ball(f"Far_Bank_Tree_{i}", 45.5 + 1.2 * math.sin(i * 2), -44 + 3.1 * i, 2.0, 2.6 + .8 * math.sin(i * 1.7), shade(LEAF[i % 4], .7), squash=.95, noise=.15, seed=i) for i in range(30)]
    y = -230                                              # the towers stand well off, so that they hold still from one angle to the next
    k = 0
    while y < 260:
        w = rnd.uniform(18, 32); hh = rnd.uniform(48, 150); x = 235 + rnd.uniform(0, 30); c = shade((0.34, 0.36, 0.42, 1), rnd.uniform(.8, 1.2)); bx(f"Tower_{k}", x, x + 24, y, y + w - 2, 0, hh, c); bx(f"Tower_{k}_Top", x + 5, x + 18, y + 4, y + w - 6, hh, hh + rnd.uniform(4, 12), c); y += w; k += 1
    # the trees: one leaning over the bench, the rows behind it and across the walk
    for i, (x, y, hh, r) in enumerate(((-3.4, 2.9, 8.5, 3.3), (1.0, 5.2, 9.5, 3.6), (-9, 4.5, 9, 3.5), (4.3, 4.6, 7.0, 2.4), (-6, 10, 10, 3.8), (-15, 6, 10, 3.8), (-1.5, 13, 10, 3.8), (-11.5, 16, 11, 4), (-20, 12, 11, 4), (-6.5, -7.8, 9, 3.4), (.8, -8.8, 9.5, 3.5), (-13.5, -8.2, 9, 3.5), (-20, -9.5, 10, 3.8), (3.6, -14.5, 9, 3.4), (-4, -16, 10, 3.8), (-11, -17, 10, 3.8), (-24, 1.8, 10, 3.6), (3.9, 20, 9.5, 3.5), (-3, 24, 11, 4), (3.6, -25, 9.5, 3.5))): tree(f"Park_Tree_{i}", x, y, hh, r, z=h(x, y), col=LEAF[(i * 3) % 4], bark=(0.24, 0.20, 0.18, 1), seed=i)
    for i, (x, y, r) in enumerate(((-1.9, 1.75, .62), (-.6, 1.95, .7), (.8, 1.85, .6), (1.9, 2.1, .7), (-4.8, 1.9, .7), (-6.0, 2.2, .8), (4.2, 2.3, .6), (-8.2, 2.0, .7), (-2.2, -5.4, .7), (2.8, -5.6, .8), (-8, -5.5, .8))): bush(f"Park_Bush_{i}", x, y, r, r * 1.5, h(x, y) - .05, (0.26, 0.30, 0.18, 1), i)
    out("rainy_park_bench", gamma=.8)


if __name__ == "__main__": main()
