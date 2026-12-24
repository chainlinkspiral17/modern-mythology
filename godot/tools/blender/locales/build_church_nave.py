"""The church on Cinder Hill, the nave — vol 8, chapters 13 to 19, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch13_quiet_man 127, 151-155  slate for the roof, lead for the windows; figures "for
                             the niches along the nave … seven of them. Seven girls, in
                             robes, standing"; "The robe was very fine. The hands were
                             folded"; the bare feet
  vol8_ch13_quiet_man_b 24-26  "over the faces there was a soft rise for the nose and two
                             shallow dishes for the eyes"; "The first one, the one with the
                             gouged face, they left in the first niche … the women would
                             touch the rough place on her forehead on their way in"; "the
                             lamps were lit beneath them"
  same 48, 64                "the front row of the new pews"; "the dark beams"
  vol8_ch14_lullabies 83, 154  "great oak doors"; the loft "over the doors for an organ that
                             never came"; the ladder; the choir "at the front"
  vol8_ch19_her_actual_face 14  "behind the altar, where there had always been a plain
                             plastered wall"; 34 the altar step
Laid out after vol8_church_nave.jpg: pews either side of a flagged aisle, open trusses,
hanging lamps, arched windows. The painting puts a stained window behind the altar, bearded
saints in the niches, crosses, and a door in the side wall; the text has a plain plastered
wall, seven smooth-faced girls, no word of a cross, and the doors at the back under the
loft. The set follows the text. (After the flood that wall is the wall of bright places,
which has its own background.)

Nave x -4.6..4.6, y 0 (the doors) .. 20 (the altar wall), walls 5.8 m, ridge 10.4.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_prism, make_blob, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, fir
from _props.stage_kit_c8 import *

STONE, PLASTER, OAK, FLAG, GIRL = (0.50, 0.48, 0.49, 1), (0.62, 0.58, 0.54, 1), (0.36, 0.25, 0.18, 1), (0.42, 0.40, 0.42, 1), (0.74, 0.72, 0.69, 1)
X, D, H, T = 4.6, 20.0, 5.8, .60
NICHE = [("W", 4.1, True), ("W", 8.1, False), ("W", 12.1, False), ("W", 16.1, False), ("E", 6.1, False), ("E", 10.1, False), ("E", 14.1, False)]


def girl(name, gouged=False):
    """a stone girl in a robe, hands folded, barefoot; her face a rise and two shallow dishes. 1.55 m, facing local +y"""
    n = 20; rr = []
    for z, w, d, k in ((.03, .25, .20, .10), (.10, .24, .19, .12), (.45, .205, .165, .11), (.80, .185, .15, .08), (.98, .165, .135, .05), (1.12, .175, .13, .03), (1.23, .165, .11, .02), (1.28, .08, .075, 0), (1.33, .058, .060, 0)):
        rr.append([(math.cos(math.tau * i / n) * w * (1 + k * math.cos(i * math.tau * 9 / n + z * 2)), math.sin(math.tau * i / n) * d * (1 + k * math.cos(i * math.tau * 9 / n + z * 2)), z) for i in range(n)])
    loft(f"{name}_Robe", rr, GIRL); make_soft_box(f"{name}_Base", (0, 0, .015), (.56, .44, .07), shade(GIRL, .8), round=.2); [make_soft_box(f"{name}_Foot_{k:+d}", (k * .06, .20, .075), (.07, .15, .05), GIRL, round=.8) for k in (-1, 1)]
    make_blob(f"{name}_Head", (0, .01, 1.44), .108, GIRL, noise=0, squash=1.28, rings=12, segments=18); make_blob(f"{name}_Hair", (0, -.028, 1.462), .118, shade(GIRL, .93), noise=0, squash=1.22, rings=10, segments=16); loft(f"{name}_HairBack", [ring for ring in ([(math.cos(math.tau * i / 10) * w, -.075 + math.sin(math.tau * i / 10) * .045, z) for i in range(10)] for z, w in ((1.10, .10), (1.25, .115), (1.42, .10)))], shade(GIRL, .93))
    if gouged:                                                                            # the face struck away, a rough hollow
        for i, (x, z, r) in enumerate(((0, 1.44, .05), (-.035, 1.48, .035), (.035, 1.47, .038), (-.02, 1.39, .036), (.025, 1.40, .033), (.0, 1.52, .034))): make_rot_box(f"{name}_Gouge_{i}", (x, .102, z), (r * 1.5, .022, r * 1.4), shade(GIRL, .62 + .07 * (i % 3)), yaw=.3 * (i % 3) - .3, pitch=.5 * i)
    else:
        make_soft_box(f"{name}_Nose", (0, .118, 1.435), (.026, .020, .055), GIRL, round=.8); [make_blob(f"{name}_Eye_{k:+d}", (k * .037, .101, 1.462), .019, shade(GIRL, .84), noise=0, squash=.7, rings=5, segments=8) for k in (-1, 1)]; make_soft_box(f"{name}_Mouth", (0, .108, 1.385), (.045, .012, .010), shade(GIRL, .84), round=.6)
    for k in (-1, 1): make_tube(f"{name}_Sleeve_{k:+d}", [(k * .165, .0, 1.19), (k * .195, .05, .98), (k * .10, .155, .93), (k * .02, .175, .97)], .052, shade(GIRL, .96), segments=9)
    make_soft_box(f"{name}_Hands", (0, .195, .99), (.075, .07, .13), GIRL, round=.7)


def main():
    clear_scene(); rnd = random.Random(5); WW, WZ0, WS, WT = 1.15, 1.9, 3.75, 4.75
    ln = lambda s: [(y, 1.32, 3.72, 1.02) for side, y, _ in NICHE if side == s]; wn = {"W": [(6.1, WZ0, WT, WW), (10.1, WZ0, WT, WW), (14.1, WZ0, WT, WW), (18.0, WZ0, WT, WW)], "E": [(4.1, WZ0, WT, WW), (8.1, WZ0, WT, WW), (12.1, WZ0, WT, WW), (16.1, WZ0, WT, WW), (18.4, WZ0, WT, .9)]}
    bx("Floor", -X - T, X + T, -T, D + T, -.2, 0, shade(FLAG, .7)); flags("Flags", -X, X, 0, D, .95, .62, FLAG, 0, .014, seed=3)
    with plain(): [wall(f"Wall_{s}", s, -X, X, 0, D, H, PLASTER, wn[s] + ln(s), t=T) for s in "WE"]
    for s in "WE": bx(f"Wall_{s}_Outer", *((-X - T - .25, -X - T) if s == "W" else (X + T, X + T + .25)), -T, D + T, 0, 1.6, STONE)
    dd = (0, 0, 3.7, 2.7); wall("Wall_S", "S", -X, X, 0, D, H, PLASTER, [dd], t=T); wall("Wall_N", "N", -X, X, 0, D, H, shade(PLASTER, 1.08), t=T); arch_fill("Door_Spandrel", "S", 0, 0, 2.35, 3.7, 2.7, PLASTER, T, True); arch_trim("Door_Trim", "S", 0, 0, 0, 2.35, 3.7, 2.7, STONE, .22, .06)
    for i, y in enumerate((-T / 2, D + T / 2)): make_prism(f"Gable_{i}", (0, y, H), [(-X - T, 0), (X + T, 0), (0, 5.2)], T, shade(PLASTER, 1.0 if i == 0 else 1.08), axis="Y")
    # windows between the niches: lead and plain night-blue glass
    for s in "WE":
        at = -X if s == "W" else X
        for i, (y, z0, z1, w) in enumerate(wn[s]): arch_fill(f"Win_{s}{i}_Sp", s, at, y, WS, WT, w, PLASTER, T); arch_trim(f"Win_{s}{i}_Trim", s, at, y, z0, WS, WT, w, STONE, .13, .04); leaded(f"Win_{s}{i}", s, at, y, z0, WS, WT, w, [(0.34, 0.38, 0.62, 1), (0.40, 0.42, 0.66, 1), (0.30, 0.34, 0.56, 1), (0.42, 0.40, 0.58, 1)], (0.16, 0.16, 0.18, 1), 2 if w > 1 else 1, T, seed=i + ord(s), bar=.035); flat(f"Win_{s}{i}_Sill", s, at, y - w / 2 - .12, y + w / 2 + .12, 0, .10, z0 - .10, z0, STONE)
        for i, (y, z0, z1, w) in enumerate(ln(s)):                                        # a niche: closed at the back, an arch, a sill, a lamp under it
            flat(f"Niche_{s}{i}_Back", s, at, y - w / 2, y + w / 2, -T, -T + .10, z0, z1, shade(STONE, .62)); arch_fill(f"Niche_{s}{i}_Sp", s, at, y, 3.05, 3.72, w, PLASTER, T - .1); arch_trim(f"Niche_{s}{i}_Trim", s, at, y, z0, 3.05, 3.72, w, STONE, .12, .05); flat(f"Niche_{s}{i}_Sill", s, at, y - w / 2 - .14, y + w / 2 + .14, -T + .1, .16, z0 - .14, z0, STONE); flat(f"Niche_{s}{i}_Corbel", s, at, y - .28, y + .28, 0, .10, z0 - .36, z0 - .14, shade(STONE, .9))
            P = lambda d, z: (at + (d if s == "W" else -d), y, z); rod(f"Niche_{s}{i}_LampArm", P(0, .98), P(.20, .90), .014, IRON); oil_lamp(f"Niche_{s}{i}_Lamp", *P(.22, .50), None, .62)
    for i, (s, y, g) in enumerate(NICHE): x = (-X - .24) if s == "W" else (X + .24); placed(lambda: girl(f"Girl_{i}", g), (x, y, 1.32), yaw=-math.pi / 2 if s == "W" else math.pi / 2)
    for s, sx in (("W", -1), ("E", 1)): flat(f"Dado_{s}", s, sx * X, .1, D - .1, 0, .04, 0, .92, OAK); flat(f"Dado_{s}_Cap", s, sx * X, .1, D - .1, 0, .08, .92, .98, shade(OAK, .85))
    # the roof: trusses, purlins, boards under slate
    slopes("Roof", -X - T, X + T, -T, D + T, H - .02, 5.2, shade(OAK, .75), .16, .3)
    for i in range(7): truss(f"Truss_{i}", 1.6 + 2.8 * i, -X, X, H - .30, 4.75, shade(OAK, .9), .20, .26, king=True, collar=.52)
    for s in (-1, 1): [beam(f"Purlin_{s:+d}{k}", (s * (X + T) * (1 - q), 0, H + 5.2 * q - .16), (s * (X + T) * (1 - q), D, H + 5.2 * q - .16), .13, .15, shade(OAK, .8)) for k, q in enumerate((.33, .64))]
    for i in range(18): [beam(f"Rafter_{i}{s:+d}", (s * (X + .1), .6 + 1.1 * i, H + .30), (0, .6 + 1.1 * i, H + 5.0), .09, .11, shade(OAK, .85)) for s in (-1, 1)]
    # the front: two steps, a plain altar with a cloth, the plain plastered wall
    bx("Chancel_1", -X, X, 16.9, D, 0, .16, FLAG); bx("Chancel_2", -X, X, 17.35, D, .16, .32, FLAG); bx("Altar_Step", -1.9, 1.9, 17.9, D, .32, .46, shade(FLAG, 1.1)); bx("Altar_Body", -1.15, 1.15, 18.45, 19.25, .46, 1.36, shade(STONE, 1.05)); bx("Altar_Top", -1.28, 1.28, 18.38, 19.32, 1.36, 1.46, shade(STONE, 1.15)); bx("Altar_Cloth", -.95, .95, 18.36, 19.33, 1.46, 1.475, (0.86, 0.83, 0.76, 1)); bx("Altar_ClothDrop", -.95, .95, 18.355, 18.375, .92, 1.47, (0.84, 0.81, 0.74, 1)); [bx(f"Altar_ClothBand_{k}", -.95, .95, 18.348, 18.356, z, z + .02, (0.62, 0.50, 0.32, 1)) for k, z in enumerate((.96, 1.0))]
    candles("AltarCandle", [(-1.10, 18.95, 1.46), (1.10, 18.95, 1.46), (-1.10, 18.60, 1.46), (1.10, 18.60, 1.46)], .30, .024)
    flat("AltarWall_Line", "N", D, -X, X, 0, .05, 4.95, 5.10, shade(PLASTER, .9)); bx("ChoirBench", -3.9, -2.2, 18.9, 19.25, .74, .79, OAK); [bx(f"ChoirBench_Leg{k}", x, x + .07, 18.93, 19.22, .32, .74, OAK) for k, x in enumerate((-3.8, -2.4))]; bx("Deacon_Seat", 2.7, 3.3, 18.7, 19.2, .72, .78, OAK); bx("Deacon_Back", 2.7, 3.3, 19.15, 19.23, .32, 1.55, OAK); [bx(f"Deacon_Side_{k:+d}", 3.0 + k * .30 - .03, 3.0 + k * .30 + .03, 18.72, 19.2, .32, 1.02, OAK) for k in (-1, 1)]
    # the pews, an aisle 1.7 wide, the last pew two metres from the doors
    for i in range(9):
        y = 4.6 + 1.28 * i
        for s in (-1, 1): pew(f"Pew_{i}{s:+d}", s * 2.42, y, 3.05, 0, OAK, panel=(i == 0), head=.05)
    # the doors under the loft, one leaf a little open; the loft, its rail, its ladder
    bx("Loft_Floor", -X, X, 0, 2.55, 3.95, 4.10, OAK); [bx(f"Loft_Joist_{i}", -4.2 + 1.4 * i - .07, -4.2 + 1.4 * i + .07, 0, 2.55, 3.78, 3.95, shade(OAK, .8)) for i in range(7)]; bx("Loft_Beam", -X, X, 2.42, 2.62, 3.72, 3.98, shade(OAK, .9)); [bx(f"Loft_Post_{s:+d}", s * 2.0 - .10, s * 2.0 + .10, 2.42, 2.62, 0, 3.74, shade(OAK, .9)) for s in (-1, 1)]
    r = Batch("Loft_Rail"); slab(r, -X, X, 2.50, 2.58, 5.0, 5.08, OAK); slab(r, -X, X, 2.50, 2.58, 4.10, 4.18, OAK); [slab(r, x - .02, x + .02, 2.52, 2.56, 4.15, 5.02, shade(OAK, .9)) for x in [-4.5 + .2 * k for k in range(46)] if not 2.95 < x < 3.55]; r.done()
    for k in (-1, 1): beam(f"LoftLadder_Stile{k:+d}", (3.25 + k * .21, 3.55, 0), (3.25 + k * .21, 2.60, 4.95), .05, .08, OAK)
    [rod(f"LoftLadder_Rung{k}", (3.04, 3.55 - .95 * (.28 * k + .25) / 4.95, .28 * k + .25), (3.46, 3.55 - .95 * (.28 * k + .25) / 4.95, .28 * k + .25), .019, OAK) for k in range(14)]
    def leaf(n, s):
        A = [(u, z) for u, z in arch_pts(0, 2.35, 3.7, 2.7) if u * s >= -1e-6]; A = A if s > 0 else A[::-1]; f = lambda y: [(0, y, .02)] + [(u, y, z) for u, z in A] + [(s * 1.35, y, .02)]
        b = Batch(n); hexa(b, f(-.05), f(.05), OAK); b.done()
        for k, z in enumerate((.55, 2.0)): bx(f"{n}_Strap_{k}", min(s * .15, s * 1.33), max(s * .15, s * 1.33), .05, .075, z, z + .11, IRON)
        make_tube(f"{n}_Ring", [(s * .20 + .07 * math.cos(math.tau * k / 14), .085, 1.15 + .08 * math.sin(math.tau * k / 14)) for k in range(15)], .012, IRON, segments=5); [bx(f"{n}_Board_{k}", s * (.22 * k + .20) - .008, s * (.22 * k + .20) + .008, .049, .056, .05, 2.3, shade(OAK, .6)) for k in range(6)]
    def swing(n, s, a):
        def g(): leaf(n, s)
        def h():
            before = set(bpy.data.objects); g()
            for o in set(bpy.data.objects) - before:
                for v in o.data.vertices: v.co.x -= s * 1.35
        placed(h, (s * 1.35, -.22, 0), yaw=a)
    from _props.geometry import bpy
    if bpy: swing("OakLeaf_L", -1, 0.0); swing("OakLeaf_R", 1, -.42)
    # lamps down the aisle, a few loose things at the back
    for i in range(4): [oil_lamp(f"Lamp_{i}{s:+d}", s * 2.15, 4.4 + 4.2 * i, 3.15, H - .28, 1.15) for s in (-1, 1)]
    bx("BackBench", -4.1, -2.75, .55, .95, .42, .47, OAK); [bx(f"BackBench_Leg{k}", x, x + .06, .58, .92, 0, .42, OAK) for k, x in enumerate((-4.0, -2.91))]; [make_rot_box(f"SongSlips_{k}", (-3.3, .74, .478 + .008 * k), (.16, .11, .007), (0.84, 0.78, 0.62, 1), yaw=.3 * k) for k in range(5)]
    # the hill outside the doors: a path, the town's lamps far below
    bx("Hill", -70, 70, -40, 0 - T, -.5, -.04, (0.26, 0.28, 0.24, 1)); bx("HillSide", -70, 70, 0 - T, 60, -.5, -.05, (0.26, 0.28, 0.24, 1)); bx("Path", -1.1, 1.1, -40, -T, -.1, 0, shade(FLAG, .8)); bx("DoorStep", -1.8, 1.8, -1.4, -T, -.1, .0, STONE); [fir(f"Elm_{i}", x, y, -.1, 9, 2.4, seed=i) for i, (x, y) in enumerate(((-9, -12), (8.5, -16), (-13, 5), (12, 9), (-11, 15), (13, -3), (-16, -24)))]
    t = Batch("Town")
    for i in range(60): x, y = rnd.uniform(-50, 50), rnd.uniform(-95, -55); t.box(x, y, -14, 5, 6, 7 + rnd.uniform(0, 3), shade((0.28, 0.26, 0.30, 1), rnd.uniform(.8, 1.2))); t.box(x + .8, y + 3.05, -8.6, .8, .1, 1.0, (0.92, 0.70, 0.38, 1))
    t.done(); bx("Lowland", -200, 200, -240, -40, -15, -14, (0.18, 0.18, 0.20, 1))
    out("church_nave", gamma=.68)


if __name__ == "__main__": main()
