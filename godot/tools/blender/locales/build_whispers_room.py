"""The room with the laptop — vol 5 prologue, draft 1 (2026-12-25).

Reads from vol5_prelude_arcana_whispers.json: a page with twenty episodes on it, and
"Leave it." Nothing is said of the room or of who sits there; everything in it comes from
the painting the scene shows (vol5_prelude_whispers_channel.jpg): a laptop awake on a dark
wooden table, a mug, a plant, an unlit lamp, a shelf of books, a window with a lit city.
So: one room, late, nobody in it. The episodes come back to this table twenty times, so it
is built to be looked at from every side: the table in the middle, a daybed, a small
kitchen, the door. The page on the screen is shapes, no words.
Room x -2.5..2.5, y 0..4.8, 2.7 m high; Blender metres, y north.
"""
import math, os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I
from _props import deep_kitchen as K
from _props.deep_den import *

WALL, FLOOR, CEIL, TRIM = (.36, .37, .40, 1), (.26, .19, .14, 1), (.44, .44, .46, 1), (.20, .16, .14, 1)
X, D, H = 2.5, 4.8, 2.7
T = .75


def page(p):
    """what the screen shows: a column of icons, a banner, a round portrait, two lines, five pictures of places in the dark"""
    ink, pale, mid = (.13, .15, .19, 1), (.62, .66, .72, 1), (.34, .38, .44, 1)
    p(-.5, -.40, 0, 1, ink, .0010)
    for i in range(8): p(-.475, -.455, .86 - .09 * i, .89 - .09 * i, mid, .0014); p(-.445, -.415, .868 - .09 * i, .882 - .09 * i, mid, .0014)
    p(-.38, .48, .70, .93, (.10, .12, .17, 1), .0012); p(-.38, .48, .70, .76, (.15, .18, .26, 1), .0014)
    p(-.34, -.27, .53, .66, pale, .0016); p(-.24, -.06, .60, .63, pale, .0014); p(-.24, -.12, .555, .575, mid, .0014)
    for i in range(3): p(-.34 + .10 * i, -.28 + .10 * i, .455, .47, mid, .0014)
    for i, c in enumerate(((.12, .16, .24, 1), (.16, .20, .26, 1), (.30, .22, .13, 1), (.11, .15, .22, 1), (.34, .27, .18, 1))):
        u = -.37 + .172 * i
        p(u, u + .155, .20, .41, c, .0014); p(u + .01, u + .145, .20, .27, shade(c, .5), .0018); p(u + .05 + .012 * i, u + .085 + .012 * i, .25, .34, shade(c, 1.9), .0020)
        p(u, u + .13, .155, .172, pale, .0014); p(u, u + .09, .12, .134, mid, .0014)


def main():
    clear_scene()
    shell("Room", -X, X, 0, D, H, WALL, {'N': [(1.15, 1.7, .82, 2.24)], 'S': [(1.70, .92, 0, 2.08)], 'W': [(.85, .86, 0, 2.08)]}, trimc=TRIM, ceil=CEIL, rail=0, skirt=.14)
    I.make_plank_floor("Room", -X - .1, -.1, X + .1, D + .1, along='Y', w=.11, col=FLOOR, seed=7, vary=.12, name="Floor")
    s = Shape("Floor_Under"); s.box((0, D / 2, -.10), (2 * X + .4, D + .4, .12), (.12, .10, .09, 1), ch=0); s.emit()
    I.make_deep_window("Win", 1.15, D + .1, '-Y', w=1.7, h=1.42, z_mid=1.53, units=2, col=TRIM, glass=False)
    I.make_curtain_pair("Curtain", 1.15, D, '-Y', w=1.75, z_top=2.42, z_bot=.05, off=.12, pane=.30, col=(.40, .40, .44, 1), rod_col=IRON, folds=5, deep=.045, seed=3, over=.10)
    I.make_real_door("Front_Door", 1.70, -.1, axis='X', w=.92, h=2.08, col=(.26, .21, .18, 1), trim=TRIM)
    I.make_real_door("Bath_Door", -X - .1, .85, axis='Y', w=.86, h=2.08, col=(.26, .21, .18, 1), trim=TRIM, open_deg=24, swing=-1, hinge=1)
    # beyond the door that stands ajar: a narrow bathroom, only its edge
    shell("Bath", -X - 1.7, -X - .2, .1, 1.7, H, (.42, .46, .48, 1), t=.1, trimc=TRIM, ceil=CEIL, sides='NSW', rail=0, crown=False)
    s = Shape("Bath_Things")
    for i in range(8):
        for j in range(8): s.box((-X - 1.62 + .20 * i, .20 + .20 * j, -.012), (.196, .196, .024), (.56, .58, .58, 1) if (i + j) % 2 else (.20, .22, .24, 1), ch=0)
    s.box((-X - 1.42, .95, .74), (.44, .54, .14), (.72, .74, .74, 1), ch=.03); s.lathe([(.10, 0), (.085, .06), (.06, .4), (.10, .68)], (.72, .74, .74, 1), 18, c=(-X - 1.46, .95, 0)); s.box((-X - 1.69, .95, 1.5), (.02, .46, .62), (.50, .56, .60, 1), ch=.004)
    s.tube([(-X - 1.60, .95, .80), (-X - 1.60, .95, .93), (-X - 1.48, .95, .93), (-X - 1.47, .95, .89)], .010, (.7, .7, .7, 1), 7); s.emit()
    s = Shape("Radiator")
    with s.at((1.15, D - .15, 0)): radiator(s, 18, .58, (.44, .44, .46, 1), pitch=.05)
    s.emit()
    # ── the table ──
    s = Shape("Table"); W, B = 1.65, .92; cy = 2.32
    with s.at((.10, cy, 0)):
        for i in range(6): s.box((0, -B / 2 + B * (i + .5) / 6, T - .019), (W, B / 6 - .0025, .038), shade((.30, .19, .12, 1), (1., 1.12, .92, 1.06, .97, 1.1)[i]), ch=.004)
        for i in (-1, 1):
            for j in (-1, 1): s.loft([[(i * (W / 2 - .07) + a * q, j * (B / 2 - .07) + b * q, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((.020, 0), (.034, T - .16), (.036, T - .038))], (.24, .15, .10, 1))
            s.box((0, i * (B / 2 - .07), T - .085), (W - .18, .022, .095), (.24, .15, .10, 1), ch=.003); s.box((i * (W / 2 - .07), 0, T - .085), (.022, B - .18, .095), (.24, .15, .10, 1), ch=.003)
    s.emit()
    s = Shape("Laptop")
    with s.at((.12, cy - .06, T), yaw=-7): laptop(s, .345, .24, 107., (.27, .28, .31, 1), page)
    s.emit()
    s = Shape("Charger"); cable(s, [(-.045, cy + .02, T + .008), (-.16, cy + .10, T + .006), (-.12, cy + .28, T + .006), (.05, cy + .44, T + .008), (.06, cy + .475, T - .03), (.10, cy + .60, .25), (.24, cy + 1.0, .012), (.10, D - .4, .012), (-.05, D - .03, .02), (-.05, D - .02, .28)], .0035); s.box((.21, cy + .92, .014), (.10, .05, .026), BLACK, yaw=60, ch=.006); s.emit()
    s = Shape("Mug"); mug(s, -.34, cy - .20, T, (.17, .19, .23, 1), .043, .098, yaw=20); s.emit()
    K.pot("Plant_Pot", -.50, cy + .22, T, .070, .115, (.40, .38, .36, 1)); K.plant("Plant_Leaves", -.50, cy + .22, T + .10, h=.24, r=.19, n=34, leaf_l=.095, leaf_w=.055, col=(.20, .32, .22, 1), seed=4, trail=.35)
    s = Shape("Table_Papers")
    for i in range(4): s.box((.56 + .01 * i, cy + .10 - .012 * i, T + .001 + .0014 * i), (.21, .295, .0013), shade(PAPER, .92 + .03 * i), yaw=-14 + 7 * i, ch=0)
    s.rod((.50, cy + .02, T + .0085), (.60, cy + .12, T + .0085), .0038, (.14, .20, .34, 1), 7); s.box((.62, cy - .22, T + .0045), (.074, .150, .009), (.12, .12, .14, 1), yaw=-16, ch=.003); s.emit()
    I.make_real_chair("Chair_In", .06, cy - .82, 0, col=(.28, .18, .12, 1), cushion=True, seat_col=(.26, .27, .30, 1), seed=2); I.make_real_chair("Chair_By_Window", 1.00, cy + .74, math.radians(152), col=(.28, .18, .12, 1), cushion=False, seed=5)
    s = Shape("Jumper"); 
    with s.at((.06, cy - .82, 0)): drape(s, -.21, .21, [(.22 - .30, .50), (-.185, .62), (-.215, .88), (-.245, .935), (-.285, .90), (-.31, .66), (-.32, .44)], (.28, .30, .36, 1), seed=3, folds=3, deep=.014, skew=.02)
    s.emit()
    # ── behind it: the lamp nobody has lit, books, a picture ──
    s = Shape("Sideboard")
    with s.at((-1.72, D - .24, 0)):
        s.box((0, 0, .43), (1.25, .42, .56), (.25, .17, .12, 1), ch=.006); s.box((0, -.005, .725), (1.31, .46, .03), (.30, .20, .14, 1), ch=.006)
        for x in (-.55, .55):
            for y in (-.15, .15): s.rod((x, y, .15), (x * 1.03, y * 1.12, 0), .020, (.22, .15, .10, 1), 8, r2=.012)
        for i in (-1, 0, 1): s.box((i * .41, -.216, .44), (.40, .016, .50), (.29, .20, .14, 1), ch=.004); s.lathe([(0, -.024), (.011, -.020), (.008, -.006), (.010, 0)], BRASS, 10, 'y', (i * .41 + (.15 if i < 1 else -.15), -.224, .50))
    s.emit()
    s = Shape("Lamp"); lamp(s, -2.10, D - .24, .74, .60, (.30, .31, .34, 1), (.56, .55, .52, 1), .175, 'jug', lit=False); s.emit()
    I.make_books_stack("Side_Books", -1.62, D - .22, z0=.74, n=5, yaw=.2, seed=4); s = Shape("Side_Bowl"); s.lathe([(0, .74), (.05, .74), (.055, .755), (.125, .80), (.12, .803), (.05, .762), (0, .76)], (.34, .36, .40, 1), 24, c=(-1.27, D - .25, 0)); s.box((-1.28, D - .25, .776), (.05, .02, .012), BRASS, yaw=30, ch=.003); s.emit()
    I.make_framed("Picture_Big", (-1.72, D, 1.66), '-Y', .86, .62, picture='bayou', col=TRIM, seed=3); I.make_framed("Picture_Small", (-X, 4.35, 1.62), '+X', .40, .52, picture='leaves', col=TRIM, seed=8)
    I.make_real_bookcase("Shelves", -.42, D, '-Y', w=.92, h=2.05, d=.29, shelves=5, col=(.25, .17, .12, 1), seed=8, fill=('boxes', 'mixed', 'books', 'books', 'books'))
    # ── west: a daybed someone sleeps in ──
    s = Shape("Daybed")
    with s.at((-2.02, 2.72, 0), yaw=90): sofa(s, 1.95, .90, 2, (.24, .28, .35, 1), seed=6, arm=.16, h=.80)
    s.emit()
    s = Shape("Daybed_Blanket")
    with s.at((-1.98, 2.36, 0), yaw=82): rumple(s, 1.0, .72, .19, (.36, .36, .40, 1), seed=8, lie=lambda x, y: .485)
    cushion(s, (-1.98, 3.32, .585), (.42, .56, .14), (.56, .58, .62, 1), 5, r=.11, crown=.05, yaw=-8, pitch=-14); s.emit()
    s = Shape("Rug")
    with s.at((-.95, 2.72, 0), yaw=90): carpet(s, 2.3, .85, ((.22, .24, .30, 1), (.44, .43, .42, 1), (.30, .24, .22, 1), (.36, .34, .36, 1), (.44, .43, .42, 1)), seed=2, medallion=False, bands=((0, 0), (.06, 1), (.08, 2), (.18, 1), (.20, 0)), step=.13)
    s.emit()
    I.make_photo_line("Photos", (-X, 1.86, 1.62), (-X, 3.9, 1.70), '+X', sag=.10, n=11, seed=5)
    # ── east: the kitchen ──
    s = Shape("Kitchen_Units")
    with s.at((X, 2.55, 0), yaw=-90): kitchen(s, 2.66, (.30, .32, .34, 1), (.20, .19, .19, 1), ('fridge', 'sink', 'stove', 'drawer'), uppers=True, seed=2, tile=(.44, .46, .48, 1), up=(1.45, 2.12))
    s.emit()
    s = Shape("Kitchen_Things")
    with s.at((X, 2.55, 0), yaw=-90):
        kettle(s, .33, -.18, .93, (.38, .40, .44, 1), yaw=200); bottle(s, 1.16, -.16, .90, .28, .034, (.20, .26, .16, 1))
        s.lathe([(0, .90), (.055, .90), (.06, .91), (.06, 1.04), (.054, 1.04), (.052, .915), (0, .912)], (.40, .42, .46, 1), 18, c=(.96, -.17, 0))
        for i in range(5): a = i * 1.26; s.rod((.96, -.17, .93), (.96 + .06 * math.cos(a), -.17 + .06 * math.sin(a), 1.16 + .02 * (i % 3)), .006, (.42, .30, .20, 1) if i % 2 else (.55, .55, .56, 1), 6)
        for i in range(4): s.lathe([(0, 0), (.055, 0), (.115, .016), (.117, .020), (.055, .006), (0, .006)], (.60, .61, .62, 1), 22, c=(-.42, -.24, .90 + .0085 * i))
        mug(s, -.60, -.40, .90, (.44, .28, .22, 1), yaw=60)
    s.emit()
    # ── south: the door, what hangs beside it ──
    I.make_coat_hooks("Coats", (.62, 0, 1.68), '+Y', w=.72, hooks=4, col=TRIM, hang=(('coat', 0, 8), ('hoodie', 2, 4)), seed=3)
    I.make_shoes("Shoes", .55, .24, 1.5, kind='sneaker', col=(.26, .28, .32, 1), seed=4); I.make_backpack("Bag", -.18, .20, 0., col=(.22, .25, .30, 1), seed=2)
    I.make_real_bookcase("Low_Shelf", -1.34, 0, '+Y', w=1.15, h=.86, d=.30, shelves=2, col=(.25, .17, .12, 1), seed=11, fill=('boxes', 'books'))
    s = Shape("Low_Shelf_Top"); open_book(s, -1.05, .15, .875, .12, .19, yaw=170, col=(.24, .28, .38, 1)); s.lathe([(0, .875), (.045, .875), (.062, .93), (.05, 1.0), (.024, 1.05), (.030, 1.09), (.026, 1.09), (.018, 1.05), (0, 1.04)], (.36, .38, .44, 1), 22, c=(-1.66, .16, 0)); s.emit()
    I.make_framed("Picture_S", (-1.34, 0, 1.55), '+Y', .74, .54, picture='boat', col=TRIM, seed=6)
    s = Shape("Ceiling_Light"); s.lathe([(0, H - .09), (.10, H - .085), (.15, H - .05), (.155, H - .02), (.13, H), (0, H)], (.58, .58, .58, 1), 28, c=(.1, 2.3, 0)); s.emit()
    city("Blocks", -46, 50, D + 26, -24., seed=17, near=(20., 33.), rows=4, lit=.22, col=((.20, .21, .26, 1), (.24, .22, .24, 1), (.17, .19, .24, 1)))
    out("whispers_room", gamma=.55)


if __name__ == "__main__": main()
