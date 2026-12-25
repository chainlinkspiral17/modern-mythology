"""The first cabinet in the hall, the beach — vol 8, chapter 37, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from vol8_ch37_letter.json:
  node 45 "The beach was the first cabinet in the hall."
  node 46, 47 "It had no marquee and no name. It was plain wood, painted once a very dark
          blue and never painted again, chipped at the corners … the side art was not
          printed but drawn, in pencil, by hand: waves, a line of them … There was a coin
          slot, and one stick, and one button."
  node 49 "A beach at evening. Wet sand. A black rock out in the shallows with a hole
          worn through it."
  node 52 "from four cabinets away"
  node 61, 62 "a dead cabinet across the aisle … the dead glass of that cabinet was dark,
          and smooth, and a little curved"
and vol8_ch37_letter_b 45, 85: a token set down flat on the painted wood; the gritty floor.
Laid out after vol8_beach_cabinet.jpg: the dark blue cabinet near on the left, the rusted
dead one across from it, a tall library hall with galleries of books running to an arched
window. The painting gives the cabinet a printed sunset on its side and a dark screen; the
text has pencilled waves and the beach on the screen, and the set follows the text.

The aisle runs north (+y); its wall of beginnings is at y 0. The beach stands at (-1.75, 2.6)
looking east, the dead cabinet at (1.75, 2.75) looking west. Hall x -6.5..6.5, y 0..34,
9 m high, book galleries on both sides behind square piers.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, bpy
from _props.stage_kit import *
from _props.stage_kit_b import Batch, placed, plate
from _props.stage_kit_c8 import *

WOOD, WOOD_DK, FLOOR = (0.40, 0.27, 0.19, 1), (0.29, 0.20, 0.15, 1), (0.44, 0.29, 0.20, 1)
NAVY, CHIP = (0.13, 0.19, 0.30, 1), (0.56, 0.44, 0.31, 1)
X, D, H = 6.5, 34.0, 9.0


def turned(prefix, x, y, yaw):
    """swing everything called `prefix` from the origin to its place"""
    if not bpy: return
    c, s = math.cos(yaw), math.sin(yaw)
    for o in bpy.data.objects:
        if o.name.startswith(prefix + "_"):
            for v in o.data.vertices: a, b = v.co.x, v.co.y; v.co.x, v.co.y = x + a * c - b * s, y + a * s + b * c
            o.data.update()


def the_beach():
    n = "Beach"; w = .68; arcade(n, 0, 0, 0, NAVY, NAVY, marquee=shade(NAVY, .9), screen=(0.20, 0.24, 0.32, 1), panel=NAVY, trim=shade(NAVY, .8), w=w, buttons=1, stick=(0.60, 0.16, 0.12, 1), h=1.76)
    # the frame on the glass: evening sky, sea, the holed rock, wet sand
    q = lambda u, f, d=0.0: (u, .10 - .12 * f + .040 + d, 1.075 + .425 * f); k = w / 2 - .11
    band = lambda nm, f0, f1, c, d=0.0: plate(f"{n}_Screen_{nm}", [q(-k, f0, d), q(k, f0, d), q(k, f1, d), q(-k, f1, d)], .004, c)
    band("SkyTop", .74, .89, (0.34, 0.36, 0.52, 1)); band("SkyLow", .60, .74, (0.84, 0.56, 0.42, 1)); band("Sea", .38, .60, (0.30, 0.42, 0.52, 1)); band("Foam", .36, .385, (0.84, 0.82, 0.76, 1), .002); band("Sand", .13, .36, (0.52, 0.42, 0.38, 1))
    rk = lambda nm, p: plate(f"{n}_Screen_{nm}", [q(u, f, .005) for u, f in p], .006, (0.07, 0.07, 0.09, 1)); rk("RockL", [(-.15, .46), (-.09, .46), (-.08, .58), (-.11, .66)]); rk("RockR", [(-.02, .46), (.05, .46), (.02, .64), (-.03, .58)]); rk("RockTop", [(-.11, .60), (.015, .60), (.01, .70), (-.07, .73)])
    # pencilled waves on both sides, chips at the corners down to the bare wood, the token on the panel
    for s in (-1, 1):
        for j, z in enumerate((.42, .60, .74)): make_tube(f"{n}_Pencil_{s:+d}{j}", [(s * (w / 2 + .006), -.32 + .0145 * i, z + .035 * abs(math.sin(i * .36 + j)) + .01 * math.sin(i * .9)) for i in range(43)], .0045, (0.60, 0.62, 0.66, 1), segments=4)
        for j, (a, b, z0, z1) in enumerate(((.26, .33, .0, .09), (-.385, -.33, .0, .13), (.40, .475, .90, .985), (-.385, -.32, 1.68, 1.75), (.18, .245, 1.60, 1.66))): bx(f"{n}_Chip_{s:+d}{j}", s * (w / 2 - .02), s * (w / 2 + .006), a, b, z0, z1, CHIP)
    make_cyl(f"{n}_Token", (-.17, .30, 1.026), .017, .005, (0.62, 0.46, 0.22, 1), segments=14)


def main():
    clear_scene(); rnd = random.Random(9)
    bx("Floor", -X - .3, X + .3, -.3, D + .3, -.12, 0, FLOOR); b = Batch("Boards")
    for i in range(int(2 * X / .20)): b.box(-X + .10 + .20 * i, D / 2, 0, .192, D, .004, shade(FLOOR, rnd.uniform(.90, 1.10)))
    b.done(); g = Batch("Grit"); [g.box(rnd.uniform(-1.3, 1.3), rnd.uniform(.4, 9), .004, rnd.uniform(.008, .02), rnd.uniform(.008, .02), .006, (0.60, 0.54, 0.44, 1), yaw=rnd.random() * 3) for _ in range(420)]; g.done()
    # the hall: piers, a gallery each side, a vault of ribs, the great window
    bx("Wall_W", -X - .3, -X, -.3, D + .3, 0, H, WOOD_DK); bx("Wall_E", X, X + .3, -.3, D + .3, 0, H, WOOD_DK); bx("Wall_S", -X, X, -.3, 0, 0, H + 2, WOOD); wall("Wall_N", "N", -X, X, 0, D, H + 2, WOOD, [(0, 3.4, 8.6, 4.2)], t=.3)
    arch_fill("GreatWindow_Sp", "N", D, 0, 6.5, 8.6, 4.2, WOOD, .3, False); arch_trim("GreatWindow_Trim", "N", D, 0, 3.4, 6.5, 8.6, 4.2, shade(WOOD, 1.2), .22, .12, pointed=False); leaded("GreatWindow", "N", D, 0, 3.4, 6.5, 8.6, 4.2, [(0.38, 0.34, 0.58, 1), (0.46, 0.34, 0.54, 1), (0.32, 0.32, 0.56, 1)], WOOD_DK, 4, .3, False, bar=.05)
    book_wall("Books_N", "N", D, -4.6, 4.6, 0, 3.0, WOOD, 1.1, .38, .36, 40, 1.8)
    for s, side, at in ((-1, "W", -X), (1, "E", X)):
        book_wall(f"Books_Low_{side}", side, at, .3, D - .3, 0, 3.5, WOOD, 1.2, .39, .36, 3 + s, 2.2); book_wall(f"Books_High_{side}", side, at, .3, D - .3, 4.0, 8.0, WOOD, 1.2, .40, .36, 9 + s, 2.4)
        bx(f"Gallery_{side}", at, at - s * 1.75, 0, D, 3.72, 3.92, WOOD_DK); rod(f"Gallery_{side}_Rail", (at - s * 1.70, 0, 4.88), (at - s * 1.70, D, 4.88), .035, WOOD, 8); r = Batch(f"Gallery_{side}_Bars"); [r.box(at - s * 1.70, .15 + .22 * i, 3.92, .022, .022, .95, WOOD_DK) for i in range(int(D / .22))]; r.done()
        for i in range(8):
            y = .5 + 4.72 * i; px = s * 4.55; bx(f"Pier_{side}{i}", px - .22, px + .22, y - .22, y + .22, 0, 7.4, WOOD); bx(f"Pier_{side}{i}_Foot", px - .32, px + .32, y - .32, y + .32, 0, .42, WOOD_DK); bx(f"Pier_{side}{i}_Cap", px - .32, px + .32, y - .32, y + .32, 7.2, 7.45, shade(WOOD, 1.15))
            make_tube(f"Rib_{side}{i}", [(px, y, 7.4), (s * 4.1, y, 8.7), (s * 2.7, y, 9.9), (0, y, 10.6)], .15, WOOD, segments=6); globe(f"Globe_{side}{i}", s * 3.35, y + 2.36, 5.0, .17, 9.4)
            beam(f"Arcade_{side}{i}", (px, y, 7.35), (px, min(D, y + 4.72), 7.35), .28, .30, WOOD) if i < 7 else None
        plate(f"Vault_{side}", [(s * 6.8, -.3, 7.9), (s * 6.8, D + .3, 7.9), (0, D + .3, 10.85), (0, -.3, 10.85)] if s > 0 else [(s * 6.8, D + .3, 7.9), (s * 6.8, -.3, 7.9), (0, -.3, 10.85), (0, D + .3, 10.85)], .12, WOOD_DK)
    # the two that matter
    the_beach(); turned("Beach", -1.75, 2.6, math.radians(-104))
    R = (0.46, 0.44, 0.42, 1); arcade("Dead", 0, 0, 0, R, R, art=[([(-.34, .06), (-.10, .06), (.02, .52), (-.14, .86), (-.34, .70)], (0.44, 0.28, 0.20, 1)), ([(.05, .95), (.20, .90), (.12, 1.30), (-.05, 1.45)], (0.40, 0.27, 0.20, 1))], marquee=shade(R, .85), screen=(0.10, 0.11, 0.12, 1), panel=shade(R, .8), trim=(0.34, 0.28, 0.25, 1), w=.70, buttons=2, stick=IRON, h=1.76)
    make_rot_box("Dead_CurvedGlass", (0, .062 + .012, 1.29), (.44, .012, .30), (0.13, 0.14, 0.16, 1), roll=.27); turned("Dead", 1.75, 2.75, math.radians(97))
    # and the rest of the row, both sides, to the far end
    cols = [(0.30, 0.34, 0.46, 1), (0.50, 0.30, 0.22, 1), (0.28, 0.38, 0.34, 1), (0.46, 0.38, 0.24, 1), (0.40, 0.28, 0.44, 1), (0.36, 0.36, 0.38, 1)]
    for i in range(18):
        for s in (-1, 1):
            y = 4.05 + 1.42 * i + (.12 if s > 0 else 0); c = cols[(i * 2 + (s > 0) * 3) % 6]; e = cols[(i + 1 + (s > 0) * 2) % 6]
            arcade(f"Row_{s:+d}{i}", s * 1.98, y, s * math.pi / 2, shade(c, .8), c, art=[([(-.34, .10), (.24, .10), (.26, .74), (-.34, .52)], e), ([(-.30, .95), (.02, 1.0), (-.06, 1.5), (-.32, 1.62)], shade(e, 1.25))], marquee=shade(e, 1.15), trim=shade(c, .6), buttons=1 + i % 3, screen=(0.12, 0.15, 0.20, 1) if i % 3 else (0.20, 0.30, 0.38, 1), h=1.74 + .06 * (i % 3), stick=IRON)
    for i, y in enumerate((8, 16, 24)): bx(f"SideBench_{i}", -4.0, -3.6, y - .7, y + .7, .40, .46, WOOD); [bx(f"SideBench_{i}{k:+d}", -3.95, -3.65, y + k * .55 - .04, y + k * .55 + .04, 0, .40, WOOD_DK) for k in (-1, 1)]
    for i in range(4): flat(f"SouthPanel_{i}", "S", 0, -6.1 + 3.1 * i, -3.4 + 3.1 * i, 0, .06, .3, 3.4, shade(WOOD, .85))
    flat("SouthRail", "S", 0, -X, X, 0, .14, 3.6, 3.85, WOOD_DK); bx("DuskSky", -40, 40, D + 30, D + 30.4, -10, 50, (0.46, 0.36, 0.56, 1))
    out("beach_cabinet", gamma=.72)


if __name__ == "__main__": main()
