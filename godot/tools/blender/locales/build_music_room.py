"""The music room of the professor's house in Poblano — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch3_hand_in_the_dust 7–10 the piano; "the dusty wind coming through the western window
     and the candle left out to drip over photographs"; the parade "bled through batik"
  ch3 44–47 "the dust on the lid had grown thick enough to hold the shape of a hand"; the music
     stand; ch3 72 "the only room in the house without a lock"; ch11 16 "had lain under the
     piano on the cool tiles"
  ch9 69 "a piano in the music room that nobody plays, its lid closed over a nest of paperbacks"
  ch41 20–24 the bench, "Her mother’s bench"; "her back against the piano’s leg"; "the window,
     where the batik hung over the glass with the street light behind it, so that its pattern
     of birds stood out dark on a field of dull gold"; ch41 80, 106 "Across the street, under
     the lamp"; "the lamp post, which was only a lamp post, with nobody under it"
  ch69 14 "the window beside the door, the window of the room with the piano"; ch3 95 "Across
     the street the saint-seller"; ch3 25 vidfeed on the walls outside
Room x 0..5, y 0..5.2, 3.3 m high. The street and the one window are west (x 0); the door
to the hall is in the south wall. The piano stands along the south side with its keys to
the north, so that a view from the east door corner is the one in vol9_music_room.jpg. The
street lies 1.1 m below the floor. The painting's guitar, masks, records, armchair and
second candle niche are not in the text; the armchair and a shelf of books are kept, plain.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

WALL, TRIM, TILE = (0.42, 0.52, 0.49, 1), (0.30, 0.21, 0.16, 1), (0.52, 0.40, 0.33, 1)


def bird(b, y, z, s, flip=1):
    """one batik bird, flat on the cloth, seen from the room"""
    c = (0.30, 0.16, 0.12, 1)
    for u, v, w, h, r in ((0, 0, .15, .06, .15), (.085, .045, .05, .05, 0), (-.10, -.02, .10, .025, -.3), (-.01, .055, .10, .04, .7), (.12, .045, .03, .012, 0)): b.box(0, 0, 0, 0, 0, 0, c); b.v = b.v[:-8]; b.f = b.f[:-6]; b.c = b.c[:-6]; b._put([(0, a * w / 2, q * h / 2) for a, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(.006, a * w / 2, q * h / 2) for a, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], (.118, y + flip * u * s, z + v * s), 0, c, pitch=flip * r)


def main():
    clear_scene(); rnd = random.Random(5)
    room("Music", 0, 5, 0, 5.2, 3.3, WALL, TILE, shade(WALL, 1.15), {"W": [(3.35, .72, 2.62, 1.50)], "S": [(4.25, 0, 2.05, .9)]}, base=TRIM); b = Batch("Music_Tiles")
    for i in range(14):
        for j in range(15):
            if (i + j) % 2: b.box(.18 + .355 * i, .18 + .35 * j, 0, .345, .34, .004, shade(TILE, .72))
    b.done(); [bx(f"Music_Beam{i}", 0, 5, .9 + 1.7 * i, 1.08 + 1.7 * i, 3.12, 3.3, TRIM) for i in range(3)]
    window("WestWindow", "W", 0, 3.35, .72, 2.62, 1.50, TRIM, 2, 3); door("HallDoor", "S", 0, 4.25, shade(WOOD, .8), w=.9, h=2.05, frame=TRIM)
    # the batik over the glass, one side drawn back a little
    GOLD = (0.72, 0.53, 0.28, 1); rod("Batik_Rod", (.10, 2.42, 2.80), (.10, 4.30, 2.80), .014, IRON); curtain("Batik", "W", 0, 2.92, 4.22, .60, 2.80, GOLD, folds=5, depth=.025, out=.06); curtain("Batik_Drawn", "W", 0, 2.44, 2.70, .60, 2.80, shade(GOLD, .85), folds=4, depth=.05, out=.06); q = Batch("Batik_Birds")
    for i in range(3):
        for j in range(5): bird(q, 3.12 + .45 * i + (.10 if j % 2 else 0), .86 + .43 * j, 1.35, 1 if j % 2 else -1)
    q.done(); [flat(f"Batik_Band{i}", "W", 0, 2.92, 4.22, .115, .122, z, z + .05, (0.44, 0.16, 0.14, 1)) for i, z in enumerate((.64, 2.62))]
    # the piano: dust on the lid with the shape of a hand in it, the candle, the photographs, the bench
    piano("Piano", 1.75, 1.72, math.pi); px, py = 2.12, 1.92; HAND = (0.15, 0.13, 0.13, 1)
    make_rot_box("Hand_Palm", (px, py, 1.012), (.085, .09, .006), HAND, yaw=.3); [make_rot_box(f"Hand_Finger{i}", (px + math.cos(a) * .085, py + math.sin(a) * .085, 1.012), (.075 if i else .06, .019, .006), HAND, yaw=a) for i, a in enumerate((2.75 - 3.14, 4.05 - 3.14 + 3.14, 4.45, 4.85, 5.25))]
    candle("PianoCandle", 1.22, 1.98, 1.02, .16, .026); [make_rot_box(f"Drip{i}", (1.22 + math.cos(i * 1.3) * .055, 1.98 + math.sin(i * 1.3) * .055, 1.024), (.05, .03, .014), WAX, yaw=i * 1.3) for i in range(6)]
    for i, (x, y, a) in enumerate(((1.30, 1.84, .3), (1.10, 1.86, -.4), (1.18, 1.70, .9), (1.36, 1.68, -.2), (.98, 2.0, .1))): make_rot_box(f"Photo{i}", (x, y, 1.013 + .003 * i), (.18, .13, .004), (0.86, 0.84, 0.78, 1), yaw=a); make_rot_box(f"Photo{i}_Image", (x, y, 1.0165 + .003 * i), (.15, .10, .002), (0.34, 0.33, 0.32, 1), yaw=a)
    make_soft_box("Bench_Seat", (1.75, 3.02, .47), (.92, .36, .08), (0.36, 0.18, 0.15, 1), round=.25); bx("Bench_Frame", 1.31, 2.19, 2.86, 3.18, .37, .44, (0.15, 0.12, 0.12, 1)); [make_lathe(f"Bench_Leg{i}", (x, y, 0), [(0, 0), (.022, 0), (.03, .30), (.03, .38), (0, .38)], (0.15, 0.12, 0.12, 1), segments=8) for i, (x, y) in enumerate(((1.36, 2.90), (2.14, 2.90), (1.36, 3.14), (2.14, 3.14)))]
    # books, because the whole house is books; a chair, a small table
    book_wall("Shelf_N", "N", 5.2, .75, 4.1, .1, 2.9, WOOD_DK, .28, .36, seed=2); book_wall("Shelf_E", "E", 5, 1.35, 3.3, .1, 2.2, WOOD_DK, .28, .36, seed=3)
    armchair("Armchair", 4.35, 4.42, -.75, (0.44, 0.24, 0.22, 1), WOOD_DK); round_table("SideTable", 3.42, 4.62, .26, .58, WOOD_DK); books_flat("SideTable_Books", 3.40, 4.60, .58, 4, seed=5); table_lamp("SideTable_Lamp", 3.52, 4.72, .58, .42, (0.88, 0.78, 0.56, 1), BRASS)
    rug("Rug", .85, 3.4, 3.35, 4.7, (0.46, 0.22, 0.20, 1)); [books_flat(f"FloorBooks{i}", x, y, 0, n, seed=i + 8, yaw=i) for i, (x, y, n) in enumerate(((.42, 4.85, 9), (4.72, 3.75, 11), (4.62, 1.05, 8), (3.05, .35, 7), (.35, 1.9, 6)))]
    frame("Picture_S", "S", 0, 2.9, 1.85, .60, .75, BRASS, (0.36, 0.34, 0.32, 1)); frame("Picture_S2", "S", 0, 1.55, 2.05, .50, .42, WOOD_DK, (0.66, 0.62, 0.54, 1)); frame("Picture_W", "W", 0, 1.35, 1.95, .52, .66, WOOD_DK, (0.60, 0.56, 0.50, 1)); frame("Picture_E", "E", 5, 4.1, 1.9, .6, .8, BRASS, (0.30, 0.34, 0.34, 1)); flat("Clock_Case", "E", 5, .55, .85, 0, .14, 1.5, 2.2, WOOD_DK); flat("Clock_Face", "E", 5, .60, .80, .14, .15, 1.92, 2.12, WHITE)
    rod("Ceiling_Cord", (2.7, 2.7, 3.3), (2.7, 2.7, 2.62), .010, BLACK); make_lathe("Ceiling_Lamp", (2.7, 2.7, 2.36), [(.21, 0), (.08, .24), (.03, .28), (.02, .28), (.07, .23), (.195, 0)], (0.80, 0.68, 0.46, 1), segments=16, loop=True); plant("Plant", .45, 2.05 - .75, 0, .9, .32, seed=3)
    # the street below, the lamp post, the saint shop and its neighbours, payday bunting
    Z = -1.1; bx("Street", -6.6, -.2, -24, 28, Z - .3, Z, (0.42, 0.40, 0.38, 1)); bx("Street_Walk", -6.6, -5.5, -24, 28, Z, Z + .12, (0.56, 0.53, 0.49, 1)); post_lamp("StreetLamp", -5.6, 4.4, Z + .1, 3.7)
    for i, (w, f, c, g) in enumerate(((7, 2, 3, [("shutter", 2.0, 2.3, (0.32, 0.40, 0.38, 1)), ("shutter", 5.2, 2.3, (0.36, 0.32, 0.30, 1))]), (6.4, 3, 4, [("shop", 2.4, 3.0, (0.30, 0.40, 0.46, 1)), ("arch", 5.2, 1.2, WOOD)]), (7, 2, 2, [("door", 1.4, 1.0, WOOD), ("shutter", 4.6, 2.6, (0.28, 0.36, 0.42, 1))]))): placed(lambda: house_front(f"Across{i}", w, f, BARRIO[c], g, seed=i + 2, candles=True), (-6.7, -6.6 + 7.1 * i, Z + .1), yaw=math.pi / 2)
    for i in range(9): x = -6.15 if i < 5 else -5.85; saint(f"StreetSaint{i}", x, .9 + .55 * (i % 5) + (.25 if i > 4 else 0), Z + .12, .62 + .1 * (i % 3), mantle=((0.30, 0.42, 0.62, 1), (0.58, 0.26, 0.24, 1), (0.36, 0.46, 0.34, 1))[i % 3], yaw=math.pi / 2, child=i % 4 == 0)
    bunting("BuntingA", (-.3, 6.5, 3.4), (-6.6, 2.0, 4.0), .5, 12); bunting("BuntingB", (-.3, .5, 3.6), (-6.6, 5.5, 3.8), .5, 12, 2)
    out("music_room", gamma=.72)


if __name__ == "__main__": main()
