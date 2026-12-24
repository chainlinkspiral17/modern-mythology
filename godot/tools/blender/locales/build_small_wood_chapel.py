"""The chapel in Small Wood, inside — vol 8, chapters 5, 9, 10 and 39, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch5_housekeeper_b 123  "a great round window of colored glass over the altar, two
                             hundred and fifty-six colors … and in the middle of it a girl"
  vol8_ch9 26-28             "a girl in a yellow coat with blue hair, standing in a field of
                             flowers or stars, with her face turned away. There were candles
                             on the sill under her … notes, folded small, tucked between"
  same 8, 72, 147, 149       the front "beside the organ"; the loft with the organ, its rail,
                             "the narrow stair"; 100 "the doors at the back of the chapel
                             opened, both of them"; 130 "the old wooden floor"; the windows
                             along the walls
  vol8_ch9_b 33              the tin cup on the sill
  vol8_ch39_last_visit_b 100 the leading, the sea, the beach, "the small painted man at the
                             bottom edge, at the water, that nobody ever notices"
Laid out after vol8_chapel_interior.jpg: pews either side of the aisle, the round window over
the altar, coloured side windows, brackets and dark beams. The painting stands a door open on
the sea beside the altar, turns the girl's face to us, lays a stone floor and hangs crosses
and lettered banners; the text has the doors at the back under the loft, the face turned
away, wooden boards, and "it wasn't that kind of chapel", so the set has none of those.

Nave x -4.4..4.4, y 0 (the doors) .. 15.5, walls 4.5 m, ridge 8.2.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_prism, make_soft_box, bpy
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, fir
from _props.stage_kit_c8 import *

PLASTER, WOOD, WOOD_DK, BOARD = (0.70, 0.66, 0.58, 1), (0.46, 0.32, 0.22, 1), (0.32, 0.22, 0.16, 1), (0.48, 0.35, 0.25, 1)
X, D, H, T = 4.4, 15.5, 4.5, .35
WR, WZ = 1.62, 3.32                                                                       # the round window


def glass(u, v, rnd):
    """what colour the window is at (u, v), each -1..1; the girl stands in the middle with her back half turned"""
    q = rnd.uniform(.86, 1.14)
    if abs(v - .42) < .20 and abs(u + .02 + .10 * (v - .42)) < .150 - .25 * abs(v - .44): return shade((0.22, 0.40, 0.80, 1), q)      # the hair, no face
    if .10 < v < .34 and -.30 < u + .30 * (v - .30) < .02: return shade((0.26, 0.46, 0.84, 1), q)                                      # the hair blowing
    if -.42 < v <= .26 and abs(u - .03) < .13 + .17 * (.26 - v): return shade((0.95, 0.78, 0.22, 1), q)                               # the coat
    if -.56 < v <= -.42 and (abs(u + .05) < .05 or abs(u - .12) < .05): return shade((0.62, 0.42, 0.30, 1), q)
    if v < -.86: return shade((0.66, 0.60, 0.46, 1), q) if u < -.05 else shade((0.34, 0.58, 0.66, 1), q)                              # the beach, the water
    if v < -.36 + .06 * math.sin(u * 5): return shade(rnd.choice(((0.26, 0.52, 0.30, 1), (0.34, 0.60, 0.32, 1), (0.90, 0.88, 0.80, 1), (0.92, 0.80, 0.42, 1), (0.22, 0.44, 0.34, 1))), q)
    if v < -.18 + .03 * math.sin(u * 7): return shade((0.28, 0.54, 0.66, 1), q)                                                       # the sea
    if math.hypot(u - .06, v - .44) < .34: return shade((0.96, 0.86, 0.50, 1), q)
    return shade(rnd.choice(((0.20, 0.30, 0.66, 1), (0.24, 0.36, 0.74, 1), (0.30, 0.28, 0.62, 1), (0.92, 0.86, 0.56, 1), (0.22, 0.32, 0.70, 1), (0.18, 0.28, 0.60, 1))), q)


def main():
    clear_scene(); rnd = random.Random(56); wn = [(3.4, 1.5, 3.7, .85), (6.2, 1.5, 3.7, .85), (9.0, 1.5, 3.7, .85), (11.8, 1.5, 3.7, .85)]
    bx("Floor", -X - T, X + T, -T, D + T, -.15, 0, shade(BOARD, .7)); b = Batch("Boards"); [b.box(-X + .09 + .18 * i, 7.75, 0, .172, 15.5, .006, shade(BOARD, rnd.uniform(.86, 1.12))) for i in range(49)]; b.done()
    dd = (0, 0, 2.9, 2.3)
    with plain(): wall("Wall_W", "W", -X, X, 0, D, H, PLASTER, wn, t=T); wall("Wall_E", "E", -X, X, 0, D, H, PLASTER, wn, t=T); wall("Wall_S", "S", -X, X, 0, D, H, PLASTER, [dd], t=T); wall("Wall_N", "N", -X, X, 0, D, H + .5, PLASTER, [(0, WZ - WR, WZ + WR, 2 * WR)], t=T)
    make_prism("Gable_S", (0, -T / 2, H), [(-X - T, 0), (X + T, 0), (0, 4.0)], T, PLASTER, axis="Y"); q0 = 4.0 * (1 - (.5 / 4.0)); make_prism("Gable_N", (0, D + T / 2, H + .5), [(-(X + T) * .875, 0), ((X + T) * .875, 0), (0, 3.5)], T, PLASTER, axis="Y")
    arch_fill("Door_Sp", "S", 0, 0, 1.75, 2.9, 2.3, PLASTER, T, False); arch_trim("Door_Trim", "S", 0, 0, 0, 1.75, 2.9, 2.3, WOOD, .16, .05, pointed=False)
    # the round window: 256 colours, its leading, the sill with the candles, the notes, the tin cup
    disc_fill("Round_Fill", "N", D, 0, WZ, WR, PLASTER, T, 48); make_tube("Round_Frame", [(WR * 1.02 * math.cos(math.tau * k / 48), D - .02, WZ + WR * 1.02 * math.sin(math.tau * k / 48)) for k in range(49)], .075, WOOD, segments=8); n = 44; g = Batch("Round_Panes"); c = 2 * WR / n
    for i in range(n):
        for j in range(n):
            u, v = -1 + (i + .5) * 2 / n, -1 + (j + .5) * 2 / n
            if math.hypot(u, v) < 1.02: slab(g, u * WR - c / 2, u * WR + c / 2, D + .10, D + .13, WZ + v * WR - c / 2, WZ + v * WR + c / 2, glass(u, v, rnd))
    for a, e in ((-.80, -.905),): slab(g, -.52 * WR, -.485 * WR, D + .094, D + .10, WZ + e * WR, WZ + a * WR, (0.16, 0.16, 0.18, 1)); slab(g, -.515 * WR, -.49 * WR, D + .094, D + .10, WZ + a * WR, WZ + (a + .035) * WR, (0.70, 0.56, 0.46, 1))
    g.done(); L = (0.12, 0.12, 0.14, 1); F = lambda n, p, r=.012: make_tube(f"Round_Lead_{n}", [(u * WR, D + .085, WZ + v * WR) for u, v in p], r, L, segments=4)
    F("Coat", [(-.10, .26), (.16, .26), (.27, -.42), (-.21, -.42), (-.10, .26)]); F("Head", [(-.02 + .15 * math.cos(t), .44 + .19 * math.sin(t)) for t in [math.tau * k / 14 for k in range(15)]]); F("Hair", [(-.13, .36), (-.30, .28), (-.36, .14), (-.20, .16), (-.12, .22)]); F("Sleeve", [(.10, .20), (.19, -.02), (.16, -.14)]); F("Halo", [(.06 + .34 * math.cos(t), .44 + .34 * math.sin(t)) for t in [math.tau * k / 24 for k in range(25)]]); F("Sea", [(-.97, -.18), (-.5, -.16), (.5, -.20), (.97, -.18)]); F("Field", [(-.92, -.36), (-.4, -.42), (.3, -.32), (.92, -.38)]); F("Beach", [(-.51, -.86), (.51, -.86)])
    [F(f"Ray_{k}", [(.62 * math.cos(k * math.tau / 16 + .2), .62 * math.sin(k * math.tau / 16 + .2)), (math.cos(k * math.tau / 16 + .2), math.sin(k * math.tau / 16 + .2))]) for k in range(16)]; F("Ring", [(.62 * math.cos(t), .62 * math.sin(t)) for t in [math.tau * k / 32 for k in range(33)]])
    zs = WZ - WR - .06; bx("Window_Sill", -1.75, 1.75, D - .34, D + .02, zs - .08, zs, WOOD); [bx(f"Window_SillBracket_{k}", x - .05, x + .05, D - .28, D, zs - .30, zs - .08, WOOD_DK) for k, x in enumerate((-1.3, 0, 1.3))]; candles("SillCandle", [(x, D - .16, zs) for x in (-1.5, -1.22, -.96, -.70, -.42, .22, .48, .76, 1.02, 1.28, 1.52)], .15, .020); [make_rot_box(f"Note_{k}", (-1.36 + .262 * k, D - .12 - .05 * (k % 2), zs + .022), (.055, .03, .04), (0.90, 0.88, 0.80, 1), yaw=.5 * k) for k in range(11)]; make_lathe("TinCup", (-.10, D - .18, zs), [(0, 0), (.036, 0), (.042, .085), (.038, .085), (.033, .01), (0, .01)], CHROME, segments=14)
    # the front: a low step, a plain altar, a lectern, flowers
    bx("Front_Step", -X, X, 12.7, D, 0, .17, WOOD); bx("Altar_Body", -1.05, 1.05, 13.75, 14.35, .17, 1.02, WOOD); bx("Altar_Top", -1.18, 1.18, 13.68, 14.42, 1.02, 1.08, WOOD_DK); [bx(f"Altar_Panel_{k}", -.95 + .65 * k, -.38 + .65 * k, 13.735, 13.75, .30, .92, shade(WOOD, 1.15)) for k in range(3)]; bx("Altar_Cloth", -.42, .42, 13.66, 14.44, 1.08, 1.092, (0.88, 0.86, 0.80, 1)); bx("Altar_ClothDrop", -.42, .42, 13.655, 13.672, .58, 1.09, (0.86, 0.84, 0.78, 1)); make_lathe("Vase", (.85, 14.05, 1.08), [(0, 0), (.05, 0), (.075, .08), (.04, .19), (.055, .22), (0, .22)], (0.60, 0.68, 0.70, 1), segments=14); [(rod(f"Flower_{k}_Stem", (.85, 14.05, 1.26), (.85 + .13 * math.cos(k * 1.3), 14.05 + .10 * math.sin(k * 1.3), 1.50 + .03 * (k % 3)), .005, (0.34, 0.48, 0.28, 1), 4), ball(f"Flower_{k}", .85 + .13 * math.cos(k * 1.3), 14.05 + .10 * math.sin(k * 1.3), 1.52 + .03 * (k % 3), .038, (0.94, 0.92, 0.84, 1))) for k in range(9)]
    bx("Lectern_Post", -2.35, -2.23, 13.0, 13.12, .17, 1.12, WOOD); bx("Lectern_Foot", -2.54, -2.04, 12.84, 13.28, .17, .24, WOOD_DK); plate("Lectern_Desk", [(-2.56, 12.88, 1.10), (-2.02, 12.88, 1.10), (-2.02, 13.26, 1.28), (-2.56, 13.26, 1.28)], .035, WOOD); bx("Hymnboard", -X + .02, -X + .06, 12.75, 13.25, 1.75, 2.45, WOOD_DK) ; bx("CandleStand", 3.3, 4.1, 13.2, 13.6, .17, 1.0, WOOD); candles("StandCandle", [(3.42 + .14 * k, 13.33 + .14 * (k % 2), 1.0) for k in range(5)], .09, .018); bx("Front_BenchSeat", 2.3, 3.0, 14.8, 15.2, .56, .61, WOOD); [bx(f"Front_BenchLeg_{k}", x, x + .06, 14.84, 15.16, .17, .56, WOOD_DK) for k, x in enumerate((2.38, 2.86))]
    # the pews
    for i in range(8):
        for s in (-1, 1): pew(f"Pew_{i}{s:+d}", s * 2.45, 3.7 + 1.10 * i, 2.75, 0, WOOD, head=.03)
    # side windows in plain coloured quarries, a dado, brackets, the roof
    for s, sx in (("W", -1), ("E", 1)):
        for i, (y, z0, z1, w) in enumerate(wn): arch_fill(f"SideWin_{s}{i}_Sp", s, sx * X, y, 3.0, 3.7, w, PLASTER, T); arch_trim(f"SideWin_{s}{i}_Trim", s, sx * X, y, z0, 3.0, 3.7, w, WOOD, .10, .035); leaded(f"SideWin_{s}{i}", s, sx * X, y, z0, 3.0, 3.7, w, [(0.36, 0.58, 0.72, 1), (0.70, 0.62, 0.36, 1), (0.42, 0.62, 0.50, 1), (0.52, 0.46, 0.70, 1), (0.74, 0.78, 0.76, 1)], L, 1, T, seed=i * 3 + sx); flat(f"SideWin_{s}{i}_Sill", s, sx * X, y - w / 2 - .10, y + w / 2 + .10, 0, .09, z0 - .07, z0, WOOD)
        flat(f"Dado_{s}", s, sx * X, 0, D, 0, .035, 0, 1.10, WOOD); flat(f"Dado_{s}_Cap", s, sx * X, 0, D, 0, .07, 1.10, 1.16, WOOD_DK); d = Batch(f"Dado_{s}_Lines"); [slab(d, min(sx * (X - .035), sx * (X - .040)), max(sx * (X - .035), sx * (X - .040)), y, y + .012, .1, 1.08, WOOD_DK) for y in [.16 * k for k in range(1, 97)]]; d.done()
    flat("Dado_N", "N", D, -X, X, 0, .035, .17, 1.10, WOOD); flat("Dado_N_Cap", "N", D, -X, X, 0, .07, 1.10, 1.16, WOOD_DK); [flat(f"Dado_S{k}", "S", 0, a, e, 0, .035, 0, 1.10, WOOD) for k, (a, e) in enumerate(((-X, -1.31), (1.31, X)))]
    slopes("Roof", -X - T, X + T, -T, D + T, H, 4.0, shade(WOOD, .72), .14, .3)
    for i, y in enumerate((3.35, 5.7, 8.05, 10.4, 12.75)):
        truss(f"Truss_{i}", y, -4.12, 4.12, H + .46, 3.25, shade(WOOD, .85), .16, .20, king=False, collar=.50, braces=False)
        for s in (-1, 1): make_tube(f"Truss_{i}_Curve{s:+d}", [(s * (X - .05), y, 2.9), (s * (X - .22), y, 3.9), (s * (X - .75), y, 4.65), (s * (X - 1.7), y, 5.0)], .075, WOOD, segments=6); bx(f"Truss_{i}_Corbel{s:+d}", s * X, s * (X - .18), y - .10, y + .10, 2.7, 2.95, WOOD_DK)
    [beam(f"Purlin_{s:+d}{k}", (s * (X + T) * (1 - q), 0, H + 4.0 * q - .13), (s * (X + T) * (1 - q), D, H + 4.0 * q - .13), .11, .13, WOOD_DK) for s in (-1, 1) for k, q in enumerate((.3, .62))]
    for i, y in enumerate((3.4, 6.2, 9.0, 11.8)): [oil_lamp(f"Lamp_{i}{s:+d}", s * 2.45, y, 2.95, H + .9, .95) for s in (-1, 1)]
    # the loft over the doors: rail, organ, bench; the narrow stair up the east side
    bx("Loft_Floor", -X, X, 0, 2.75, 3.05, 3.18, WOOD); bx("Loft_Beam", -X, X, 2.65, 2.85, 2.82, 3.08, WOOD_DK); [bx(f"Loft_Joist_{i}", -3.8 + 1.1 * i - .05, -3.8 + 1.1 * i + .05, 0, 2.7, 2.90, 3.05, WOOD_DK) for i in range(8)]; [bx(f"Loft_Post_{s:+d}", s * 1.62 - .08, s * 1.62 + .08, 2.67, 2.83, 0, 2.84, WOOD_DK) for s in (-1, 1)]; r = Batch("Loft_Rail"); slab(r, -X, X, 2.70, 2.78, 4.02, 4.10, WOOD); slab(r, -X, X, 2.71, 2.77, 3.18, 3.26, WOOD); [slab(r, x - .02, x + .02, 2.72, 2.76, 3.2, 4.05, WOOD) for x in [-4.3 + .18 * k for k in range(48)]]; r.done()
    bx("Organ_Case", -1.35, 1.35, .05, .72, 3.18, 4.45, WOOD); bx("Organ_Console", -.72, .72, .72, 1.12, 3.18, 3.95, shade(WOOD, 1.1)); [bx(f"Organ_Keys_{k}", -.60, .60, 1.05 + .10 * k, 1.17 + .10 * k, 3.93 - .07 * k, 3.96 - .07 * k, (0.92, 0.90, 0.82, 1)) for k in range(2)]; [bx(f"Organ_Sharp_{k}", -.57 + .085 * k, -.54 + .085 * k, 1.05, 1.12, 3.96, 3.975, (0.10, 0.10, 0.11, 1)) for k in range(14)]; bx("Organ_KeyBed", -.66, .66, 1.05, 1.30, 3.80, 3.87, WOOD_DK); bx("Organ_Music", -.35, .35, .98, 1.01, 3.98, 4.28, WOOD_DK); bx("Organ_BenchTop", -.55, .55, 1.62, 1.92, 3.66, 3.71, WOOD_DK); [bx(f"Organ_BenchLeg_{s:+d}", s * .48 - .03, s * .48 + .03, 1.64, 1.90, 3.18, 3.66, WOOD_DK) for s in (-1, 1)]
    for k in range(17): u = -1.2 + .15 * k; h = 1.15 + 1.25 * (1 - abs(u) / 1.35); make_cyl(f"Organ_Pipe_{k}", (u, .50, 4.45 + h / 2), .056, h, (0.60, 0.60, 0.58, 1), segments=12); bx(f"Organ_PipeMouth_{k}", u - .03, u + .03, .553, .562, 4.62, 4.70, (0.12, 0.12, 0.13, 1))
    make_prism("Organ_Back", (0, .10, 4.45), [(-1.42, 0), (1.42, 0), (1.42, .95), (0, 2.65), (-1.42, .95)], .08, WOOD_DK, axis="Y")
    n = 14; st = Batch("LoftStair")
    for i in range(n): slab(st, 3.62, 4.34, 5.55 - .235 * (i + 1), 5.55 - .235 * i, 0, 3.18 * (i + 1) / n - .02, shade(WOOD, .92 + .04 * (i % 2)))
    st.done(); beam("LoftStair_Rail", (3.58, 5.55, .95), (3.58, 2.30, 4.05), .05, .06, WOOD_DK); [rod(f"LoftStair_Post_{i}", (3.58, 5.5 - .8 * i, .22 + .775 * i), (3.58, 5.5 - .8 * i, 1.0 + .775 * i), .02, WOOD_DK) for i in range(4)]
    # both doors at the back open on the morning
    def leaf(s):
        A = [(u, z) for u, z in arch_pts(0, 1.75, 2.9, 2.3, False) if u * s >= -1e-6]; A = A if s > 0 else A[::-1]; f = lambda y: [(0, y, .02)] + [(u, y, z) for u, z in A] + [(s * 1.15, y, .02)]; b = Batch(f"BackDoor_{s:+d}"); hexa(b, f(-.04), f(.04), WOOD); [slab(b, min(s * .10, s * 1.13), max(s * .10, s * 1.13), .04, .06, z, z + .10, IRON) for z in (.45, 1.75)]; [slab(b, s * (.19 * k + .19) - .007, s * (.19 * k + .19) + .007, .039, .045, .05, 1.7, WOOD_DK) for k in range(5)]; b.done(); ball(f"BackDoor_{s:+d}_Knob", s * .10, .09, 1.05, .035, BRASS)
        if bpy:
            for o in bpy.data.objects:
                if o.name.startswith(f"BackDoor_{s:+d}"):
                    for v in o.data.vertices: v.co.x -= s * 1.15
    for s in (-1, 1): placed(lambda: leaf(s), (s * 1.17, .06, 0), yaw=s * math.radians(-103))
    bx("Hymnals_Table", -3.9, -2.9, .15, .62, .70, .75, WOOD); [bx(f"Hymnals_Leg_{k}", x, x + .05, y, y + .05, 0, .70, WOOD_DK) for k, (x, y) in enumerate(((-3.86, .18), (-2.99, .18), (-3.86, .54), (-2.99, .54)))]; [make_rot_box(f"Hymnal_{k}", (-3.62 + .24 * (k % 4), .38, .768 + .036 * (k // 4)), (.13, .19, .034), SPINES[(k * 3) % 10], yaw=.08 * (k % 3)) for k in range(11)]
    # outside: the bluff, the path, the gray bay
    G = (0.36, 0.42, 0.32, 1); bx("Bluff", -40, 40, -26, -T, -.6, -.05, G); bx("BluffN", -40, 40, -T, 40, -.6, -.06, G); bx("Path", -.9, .9, -26, -T, -.1, -.01, (0.52, 0.50, 0.46, 1)); bx("DoorStep", -1.5, 1.5, -1.3, -T, -.1, 0, (0.56, 0.55, 0.52, 1)); bx("Bay", -400, 400, -500, -20, -26, -25, (0.44, 0.50, 0.56, 1)); [fir(f"BluffFir_{i}", x, y, -.3, 9 + i % 3, 2.4, (0.20, 0.28, 0.24, 1), seed=i) for i, (x, y) in enumerate(((-8, -14), (9, -17), (-13, -8), (14, -9), (-10, 8), (11, 6), (-12, 14), (10, 17), (-6, 26), (7, 27)))]; loft("SeaStack", [[(-14 + math.cos(k * .628) * r, -170 + math.sin(k * .628) * r, z) for k in range(10)] for z, r in ((-26, 14), (-10, 10), (4, 6), (12, 2))], (0.34, 0.38, 0.40, 1)); [ball(f"FarHead_{i}", x, -330, -30, 60, (0.40, 0.46, 0.50, 1), squash=.65, noise=.12, seed=i) for i, x in enumerate((-150, 120))]
    out("small_wood_chapel", gamma=.80)


if __name__ == "__main__": main()
