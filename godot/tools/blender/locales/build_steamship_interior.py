"""Inside the wreck of the Minstral's Green — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_liar_king.json:
  node 23 "the sunken corpse of the once proud “Minstral’s Green” steamship, first
          time since going in and exploring the guts several times in years past"
  node 37 "the two walk into the haunted steamship, their way relit in farcast light"
  node 53 "The child goes to the crystal ball, when it lights up, the portraits
          sitting idly in the gallery, shimmer with activity, but remain dim and
          shadowy. Above the crystal ball shines a piece of paper."
  node 62 "The gallery is divided into different tiers. Portraits hang at various
          levels. The First Tier."
The plans of both rooms follow the two paintings the scene already shows
(vol5_prelude_steamship_interior.jpg, vol5_prelude_steamship_gallery.jpg): the
saloon with its bar, banquettes, stair and upper deck; the round gallery with
tiers of portraits and the ball on its pedestal.

THE SALOON x -7..7, y 0..20, 7.2 m high, an upper deck round it at z 3.6.
A passage under the landing (x -5, y 20..23) leads to
THE GALLERY, a drum of 16 sides, 7.2 m across its inner radius, centre (-5, 30.2).
NEXT (draft 2): the list of the hull (the text says sunken; the floor is level,
under a skin of water); the third tier's own stair.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_prism, make_taper_cyl, make_blob
from _props.stage_kit import *

WOOD, WOOD_DK, WOOD_LT = (0.26, 0.18, 0.13, 1), (0.16, 0.11, 0.09, 1), (0.38, 0.27, 0.18, 1)
WALL, CEIL, IRON, BRASS = (0.30, 0.31, 0.28, 1), (0.24, 0.23, 0.20, 1), (0.14, 0.14, 0.15, 1), (0.62, 0.48, 0.22, 1)
VELVET, WATER, FLOOR = (0.36, 0.10, 0.11, 1), (0.16, 0.22, 0.25, 1), (0.22, 0.17, 0.13, 1)
X, D, H, DECK = 7.0, 20.0, 7.2, 3.6
GX, GY, GR, N = -5.0, 30.2, 7.2, 16


def rail(name, pts, z, h=0.95, step=0.16):
    """an iron balustrade with a wooden cap along a line of floor points"""
    make_tube(f"{name}_Cap", [(x, y, z + h) for x, y in pts], 0.045, WOOD_LT, segments=8); make_tube(f"{name}_Foot", [(x, y, z + 0.09) for x, y in pts], 0.022, IRON)
    k = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / step))
        for i in range(n):
            t = (i + 0.5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; big = i % 8 == 0
            make_cyl(f"{name}_Stock_{k}", (x, y, z + h / 2.0), 0.035 if big else 0.013, h, IRON, segments=6); k += 1


def column(name, x, y, z0, z1):
    make_lathe(name, (x, y, z0), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.55), (0.17, 0.62), (0.13, 0.75), (0.11, z1 - z0 - 0.55), (0.16, z1 - z0 - 0.42), (0.30, z1 - z0 - 0.08), (0.30, z1 - z0), (0.0, z1 - z0)], IRON, segments=14)


def saloon():
    lo = [(y, 0.95, 2.95, 1.25) for y in (2.2, 4.8, 7.4, 10.0, 12.6, 15.2, 17.8)]; hi = [(y, 4.5, 6.3, 1.1) for y in (2.2, 4.8, 7.4, 10.0, 12.6, 15.2, 17.8)]
    room("Saloon", -X, X, 0, D, H, WALL, FLOOR, CEIL, {"W": lo, "E": [], "N": [(-5.0, 0.0, 2.5, 1.7)], "S": [(-2.6, 0.0, 2.6, 2.0)]}, base=WOOD_DK, boards=0.0, skip="WNS")
    for side in "WNS":                                    # the two storeys of the walls
        h1 = {"W": lo, "N": [(-5.0, 0.0, 2.5, 1.7)], "S": [(-2.6, 0.0, 2.6, 2.0)]}[side]; h2 = {"W": [(c, a - DECK, b - DECK, w) for c, a, b, w in hi], "N": [(-4.6, .9, 2.9, 1.5), (-1.6, .9, 2.9, 1.5), (1.4, .9, 2.9, 1.5), (4.4, .9, 2.9, 1.5)], "S": []}[side]
        wall(f"Saloon_Lower_{side}", side, -X, X, 0, D, DECK, WALL, h1, base=WOOD_DK); wall(f"Saloon_Upper_{side}", side, -X, X, 0, D, H - DECK, shade(WALL, 1.1), h2, z=DECK)
        for i, (c, a, b, w) in enumerate(h1 if side == "W" else []):
            if i in (1, 4): continue                      # two are only holes now
            window(f"Win_W{i}", "W", -X, c, a, b, w, WOOD_DK, cols=2, rows=3, glass=GLASS)
        for i, (c, a, b, w) in enumerate(h2):
            if side == "N" and i == 1: continue
            at = -X if side == "W" else D
            window(f"WinUp_{side}{i}", side, at, c, a + DECK, b + DECK, w, WOOD_DK, cols=2, rows=3)
    for i, (c, a, b, w) in enumerate(lo):
        for k in (-1, 1): curtain(f"Curtain_W{i}{k:+d}", "W", -X, c + k * 0.66 - 0.17, c + k * 0.66 + 0.17, (0.7, 1.6, 0.9)[(i * 2 + k) % 3], 3.15, VELVET, folds=3)
        flat(f"CurtainRod_W{i}", "W", -X, c - 1.0, c + 1.0, 0.07, 0.11, 3.15, 3.19, BRASS)
    for k in range(7): flat(f"Pilaster_W{k}", "W", -X, 0.75 + 2.6 * k, 1.05 + 2.6 * k, 0.0, 0.10, 0.0, DECK, WOOD)
    flat("Wainscot_E", "E", X, 0.0, D, 0.0, 0.05, 0.0, 1.1, WOOD); [flat(f"Pilaster_E{k}", "E", X, 11.6 + 2.6 * k, 11.9 + 2.6 * k, 0, .1, 0, DECK, WOOD) for k in range(4)]; [flat(f"PilasterUp_E{k}", "E", X, .75 + 2.6 * k, 1.05 + 2.6 * k, 0, .1, DECK, H, WOOD) for k in range(8)]; flat("Cornice_E", "E", X, 0, D, 0, .12, H - .25, H, WOOD)
    # the water that lies on the floor, a hand deep at the bow end, and what floats and lies in it
    bx("Water_Saloon", -X, X, 3.2, D, 0.0, 0.035, WATER)
    rnd = random.Random(4)
    for i, (x, y, L, a) in enumerate(((-2.2, 2.6, 2.6, .5), (-1.2, 3.4, 2.0, 1.1), (1.8, 5.6, 2.2, -.3), (-2.8, 9.3, 1.8, .2), (0.4, 9.8, 2.4, .9), (2.4, 11.4, 1.6, 2.2), (-0.6, 6.9, 1.5, 1.9), (4.6, 1.8, 2.1, .4))):
        make_rot_box(f"Plank_{i}", (x, y, 0.07 + .03 * (i % 2)), (L, 0.19, 0.045), WOOD_LT if i % 3 else WOOD, yaw=a, pitch=0.02)
    # the upper deck: W side, N landing, E over the bar; its joists and its iron rail
    for nm, a in (("W", (-X, -4.0, 0, 17.4)), ("N", (-X, X, 17.4, D)), ("E", (4.3, X, 0, 17.4)), ("S", (-4.0, 4.3, 0, 1.6))):
        bx(f"UpperDeck_{nm}", *a, DECK - 0.22, DECK, WOOD); 
    for i in range(8): bx(f"Joist_W_{i}", -X, -4.0, 1.2 + 2.2 * i, 1.38 + 2.2 * i, DECK - 0.40, DECK - 0.22, WOOD_DK)
    rail("DeckRail_W", [(-4.05, 1.65), (-4.05, 17.35)], DECK); rail("DeckRail_E", [(4.35, 1.65), (4.35, 17.35)], DECK); rail("DeckRail_S", [(-4.0, 1.65), (4.3, 1.65)], DECK); rail("DeckRail_NW", [(-4.05, 17.45), (-1.35, 17.45)], DECK); rail("DeckRail_NE", [(1.75, 17.45), (4.35, 17.45)], DECK)
    for i, y in enumerate((1.7, 6.9, 12.1, 17.3)):
        column(f"Column_W{i}", -4.05, y, 0.0, DECK - 0.22); column(f"Column_W{i}_Up", -4.05, y, DECK, H)
        if i in (0, 3): column(f"Column_E{i}", 4.35, y, 0.0, DECK - 0.22)
        column(f"Column_E{i}_Up", 4.35, y, DECK, H)
    # the grand stair up to the landing
    n = 20; y0, y1 = 11.9, 17.4
    for i in range(n):
        y = y0 + (y1 - y0) * i / n; z = DECK * (i + 1) / n; spread = 0.55 * max(0.0, 1 - i / 6.0)
        bx(f"Stair_Step_{i}", -1.3 - spread, 1.7 + spread, y, y1 if i > 13 else y + (y1 - y0) / n * 2.2, max(0.0, z - (z if i > 13 else 0.42)), z, WOOD_LT if i % 2 else shade(WOOD_LT, .92))
    for sx, k in ((-1.36, -1), (1.76, 1)):
        beam(f"Stair_String_{k:+d}", (sx, y0 - .1, 0.05), (sx, y1, DECK - .1), 0.10, 0.42, WOOD_DK)
        beam(f"Stair_Rail_{k:+d}", (sx, y0 + .1, 1.02), (sx, y1, DECK + 0.95), 0.09, 0.08, WOOD_LT)
        for j in range(26):
            t = (j + .5) / 26; make_cyl(f"Stair_Rail{k:+d}_Stock_{j}", (sx, y0 + (y1 - y0) * t, DECK * t + 0.55), 0.016, 0.95, IRON, segments=6)
        make_lathe(f"Stair_Newel_{k:+d}", (sx + k * .35, y0 - .15, 0.0), [(0, 0), (.17, 0), (.17, .3), (.10, .4), (.10, 1.1), (.17, 1.2), (.17, 1.28), (.06, 1.34), (.15, 1.5), (.0, 1.66)], WOOD, segments=12)
    # Under the stair, shut in
    make_prism("Stair_Under", (0.2, 0, 0), [(y0 + 2.4, 0.0), (y1, 0.0), (y1, DECK - .5), (y0 + 2.4, 1.1)], 2.7, WOOD_DK, axis="X")
    # the bar down the east side, bowed at its near end, and the back bar with its shelves and mirror
    cx = 4.4
    prof = [(cx, 3.6), (cx + .1, 3.1), (cx + .45, 2.7), (cx + 1.0, 2.5), (5.6, 2.5), (5.6, 3.1), (5.15, 3.2), (5.0, 3.6), (5.0, 10.6), (cx, 10.6)]
    make_prism("Bar_Body", (0, 0, 0.55), prof, 1.10, WOOD, axis="Z"); g = lambda s: [(5.0 + (x - 5.0) * s, 6.6 + (y - 6.6) * (1 + (s - 1) * .25)) for x, y in prof]
    make_prism("Bar_Top", (0, 0, 1.14), g(1.22), 0.08, WOOD_DK, axis="Z"); rod("Bar_FootRail", (cx - .17, 3.7, .2), (cx - .17, 10.5, .2), 0.028, BRASS)
    for i in range(9): bx(f"Bar_Panel_{i}", cx - .025, cx + .02, 3.75 + .76 * i, 4.33 + .76 * i, .22, .95, WOOD_LT)
    for i in range(5): make_lathe(f"Bar_Stool_{i}", (3.7 + (.25 if i == 3 else 0), 4.3 + 1.35 * i, 0), [(0, 0), (.20, 0), (.19, .04), (.04, .10), (.04, .68), (.19, .72), (.20, .80), (0, .82)], VELVET if i != 3 else WOOD, segments=14)
    bx("BackBar_Base", 6.35, X, 2.6, 10.8, 0, 0.95, WOOD); bx("BackBar_Top", 6.28, X, 2.55, 10.85, .95, 1.0, WOOD_DK); bx("BackBar_Mirror", 6.90, X, 3.0, 10.4, 1.05, 2.75, (0.34, 0.38, 0.38, 1)); bx("BackBar_Hood", 6.30, X, 2.55, 10.85, 2.80, 3.30, WOOD)
    for i, y in enumerate((2.62, 4.62, 6.62, 8.62, 10.62)): bx(f"BackBar_Post_{i}", 6.45, X, y, y + .16, 1.0, 2.8, WOOD_DK)
    for s, z in enumerate((1.55, 2.12)): bx(f"BackBar_Shelf_{s}", 6.62, X, 2.7, 10.7, z, z + .04, WOOD)
    rnd = random.Random(1)
    for z in (1.0, 1.59, 2.16):
        y = 2.95
        while y < 10.5:
            if rnd.random() < .62 and all(abs(y - p - .08) > .16 for p in (2.62, 4.62, 6.62, 8.62, 10.62)): bottle(f"BackBar_Stock_{z}_{y:.2f}", 6.77, y, z, rnd.choice([(.30, .20, .10, 1), (.16, .26, .18, 1), (.38, .36, .30, 1), (.34, .14, .10, 1)]), h=rnd.uniform(.24, .34), r=.042)
            y += .17
    # banquettes under the west windows, round tables, chairs on their sides
    for i, y in enumerate((3.5, 8.7, 13.9)):
        L = 3.9 if i < 2 else 3.0
        make_soft_box(f"Banquette_{i}_Seat", (-6.45, y, .33), (.75, L, .28), VELVET, round=.18); make_soft_box(f"Banquette_{i}_Back", (-6.86, y, .74), (.18, L, .55), shade(VELVET, 1.15), round=.2); bx(f"Banquette_{i}_Plinth", -X, -6.15, y - L / 2 + .03, y + L / 2 - .03, 0, .2, WOOD_DK)
    for i, (x, y) in enumerate(((-5.2, 2.9), (-5.3, 6.2), (-5.2, 9.6), (-5.3, 14.0), (-2.4, 7.4), (-2.0, 11.2), (2.4, 8.6))): round_table(f"RoundTable_{i}", x, y, .42, .74, WOOD_LT, IRON)
    from _props.furniture import make_chair
    for i, (x, y, a) in enumerate(((-4.6, 3.6, 2.4), (-2.9, 6.6, .5), (-1.4, 11.7, 2.0), (2.0, 7.8, .2), (-4.8, 10.4, 3.6))): make_chair(f"Chair_{i}", x, y, yaw=a, wood=WOOD, seat_col=VELVET, z0=.03)
    make_rot_box("FallenChair_Seat", (3.3, 11.6, .27), (.42, .05, .42), WOOD, yaw=.7); make_rot_box("FallenChair_Back", (3.1, 11.8, .10), (.42, .5, .05), WOOD, yaw=.7)
    for i, (u, v) in enumerate(((-.18, -.18), (.18, -.18), (-.18, .18), (.18, .18))): beam(f"FallenChair_Leg_{i}", (3.3 + u * .76 + .02, 11.6 + u * .64, .27 + v), (3.3 + u * .76 + .30, 11.6 + u * .64 - .34, .27 + v), .035, .035, WOOD)
    for i, (x, y, r) in enumerate(((3.6, 11.9, .34), (-3.4, 15.4, .5), (5.2, 14.2, .6))): heap(f"Wreckage_{i}", x, y, r, r * .55, [WOOD_DK, VELVET, WOOD], seed=i, n=7)
    for i, a in enumerate((.3, 1.4, 2.6)): make_rot_box(f"Wreckage_Board_{i}", (5.2, 14.4, .42 + .06 * i), (1.7, .22, .05), WOOD_LT, yaw=a, pitch=.18)
    chandelier("Chandelier", 0.1, 7.6, H, 5.0)
    chandelier("Chandelier_Far", 0.2, 14.4, H, 5.7, .7)
    # the ceiling's ribs
    for i in range(7): bx(f"CeilingBeam_{i}", -X, X, 1.3 + 2.8 * i, 1.55 + 2.8 * i, H - .28, H, WOOD_DK)
    bx("CeilingBeam_Long", -.15, .35, 0, D, H - .34, H, WOOD_DK)


def chandelier(name, x, y, top, z, s=1.0):
    rod(f"{name}_Chain", (x, y, top), (x, y, z + .75 * s), .018, BRASS); make_lathe(f"{name}_Body", (x, y, z), [(0, 0), (.07 * s, .05), (.16 * s, .2 * s), (.05 * s, .35 * s), (.10 * s, .5 * s), (.03 * s, .8 * s), (0, .8 * s)], BRASS, segments=12)
    for r, zz, n in ((.75 * s, .22 * s, 10), (.42 * s, .55 * s, 6)):
        pts = [(x + math.cos(t * math.tau / 24) * r, y + math.sin(t * math.tau / 24) * r, z + zz) for t in range(25)]; make_tube(f"{name}_Ring_{r:.2f}", pts, .022 * s, BRASS)
        for i in range(n):
            a = i * math.tau / n; p = (x + math.cos(a) * r, y + math.sin(a) * r); rod(f"{name}_Arm_{r:.2f}_{i}", (x, y, z + zz + .05), (*p, z + zz), .014 * s, BRASS); make_cyl(f"{name}_Candle_{r:.2f}_{i}", (*p, z + zz + .09 * s), .02 * s, .16 * s, (.86, .82, .70, 1), segments=8)


def passage():
    bx("Passage_Floor", -5.85, -4.15, D, 23.3, -.12, 0, FLOOR)
    for k, x in ((-1, -5.85), (1, -4.15)): bx(f"Passage_Wall_{k:+d}", x if k > 0 else x - .2, x + .2 if k > 0 else x, D + .2, 23.4, 0, 2.6, WOOD)
    bx("Passage_Ceiling", -6.05, -3.95, D + .2, 23.4, 2.5, 2.62, WOOD_DK)


def gallery():
    TOP = 11.4; w = 2 * GR * math.tan(math.pi / N); tiers = [0.0, 3.9, 7.7]
    make_cyl("Gallery_Floor", (GX, GY, -.06), GR + .3, .12, (0.20, 0.15, 0.12, 1), segments=48); make_cyl("Gallery_Ceiling", (GX, GY, TOP + .06), GR + .5, .12, WOOD_DK, segments=32)
    for i, (r, c) in enumerate(((5.0, WOOD_LT), (4.7, WOOD_DK), (2.6, WOOD_LT), (2.35, WOOD))): make_cyl(f"Gallery_Inlay_{i}", (GX, GY, .003 + .004 * i), r, .006, c, segments=48)
    for i in range(8):                                    # the star set in the floor
        a = i * math.pi / 4; L = 2.2 if i % 2 == 0 else 1.5
        make_prism(f"Gallery_Star_{i}", (GX, GY, .024), [(math.cos(a) * L, math.sin(a) * L), (math.cos(a + .3) * .5, math.sin(a + .3) * .5), (0, 0), (math.cos(a - .3) * .5, math.sin(a - .3) * .5)], .006, WOOD_LT if i % 2 else BRASS)
    P = lambda a, r, z: (GX + math.sin(a) * r, GY + math.cos(a) * r, z)      # a = 0 is north
    rnd = random.Random(7)
    for i in range(N):
        a = i * math.tau / N; yaw = -a; doorway = i == N // 2; B = lambda nm, r, z, size, c: make_rot_box(f"Gallery_{nm}_{i}", P(a, r, z), size, c, yaw=yaw)
        if doorway:
            B("Wall_Over", GR + .1, 2.5 + (TOP - 2.5) / 2, (w + .05, .2, TOP - 2.5), WOOD)
            for k in (-1, 1): q = P(a, GR + .1, 1.25); make_rot_box(f"Gallery_Wall_Side_{k:+d}", (q[0] + k * (w / 2 - .27), q[1], 1.25), (.62, .2, 2.5), WOOD)
        else: B("Wall", GR + .1, TOP / 2, (w + .05, .2, TOP), WOOD)
        h = a + math.pi / N                                # a pilaster where two sides meet
        make_rot_box(f"Gallery_Pilaster_{i}", P(h, GR / math.cos(math.pi / N) - .10, TOP / 2), (.30, .26, TOP), WOOD_DK, yaw=-h)
        if not doorway: B("Dado", GR - .03, .55, (w - .1, .06, 1.0), WOOD_DK); B("DadoCap", GR - .05, 1.08, (w - .1, .12, .06), WOOD_LT)
        for t, z in enumerate(tiers):
            if t: # a gallery to stand on, with its rail
                make_prism(f"Gallery_Balcony_{t}_{i}", (GX, GY, z - .1), [(math.sin(a + k * math.pi / N) * r / math.cos(math.pi / N), math.cos(a + k * math.pi / N) * r / math.cos(math.pi / N)) for k, r in ((1, GR), (1, GR - 1.05), (-1, GR - 1.05), (-1, GR))], .2, WOOD_DK)
                p, q = (P(a + k * math.pi / N, (GR - 1.0) / math.cos(math.pi / N), 0)[:2] for k in (-1, 1)); rail(f"Gallery_Rail_{t}_{i}", [p, q], z, h=.95, step=.15)
                B(f"Bracket{t}", GR - .5, z - .32, (.12, .9, .24), WOOD_DK)
            if doorway and t == 0: continue
            if i == 0 and t == 0: continue                  # the shut doors stand here
            wide, tall = (1.55, 2.05) if t < 2 else (1.4, 1.9); zc = z + (1.18 + tall / 2 if t == 0 else 1.0 + tall / 2) + .1
            B(f"Portrait{t}_Frame", GR - .06, zc, (wide, .10, tall), BRASS); B(f"Portrait{t}_Canvas", GR - .12, zc, (wide - .24, .03, tall - .24), (0.17, 0.14, 0.12, 1)); 
            # the sitter, dim and shadowy: only a head and shoulders under the varnish
            c = shade((0.34, 0.27, 0.20, 1), rnd.uniform(.8, 1.2)); make_rot_box(f"Gallery_Portrait{t}_Sitter_{i}", P(a, GR - .14, zc - tall * .20), (wide * .40, .02, tall * .34), c, yaw=yaw)
            make_cyl_wall(f"Gallery_Portrait{t}_Head_{i}", P(a, GR - .14, zc + tall * .10), .15, c, yaw)
        for t, z in enumerate(tiers):                      # candle lamps on the pilasters
            if (i + t) % 2: continue
            q = P(h, GR / math.cos(math.pi / N) - .33, z + 2.0); rod(f"Gallery_Sconce_{t}_{i}", P(h, GR / math.cos(math.pi / N) - .2, z + 1.9), q, .018, BRASS); make_cyl(f"Gallery_Sconce_{t}_{i}_Cup", q, .05, .04, BRASS, segments=10); make_cyl(f"Gallery_Sconce_{t}_{i}_Candle", (q[0], q[1], q[2] + .10), .022, .17, (.92, .84, .62, 1), segments=8)
    # steps to the shut doors in the north side
    for k in range(4): bx(f"Gallery_Step_{k}", GX - 2.1 + .12 * k, GX + 2.1 - .12 * k, GY + GR - 1.65 + .33 * k, GY + GR, .15 * k, .15 * (k + 1), WOOD_LT if k % 2 else shade(WOOD_LT, .9))
    for k in (-1, 1):
        bx(f"Gallery_Door_{k:+d}", GX + (0.02 if k > 0 else -.95), GX + (.95 if k > 0 else -.02), GY + GR - .06, GY + GR + .02, .6, 3.2, WOOD_DK); bx(f"Gallery_DoorFrame_{k:+d}", GX + k * .97 - .08, GX + k * .97 + .08, GY + GR - .12, GY + GR, .6, 3.3, WOOD_LT)
        for z in (1.0, 2.1): bx(f"Gallery_DoorPanel_{k:+d}_{z}", GX + (.18 if k > 0 else -.80), GX + (.80 if k > 0 else -.18), GY + GR - .085, GY + GR - .05, z, z + .9, WOOD)
    bx("Gallery_DoorFrame_Top", GX - 1.05, GX + 1.05, GY + GR - .14, GY + GR, 3.2, 3.42, WOOD_LT)
    # the crystal ball on its pedestal, and the paper that shines above it
    make_lathe("Pedestal", (GX, GY, .02), [(0, 0), (.62, 0), (.62, .12), (.50, .16), (.50, .24), (.34, .30), (.30, .95), (.40, 1.02), (.44, 1.10), (.44, 1.16), (0, 1.16)], WOOD_DK, segments=20)
    for i in range(6):
        a = i * math.tau / 6; make_cyl(f"Pedestal_Post_{i}", (GX + math.cos(a) * .40, GY + math.sin(a) * .40, .66), .045, .78, IRON, segments=10)
    make_lathe("CrystalBall_Stand", (GX, GY, 1.18), [(0, 0), (.24, 0), (.22, .05), (.12, .08), (.16, .16), (.0, .16)], BRASS, segments=18)
    make_blob("CrystalBall", (GX, GY, 1.60), .29, (0.70, 0.80, 0.96, 1), noise=0.0, rings=16, segments=28, squash=1.0); make_tube("CrystalBall_Ring", [(GX + math.cos(t * math.tau / 24) * .32, GY, 1.60 + math.sin(t * math.tau / 24) * .32) for t in range(12, 25)], .018, BRASS)
    make_rot_box("ShiningPaper", (GX + .02, GY, 2.32), (.27, .012, .38), (0.96, 0.92, 0.78, 1), yaw=.25, roll=.14, pitch=.12)


def make_cyl_wall(name, p, r, c, yaw):
    """a flat disc on a wall that faces `yaw`"""
    n = 14; from _props.geometry import make_mesh
    f = [(math.cos(k * math.tau / n) * r * .8, math.sin(k * math.tau / n) * r) for k in range(n)]; cs, sn = math.cos(yaw), math.sin(yaw); v = [(p[0] + u * cs - d * sn, p[1] + u * sn + d * cs, p[2] + z) for d in (-.012, .012) for u, z in f]
    make_mesh(name, v, [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], c)


def outside():
    """what the west and north windows look on: the still water, the reeds, the far trees"""
    bx("Water_River", -60, -7.3, -30, 60, -1.3, -1.1, (0.26, 0.30, 0.30, 1)); bx("Bank_Far", -60, -34, -30, 60, -1.2, -.6, (0.22, 0.25, 0.18, 1))
    bx("Deck_South", -7, 7, -3.2, -.2, -.14, -.02, (0.40, 0.33, 0.25, 1)); rail("Deck_South_Rail", [(-7, -3.1), (7, -3.1)], -.02); bx("Bank_South", -30, 40, -60, -3.4, -1.25, -.9, (0.26, 0.28, 0.18, 1))
    for i in range(9): tree(f"SouthTree_{i}", -22 + 5 * i, -20 - 4 * (i % 3), 9 + i % 4, 3.4, z=-.95, col=(0.24, 0.28, 0.20, 1), seed=i + 20)
    for i in range(12): tree(f"FarTree_{i}", -38 - 3 * (i % 3), -22 + 6 * i, 9 + i % 4, 3.4, z=-.7, col=(0.20, 0.26, 0.20, 1), seed=i)
    for i in range(9): grass(f"Reeds_{i}", -11 - (i * 1.7) % 5, .5 + 2.3 * i, -1.1, 1.7, .5, (0.34, 0.36, 0.22, 1), 9, i)


def main():
    clear_scene(); saloon(); passage(); gallery(); outside(); out("steamship_interior", gamma=0.5)


if __name__ == "__main__": main()
