"""The Pit Stop DINER's back office (vol6).

THE TEXT. vol6_ch0_prelude: "Ben Kowalski is in the back office of the Pit Stop
before anybody else, because the diner opens at seven ... the hour before the
doors open is the only quiet hour he gets." "He's at the old desk in the back —
the one that used to be Rick's father's — in the chair that's been reupholstered
twice, his knees too big for the kneehole, a legal pad in front of him." "On the
legal pad, in careful block letters: WHAT I KNOW ..." "He has crossed out the
last line and rewritten it below". vol6_ch3: "the little desk in the back
office"; "He puts the list in the bottom drawer, under the folded apron, closes
the drawer, and goes out to the grill." vol6_ch4: "Ben is at the back office
door when Jesse comes through the kitchen"; Ben, through the office door, sees
the man at the pass-through.

DRAFT 7 (2026-12-25), fitted to the first painting. Andy had two angles painted over
the old, simple set (draft 5) before draft 6 was ready, and the paintings stay. Angle
1 ("from the door to the desk") is drawn from its own camera, so the front of the
room now stands where it has it: `_props/fit_pitstop.py` measures the picture and
builds what it shows. Moved for it: the west wall 15 cm in, leaning in by 4.5 cm a
metre; the desk's wall 25 cm nearer; the east wall 55 cm out, with a boxed-in piece
behind the tall cabinet; the ceiling at 2.72 over the desk, rising toward the door.
New from it: the one long desk (92 cm high, as painted) with one pedestal, lamp, flat
screen, keyboard, walkie-talkie, tape; the green swivel chair on its mat; the waste
basket with its bag; the iron safe under the window, the blind two thirds down; the
corkboard and the long clipboard on the west wall; the framed picture of the diner at
night, the calendar, the key board, the speaker; the tall three-drawer cabinet; the
steel shelving on its steel table with foam boxes, tins, radio, mugs, coffee maker,
towel, cartons. Walls: grooved boards from the green skirting up. Taken out of draft
6 there: the double-pedestal desk with its phone, adding machine and trays, the wall
clock, the small photographs, the wooden shelves, ladder, fan, folding chairs, mop
bucket. Kept from draft 6: the door and the kitchen behind it (10 m, laid out as
build_pit_stop_interior has it), the two filing cabinets, time clock and cards,
aprons, hand truck, extinguisher, the lot behind the window (no sign out there; its
two nearest oaks and Ben's truck moved to where the painting has trees and a truck).
Angle 3's painting ("the desk, close") is not drawn from its camera (its corners are
off by some 290 pixels of 2048, and no other one camera explains them better than by
75): nothing can be built to it that angle 1 allows, so fixes/v6_pit_stop_office.json
leaves it out whole.
Draft 8 should: see how the painted new angles sit on the leaning walls and the tall
cabinet; put the folded apron of ch3 in the bottom drawer again, open, as a view of
its own; give ch3 its own pad (its list is numbered).

Coordinate frame: Blender Z-up, metres; the floor x -1.75..2.45, y 0.1..4.65. glTF
export maps (x, y, z) to Godot (x, z, -y).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, export_glb
from _props import deep_backrooms as D
from _props.deep_backrooms import Mass, PI, shade, mix, rring, boards, floor_tiles, tiles
from _props.deep_out import make_board_fence, make_treeline_far, make_roofs_far, make_live_oak, make_ac_unit
from _props.deep_works import pickup
from _props import fit_pitstop as P1                                           # the room as its first painting has it

X0, X1, Y0, Y1 = -1.75, 2.45, .1, 4.65          # the painting's room: the west wall leans in by LEAN a metre, the ceiling falls by FALL toward the desk
LEAN, FALL, HN = .045, .045, 2.715; H = 2.80     # HN: the ceiling at the desk's wall
top = lambda y: HN + FALL * (Y1 - y); west = lambda z: X0 + LEAN * z
WIN = (1.32, 2.700, .930, 2.390)                 # the window in the W wall: y0, y1, z0, z1
DX0, DX1, DH = -.55, .41, 2.10                # the door opening in the S wall
WALL = (.68, .65, .57, 1); GROOVE = (.34, .28, .20, 1); SKIRT = (.20, .28, .25, 1); TRIM = (.40, .24, .14, 1); PAPER = (.90, .88, .82, 1); STEEL = (.66, .68, .70, 1); STEEL_DK = (.44, .46, .48, 1); DARK = (.13, .13, .14, 1)
CARD = (.70, .55, .36, 1); WHITE = (.88, .87, .82, 1); QUARRY = (.52, .32, .24, 1); FRP = (.64, .70, .60, 1); BRASS = D.BRASS; DESK = P1.TOP


# ════════════════════════════════════════════════════════════════ the shell
def west_frame(m, y=0.0, ky=0.0, z=0.0):
    """on the west wall: x along it to the north, -y into the room, z up with its lean (and by ky along the wall, true at height z)"""
    return P1.skew(m, (X0, y - ky * z, 0), (0, 1, 0), (-1, 0, 0), (LEAN, ky, 1))


def build_shell():
    m = Mass("Floor"); m.bx(X0 - .3, X1 + .2, Y0 - .1, Y1 + .2, -.15, -.004, (.30, .24, .18, 1), 0)
    p = .53; xs = [-1.95] + [1.10 + p * k for k in range(-5, 3)] + [X1]; ys = [Y0] + [2.95 + p * k for k in range(-5, 4)] + [Y1]      # wide old tiles, as the painting's joints run
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            if x1 - x0 < .03 or y1 - y0 < .03: continue
            g, b, q = .0025, .006, .92 + .14 * ((i * 7 + j * 5) % 6) / 5
            V = [(x0 + g, y0 + g, -.004), (x1 - g, y0 + g, -.004), (x1 - g, y1 - g, -.004), (x0 + g, y1 - g, -.004), (x0 + b, y0 + b, 0), (x1 - b, y0 + b, 0), (x1 - b, y1 - b, 0), (x0 + b, y1 - b, 0)]
            m.open(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], shade((.50, .46, .40, 1), q), (0, 0, 1))
    m.done()
    y0, y1, z0, z1 = WIN; T = 3.10; ry0, ry1, rz = 1.20, 2.600, .770               # T: over the ceiling; r: the wall steps back under the window, the safe stands half in there
    m = Mass("Wall_W"); out = (.76, .72, .62, 1)
    with west_frame(m):
        for q in ((Y0 - .2, ry0, -.15, T), (ry1, Y1 + .2, -.15, z0 - .05), (y1 + .045, Y1 + .2, z0 - .05, z1), (ry0, Y1 + .2, z1, T), (ry0, ry1, rz, z0 - .05), (ry0, y0 - .045, z0 - .05, z1)): m.bx(q[0], q[1], .1, .2, q[2], q[3], out, 0); m.bx(q[0], q[1], 0, .1, q[2], q[3], GROOVE, 0)
    m.bx(X0 - .27, X0 - .200, ry0 - .05, ry1 + .05, -.15, rz + .06, WALL, 0); m.done()
    m = Mass("Wall_E"); m.bx(X1, X1 + .2, Y0 - .2, Y1 + .2, -.15, T, GROOVE, 0); m.done()
    m = Mass("Wall_N"); m.bx(X0 - .2, X1, Y1, Y1 + .2, -.15, T, GROOVE, 0); m.done()
    m = Mass("Wall_S"); m.bx(X0 - .2, DX0, Y0 - .1, Y0, -.15, T, GROOVE, 0); m.bx(DX1, X1 + .2, Y0 - .1, Y0, -.15, T, GROOVE, 0); m.bx(DX0, DX1, Y0 - .1, Y0, DH, T, GROOVE, 0)
    m.bx(X0 - .2, DX0, Y0 - .2, Y0 - .1, -.15, T, (.84, .82, .75, 1), 0); m.bx(DX1, X1 + .2, Y0 - .2, Y0 - .1, -.15, T, (.84, .82, .75, 1), 0); m.bx(DX0, DX1, Y0 - .2, Y0 - .1, DH, T, (.84, .82, .75, 1), 0); m.done()
    # the wall behind the tall cabinet comes forward to its back, up to the ceiling
    cy, cx = 3.268, 2.222; m = Mass("Wall_Chase"); k = P1.CK
    P1.hexa(m, [(cx, cy, 0), (X1 + .05, cy, 0), (X1 + .05, Y1 + .05, 0), (cx, Y1 + .05, 0)], [(cx + k * T, cy, T), (X1 + .05, cy, T), (X1 + .05, Y1 + .05, T), (cx + k * T, Y1 + .05, T)], GROOVE)
    with P1.skew(m, (cx, cy, 0), (1, 0, 0), (0, 1, 0), (k, 0, 1)): boards(m, (0, 0, 0, 0), X1 - cx + .30, 0, T, WALL, seed=7, widths=(.13, .16), gap=.010, up=.005, odd=.05)
    with P1.skew(m, (cx, Y1, 0), (0, -1, 0), (1, 0, 0), (k, 0, 1)): boards(m, (0, 0, 0, 0), Y1 - cy, 0, T, WALL, seed=8, widths=(.13, .16, .19), gap=.010, up=.005, odd=.05)
    m.done()
    # grooved boards from the floor up, a tall green skirting
    m = Mass("Wall_Boards"); L, W = Y1 - Y0, X1 - X0 + .3; sk = [(0, 0), (-.018, 0), (-.018, .108), (-.010, .122), (0, .128)]; pick = dict(widths=(.13, .16, .19), gap=.010, up=.005, odd=.05)
    with west_frame(m):
        with m.at(0, 0, 0): boards(m, (Y0, 0, 0, 0), L, .0, T, WALL, holes=((y0 - Y0 - .09, y1 - Y0 + .05, z0 - .10, z1 + .10), (ry0 - Y0, ry1 - Y0, -.1, rz)), seed=1, **pick)
        for a, b in ((Y0, ry0), (ry1, Y1)): m.prism(sk, a, b, SKIRT, 'X')
    with m.at(X0 - .200, 0, 0, yaw=PI / 2): m.prism(sk, ry0, ry1, SKIRT, 'X')
    door = (X1 - DX1 - .09, X1 - DX0 + .09, 0, DH + .10)
    for fr, w, holes, seed in (((X1, cy, 0, -PI / 2), cy - Y0, (), 2), ((X0 - .1, Y1, 0, 0), cx - X0 + .1, (), 3), ((X1, Y0, 0, PI), W, (door,), 4)):
        boards(m, fr, w, 0, T, WALL, holes=holes, seed=seed, **pick)
        runs = [(0, w)]
        for a, b, _, _ in holes: runs = [(0, a), (b, w)]
        with m.at(*fr[:3], yaw=fr[3]): [m.prism([(y, z * (1.30 if seed == 3 else 1)) for y, z in sk], a, b, SKIRT, 'X') for a, b in runs]
    for a, b, x0, x1 in ((0, T, cx, X1),): m.bx(x0 + .012, x1, cy - .018, cy, 0, .125, SKIRT, .004)
    m.done()
    build_ceiling(); build_door(); build_window()


def build_ceiling():
    m = Mass("Ceil"); r = math.atan(FALL); tile = (.52, .46, .36, 1); rail = (.46, .41, .33, 1); y1 = Y1 + .15                              # worked in its own fallen plane: y from the desk's wall, z from the ceiling
    fr = dict(x=0, y=Y1, z=HN, roll=-r)
    with m.at(**fr):
        m.bx(X0 - .3, X1 + .2, -(Y1 - Y0) - .25, .15, .03, .12, (.70, .68, .62, 1), 0)
        xs = [X0 - .3] + [-1.05 + 1.02 * i for i in range(4)] + [X1 + .1]; ys = [-(Y1 - Y0) - .1] + [-.66 - .77 * j for j in range(4, -1, -1)] + [.05]
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            for j, (a, b) in enumerate(zip(ys, ys[1:])): m.bx(x0, x1, a, b, .002, .035, shade(tile, .96 + .05 * ((i * 5 + j * 3) % 4) / 3), 0)
        for x in xs[1:-1]: m.bx(x - .013, x + .013, ys[0], .02, -.005, .004, rail, 0)
        for y in ys[1:-1]: m.bx(xs[0], xs[-1], y - .013, y + .013, -.004, .004, rail, 0)
        # the ceiling's edge, a plain angle round the walls; on the leaning walls it follows them
        m.bx(X0 - .2, 2.0, -.022, .02, -.020, .004, rail, .003)
    with west_frame(m): m.loft([[(y, a, top(y) + b) for a, b in ((.01, -.022), (-.022, -.022), (-.022, .01), (.01, .01))] for y in (Y0, Y1)], rail)
    m.done()
    def tubes(name, x0, x1, y0, y1, drop, y=None):                              # a strip light: a flat pan, two tubes under it, its ends turned down
        m = Mass(name)
        with m.at(**fr):
            a, b = y0 - Y1, y1 - Y1; m.bx(x0, x1, a, b, -drop * .55, .004, (.80, .76, .64, 1), .006); [m.bx(x, x + s * .030, a, b, -drop, .002, (.80, .76, .64, 1), .004) for x, s in ((x0, 1), (x1, -1))]
            for t in (.26, .74): v = a + (b - a) * t; m.cyl((x0 + .03, v, -drop * .72), (x1 - .03, v, -drop * .72), .026, (1.0, .92, .70, 1), 14)
        m.done()
    tubes("Fluor_0", -.845, .720, 3.640, 3.800, .072); tubes("Fluor_1", -.735, .728, 1.10, 1.43, .078)
    m = Mass("Ceil_Vent")
    with m.at(**fr):                                                                # the air: a register over the door of the kitchen
        x, y = 1.45, -3.55
        for k in range(5):
            r_, z = .295 - k * .055, -.006 + k * .003; m.loft([[(x + u * q, y + v * q, zz) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, zz in ((r_, z), (r_ - .040, z - .022), (r_ - .044, z - .018), (r_ - .006, z + .004))], rail, close=True)
        m.bx(x - .30, x + .30, y - .30, y + .30, -.002, .0015, DARK, 0); m.bx(x - .03, x + .03, y - .03, y + .03, -.026, .0, rail, .003)
    m.done()
    m = Mass("Smoke"); y = 2.55; z = top(y) + .002; m.lathe((-.75, y, z), [(.066, 0), (.068, -.012), (.060, -.032), (.040, -.042), (.0, -.044)][::-1], WHITE, 22); m.done()


def build_door():
    m = Mass("Door_Frame")
    for s, x in ((-1, DX0), (1, DX1)):
        m.bx(x, x - s * .022, Y0 - .2, Y0, 0, DH, TRIM, 0); m.bx(x - s * .022, x - s * .036, Y0 - .10, Y0 - .06, 0, DH - .02, TRIM, .002)
        for y, d in ((Y0, 1), (Y0 - .2, -1)): m.prism([(0, 0), (s * .085, 0), (s * .085, d * .026), (s * .068, d * .032), (s * .020, d * .024), (0, d * .018)], 0, DH + .012, TRIM, 'Z', c=(x, y, 0))
    m.bx(DX0, DX1, Y0 - .2, Y0, DH - .022, DH, TRIM, 0)
    for y, d in ((Y0, 1), (Y0 - .2, -1)): m.bx(DX0 - .100, DX1 + .100, y, y + d * .036, DH + .012, DH + .105, TRIM, .008)
    m.prism([(-.10, -.004), (-.085, .008), (.085, .008), (.10, -.004)], DX0 + .02, DX1 - .02, STEEL, 'X', c=(0, Y0 - .1, 0)); m.done()
    m = Mass("Door")                                                              # open right back on the wall, the kitchen side of it to the room
    w = DX1 - DX0 - .05
    with m.at(DX0 - .004, Y0 + .056, .012, yaw=-.035):
        with m.at(-w / 2 - .01, 0, 0): D.panel_door(m, w, DH - .035, .040, (.56, .46, .33, 1), rows=((.10, .44),), cols_=1, stile=.12)
        # its upper light: wired glass in a bead, behind it the wall
        a, b, z0, z1 = -w - .01 + .15, -.01 - .15, 1.10, 1.86; m.bx(a, b, -.024, .024, z0, z1, (.34, .38, .38, 1), 0)
        for q in ((a - .02, a + .012, z0 - .02, z1 + .02), (b - .012, b + .02, z0 - .02, z1 + .02), (a, b, z0 - .02, z0 + .012), (a, b, z1 - .012, z1 + .02)): m.bx(q[0], q[1], -.030, .030, q[2], q[3], TRIM, .004)
        for k in range(1, 5): m.bx(a + k * (b - a) / 5 - .0025, a + k * (b - a) / 5 + .0025, .0235, .0265, z0, z1, (.52, .56, .56, 1), 0)
        for k in range(1, 6): m.bx(a, b, .0235, .0265, z0 + k * (z1 - z0) / 6 - .0025, z0 + k * (z1 - z0) / 6 + .0025, (.52, .56, .56, 1), 0)
        m.bx(-w + .03, -.05, .019, .024, .03, .26, STEEL, 0)                      # the kick plate
        D.knob(m, -w + .055, .020, 1.00, (0, 1)); D.knob(m, -w + .055, -.018, 1.00, (0, -1), r=.018)
        for z in (.24, 1.02, 1.84): D.hinge(m, .002, .016, z, BRASS, .10)
    m.lathe((-1.40, Y0 + .012, .075), [(.020, 0), (.020, .006), (.010, .012), (.010, .030), (.015, .034), (.015, .044)], BRASS, 12, axis='Y'); m.done()


def build_window():
    y0, y1, z0, z1 = WIN; cream = (.72, .70, .64, 1); m = Mass("Window_W")
    F = lambda m: west_frame(m, 0, .045, 1.65)                                      # its uprights as the painting has them, a degree or two off the plumb of the wall
    with F(m):
        for a, b, s in ((y0 + .004, y0 - .105, -1), (y1 - .004, y1 + .108, 1)): m.bx(a, b, -.030, .002, z0 - .02, z1 + .012, cream, .006); m.bx(a - s * .022, a, 0, .2, z0, z1, cream, 0); m.bx(b - s * .07, b, .2, .225, z0 - .05, z1 + .08, cream, .004)
        m.bx(y0 - .125, y1 + .096, -.040, .002, z1 + .002, z1 + .112, cream, .007); m.bx(y0 - .140, y1 + .104, -.056, .002, z1 + .100, z1 + .122, cream, .005); m.bx(y0, y1, 0, .2, z1 - .022, z1, cream, 0)
        m.bx(y0 - .120, y1 + .100, -.095, .10, z0 - .046, z0 - .004, cream, .008); m.bx(y0 - .095, y1 + .085, -.024, .002, .772, z0 - .046, cream, .005)
        m.bx(y0 - .09, y1 + .09, .10, .27, z0 - .055, z0 - .012, cream, .006); m.bx(y0 - .09, y1 + .09, .2, .235, z1, z1 + .10, cream, .004)
        a, b, zm = y0 + .022, y1 - .022, (z0 + z1) / 2; ym = 1.735
        for y, za, zb in ((.140, zm - .025, z1 - .02), (.092, z0 + .002, zm + .025)):    # two sashes, the lower one nearer, a bar down the middle of each
            for q in ((a, a + .055, za, zb), (b - .055, b, za, zb), (a, b, za, za + .058), (a, b, zb - .050, zb), (ym - .022, ym + .022, za, zb)): m.bx(q[0], q[1], y - .019, y + .019, q[2], q[3], cream, .004)
        m.bx(1.95, 2.06, .050, .076, zm + .020, zm + .034, BRASS, .003)
    m.done()
    m = Mass("Window_W_Glass")
    with F(m): m.bx(y0 + .05, y1 - .05, .114, .118, z0 + .03, z1 - .04, (.72, .80, .82, .16), 0)
    m.done()
    # the blind, let two thirds down, its slats open: pale, a little crooked where it was tugged
    m = Mass("Window_W_Blinds"); al = (.74, .73, .70, 1); a, b = y0 + .012, y1 - .055; zt, zb = 2.300, 1.352; n = 24
    with F(m):
        m.bx(a, b, .008, .062, zt, z1 - .022, al, .005)
        for i in range(n):
            z = zt - .034 - i * (zt - .034 - zb - .020) / (n - 1); m.bx(a, b, .014, .058, z - .0030, z + .0030, shade(al, .94 + .1 * (i % 2)), 0)
        m.bx(a, b, .010, .060, zb - .016, zb + .012, al, .005)
        for y in (a + .16, (a + b) / 2, b - .16):
            for d in (.012, .060): m.bx(y - .006, y + .006, d - .0015, d + .0015, zb, zt + .01, shade(al, .86), 0)
        m.cyl((1.735, .004, zt), (1.735, .002, 1.53), .004, WHITE, 6); m.lathe((1.735, .002, 1.50), [(.005, .036), (.011, .010), (.013, -.020), (.008, -.028)][::-1], WHITE, 10)
    m.done()


# ════════════════════════════════════════════════════════════════ the desk
LIST = ("WHAT I KNOW", None, "NEXCORP BOUGHT THE GALLATIN LOT IN MARCH.", "NEXCORP BOUGHT THE HENDERSON", "PROPERTY IN APRIL.", "NEXCORP IS BUILDING SOMETHING", "THEY HAVEN'T FILED COMPLETE", "PERMITS FOR.", "DIEGO WAS LOOKING INTO THE PERMITS.", "~DIEGO IS GONE.", "",
        "DIEGO LEFT. DIEGO LEFT ON HIS OWN.", "NOBODY MADE DIEGO LEAVE.", "(I DON'T KNOW THIS.", " I DON'T KNOW THIS YET.)")


def build_desk():
    P1.desk(Y1); build_pad(); P1.desk_things(Y1); P1.chair(); P1.basket()


def build_pad():
    """THE LEGAL PAD: the red-bound head, the margin, the rules, and the list in his block letters"""
    m = Mass("Legal_Pad"); y0 = (.93, .85, .44, 1)
    with m.at(.400, 4.300, DESK + .001, yaw=-.33):
        w, d = .216, .300; m.bx(-w / 2, w / 2, -d / 2, d / 2, 0, .003, (.52, .42, .30, 1), 0); m.bx(-w / 2 + .0005, w / 2 - .0005, -d / 2 + .001, d / 2, .003, .0125, shade(y0, .92), 0)
        z = .0145
        P = [[(-w / 2 + w * j / 8, d / 2 - d * i / 12, .0135 + .0045 * max(0, i / 12 - .82) * 5.5 * (j / 8) ** 2) for j in range(9)] for i in range(13)]; m.sheet(P, .0016, y0)       # the top sheet, one corner lifting
        m.bx(-w / 2 - .001, w / 2 + .001, d / 2 - .020, d / 2 + .0015, -.0005, .0165, (.44, .14, .11, 1), .001)
        for i in range(27): yy = d / 2 - .034 - i * .0088; D.mark(m, [(-w / 2 + .002, yy - .0004), (w / 2 - .004 - (.05 if i > 22 else 0), yy - .0004), (w / 2 - .004 - (.05 if i > 22 else 0), yy + .0004), (-w / 2 + .002, yy + .0004)], z + .0002, (.50, .62, .66, 1))
        for q in (-.0772, -.0750): D.mark(m, [(q, -d / 2 + .004), (q + .0007, -d / 2 + .004), (q + .0007, d / 2 - .021), (q, d / 2 - .021)], z + .0004, (.76, .30, .26, 1))
        row = 0; yy = d / 2 - .034
        for k, t in enumerate(LIST):
            if t is None: D.mark(m, [(-.071, yy + .0048), (.004, yy + .0052), (.004, yy + .0066), (-.071, yy + .0062)], z + .0008, (.12, .14, .32, 1)); yy -= .0088 * .55; continue
            if t: D.lettering(m, t.lstrip('~'), -.071, yy + .0010, z + .0008, h=.0085 if k == 0 else .0060, sw=.0016 if k == 0 else .00125, adv=1.0 if k == 0 else (.94 if len(t) > 36 else .98), seed=k + 1, strike=t.startswith('~'))
            yy -= .0088
    m.done()
    m = Mass("Pen")
    with m.at(.470, 4.215, DESK + .0185, yaw=1.05): m.cyl((-.066, 0, 0), (.052, 0, 0), .0048, (.12, .14, .34, 1), 10); m.cyl((-.066, 0, 0), (-.079, 0, 0), .0042, BRASS, 10, r1=.0010); m.cyl((.046, 0, 0), (.066, 0, 0), .0056, STEEL, 10, ch=.001); m.bx(.016, .062, -.0014, .0014, .0046, .0080, STEEL, 0)
    m.done()


# ════════════════════════════════════════════════════════════════ round the walls
def build_north_wall():
    P1.framed_night(Y1)


def build_west_wall():
    P1.cork_and_clipboard(X0, LEAN, lambda p: P1.side(p, X0, LEAN)[1:]); P1.strongbox()
    m = Mass("Filing")                                                            # two four-drawer cabinets with their backs to the wall
    with m.at(X0 + .085, 0, 0, yaw=PI / 2):
        D.file_cabinet(m, .475, -.31, open_=(1, .30), seed=1); D.file_cabinet(m, .945, -.31, seed=2, col=(.50, .49, .42, 1))
    m.done()
    m = Mass("Filing_Side")                                                       # held on the cabinet's side by magnets
    with m.at(0, 1.1755, 0, yaw=PI):
        for i, (x, z, w, h, c, t, l, b) in enumerate(((1.440, 1.235, .205, .270, PAPER, .03, 9, None), (1.700, 1.245, .215, .300, (.92, .84, .60, 1), -.04, 10, None), (1.480, .900, .230, .180, (.80, .86, .88, 1), -.05, 5, None), (1.720, .860, .180, .240, PAPER, .05, 7, (.30, .40, .52, 1)))): D.pinned(m, x, z, w, h, c, t, .020, 0, lines=l, pins=0, seed=60 + i, band=b); m.lathe((x, -.004, z - .014), [(.013, .002), (.013, -.005), (.010, -.007)], (DARK, (.62, .18, .14, 1))[i % 2], 12, axis='Y')
    m.done()
    build_coffee()


def build_coffee():
    """on the filing cabinets by the door: a tin, cups upside down on a towel, the sugar (the coffee maker stands on the steel table, where the painting has it)"""
    m = Mass("Coffee_Cups"); z = 1.320
    with m.at(X0 + .085, 0, z, yaw=PI / 2):
        # on the first cabinet: a tin, cups upside down on a towel, the sugar
        D.can(m, .400, -.180, 0, .068, .165, (.50, .52, .54, 1), (.26, .20, .40, 1)); m.soft((.470, -.420, .008), (.300, .230, .016), (.70, .66, .56, 1), .3, seg=18)
        for i, (a, b) in enumerate(((.385, -.370), (.475, -.365), (.560, -.375), (.430, -.460), (.520, -.465))): m.lathe((a, b, .016), [(.040, 0), (.042, .004), (.040, .060), (.036, .088), (.030, .092), (0, .090)], ((.86, .84, .78, 1), (.62, .24, .18, 1), (.86, .84, .78, 1), (.30, .38, .44, 1), (.86, .84, .78, 1))[i], 16); m.tube([(a + .039, b, .068), (a + .062, b, .064), (a + .066, b, .040), (a + .040, b, .024)], .0055, (.86, .84, .78, 1), 6)
        m.lathe((.590, -.170, 0), [(.036, 0), (.040, .006), (.040, .080), (.034, .094), (.036, .098), (.036, .112), (.026, .118)], (.86, .85, .80, 1), 16)
    m.done()


def build_east_wall():
    P1.cabinet(); P1.steel_table(X1 - .03); P1.steel_shelves(X1 - .03)
    m = Mass("Supplier_Case")                                                       # in the corner past the table, under the extinguisher
    D.carton(m, 2.130, .560, 0, .50, .44, .30, yaw=.03, label=PAPER); D.carton(m, 2.145, .565, .304, .46, .40, .28, (.66, .52, .34, 1), yaw=-.06, label=(.24, .38, .56, 1)); m.done()


OAK = D.OAK_L


def build_south_wall():
    m = Mass("Time_Clock")
    with m.at(0, Y0, 0, yaw=PI): D.time_clock(m, -.790, 1.480); m.tube([(-.790, -.030, 1.31), (-.790, -.018, 1.14), (-.700, -.018, 1.14)], .006, DARK, 6)
    m.done()
    m = Mass("Card_Rack")
    with m.at(0, Y0, 0, yaw=PI): D.card_rack(m, -1.110, 1.470); m.bx(-1.240, -.980, -.012, 0, 1.755, 1.800, (.36, .38, .37, 1), .003)
    m.done()
    m = Mass("Apron_Hanging")                                                      # aprons on their hooks by the door, one behind the other
    with m.at(0, Y0, 0, yaw=PI):
        m.bx(-1.830, -1.360, -.022, 0, 1.900, 1.980, TRIM, .005)
        for x in (-1.740, -1.590, -1.450): m.tube([(x, -.018, 1.940), (x, -.055, 1.930), (x, -.070, 1.950)], .0068, STEEL, 8)
        D.apron(m, -1.720, 1.935, y=-.014, col=(.84, .83, .78, 1), tie=(.76, .74, .68, 1), w=.50, h=.86, seed=2); D.apron(m, -1.500, 1.935, y=-.030, col=(.36, .24, .20, 1), tie=(.50, .38, .32, 1), w=.46, h=.82, seed=5)
    m.done()
    m = Mass("Hand_Truck")
    with m.at(.880, Y0 + .295, 0, yaw=PI): D.hand_truck(m, 0, 0, lean=.13)
    m.done()
    m = Mass("Wall_Wiring")                                                        # switches, outlets, the thermostat, a surface raceway up to the ceiling
    with m.at(0, Y0 + .006, 0, yaw=PI): D.screw_plate(m, -.585, 1.200); m.bx(-.594, -.576, -.012, 0, 1.258, top(Y0) - .02, WHITE, .003)
    with m.at(X1 - .006, 0, 0, yaw=-PI / 2): D.screw_plate(m, -.700, .340, kind='outlet'); m.rbox((-.420, -.016, 1.500), (.125, .030, .085), .010, (.86, .85, .80, 1), axis='Y', ch=.004); m.bx(-.455, -.400, -.033, -.030, 1.485, 1.520, (.44, .52, .46, 1), 0)
    m.done()
    m = Mass("Extinguisher"); x, y = 2.380, .820                                  # by the cases
    m.lathe((x, y, 1.10 - .02), [(.050, 0), (.058, .010), (.058, .300), (.050, .340), (.024, .372), (.022, .392)], (.66, .14, .11, 1), 18); m.bx(x - .030, x + .012, y - .016, y + .016, 1.460, 1.500, DARK, .004); m.bx(x - .115, x - .010, y - .011, y + .011, 1.500, 1.514, DARK, .003); m.bx(x - .105, x - .010, y - .011, y + .011, 1.470, 1.482, DARK, .003)
    m.tube([(x - .010, y - .030, 1.480), (x - .010, y - .085, 1.440), (x - .012, y - .090, 1.300), (x - .012, y - .076, 1.160)], .0105, DARK, 8); m.cyl((x - .012, y - .076, 1.180), (x - .012, y - .072, 1.090), .015, DARK, 10, r1=.021); m.bx(x - .064, x + .070, y - .062, y + .062, 1.215, 1.235, STEEL, .003); wrap = D.wrap(m, x, y, 1.20, .0605, .130, PAPER, PI, 2.0); m.done()


# ════════════════════════════════════════════════════════════════ the kitchen through the door
def build_kitchen():
    """the diner's kitchen in its own plan (build_pit_stop_interior): kx -5.4..5.4 runs away from the office door, ky 6.1 (the pass)
    to 10.9 (the cook line's wall); the office door is in its E wall at ky 7.4. Dim, before opening: one light on over the line."""
    f = (7.33, -5.5, 0, PI / 2); KW, KE, KS, KN, C = -5.4, 5.4, 6.1, 10.9, 3.0
    wall = (.84, .82, .75, 1); pan = (.62, .64, .66, 1)
    m = Mass("Kitchen_Shell")
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        m.bx(KW - .1, KE + .1, KS - .1, KN + .1, -.15, -.006, (.36, .24, .19, 1), 0)
        for nm, q in (("W", (KW - .1, KW, KS - .1, KN + .1)), ("N", (KW, KE + .1, KN, KN + .1))): m.bx(*q, 0, C, wall, 0)
        # the partition: the pass-through, the swing door
        for q in ((KW, -.55, 0, C), (1.95, 2.95, 0, C), (4.25, KE + .1, 0, C), (-.55, 1.95, 0, 1.10), (-.55, 1.95, 1.72, C), (2.95, 4.25, 2.15, C)): m.bx(q[0], q[1], KS - .1, KS, q[2], q[3], wall, 0)
        for q in ((-.61, 2.01, 1.06, 1.11), (-.61, 2.01, 1.71, 1.78)): m.bx(q[0], q[1], KS - .16, KS + .03, q[2], q[3], pan, .006)
        for x in (-.58, 1.98): m.bx(x - .035, x + .035, KS - .16, KS + .03, 1.06, 1.76, pan, .006)
        m.bx(KW, KE + .1, KS - .1, KN + .1, C, C + .1, (.86, .85, .80, 1), 0)
        for i in range(int((KE - KW) / .61) + 1): m.bx(KW + i * .61 - .013, KW + i * .61 + .013, KS, KN, C - .012, C + .002, (.92, .91, .87, 1), 0)
        for j in range(8): m.bx(KW, KE, KS + .26 + j * .61 - .013, KS + .26 + j * .61 + .013, C - .011, C + .002, (.92, .91, .87, 1), 0)
        for x, y in ((3.13, 7.30), (.08, 7.30), (-2.97, 7.30)):
            m.bx(x - .60, x + .60, y - .29, y + .29, C - .030, C - .004, (.98, .96, .88, 1), .006)
            for i in range(7): m.bx(x - .58, x + .58, y - .262 + i * .080, y - .230 + i * .080, C - .040, C - .028, (.92, .91, .85, 1), .003)
        # washable panels to 2 m with their joints and cap, a cove at the floor
        for a, b, fix, ax in ((KW, KE, KN, 'N'), (KW, -.62, KS, 'S'), (2.02, 2.88, KS, 'S'), (4.32, KE, KS, 'S'), (KS, KN, KW, 'W')):
            n = max(1, round((b - a) / 1.0))
            for i in range(n):
                u0, u1 = a + (b - a) * i / n + .004, a + (b - a) * (i + 1) / n - .004
                q = {'N': (u0, u1, fix - .010, fix), 'S': (u0, u1, fix, fix + .010), 'W': (fix, fix + .010, u0, u1)}[ax]; m.bx(*q, .11, 1.98, shade(FRP, .97 + .04 * (i % 2)), 0)
            q = {'N': (a, b, fix - .020, fix), 'S': (a, b, fix, fix + .020), 'W': (fix, fix + .020, a, b)}[ax]; m.bx(*q, 1.98, 2.02, (.48, .52, .46, 1), .003); m.bx(*q, 0, .11, shade(QUARRY, .8), .004)
    m.done()
    m = Mass("Kitchen_Floor")
    with m.at(f[0], f[1], f[2], yaw=f[3]): floor_tiles(m, KW, KE, KS, KN, 0, QUARRY, pitch=.25, grout=.014, seed=3, odd=.10, up=.006, bevel=.008)
    m.done()
    # ── through the pass: the dining room, dark still, the first light in its front windows ──
    m = Mass("Dining"); warm = (.86, .82, .73, 1); vinyl = (.58, .24, .20, 1); S0 = .1; S1 = KS - .1
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        m.bx(-5.6, 5.6, 0, S1, -.15, -.002, (.44, .42, .38, 1), 0); m.bx(-5.6, 5.6, 0, S1, C, C + .1, (.80, .78, .72, 1), 0); m.bx(-5.7, -5.5, 0, S1, 0, C, warm, 0); m.bx(5.5, 5.58, 0, S1, 0, C, warm, 0); m.bx(-5.6, 5.6, -.1, S0, 0, C, warm, 0)
        for i in range(16):
            for j in range(9): m.bx(-5.5 + i * .70 + .004, -5.5 + (i + 1) * .70 - .004, S0 + j * .65 + .004, min(S1, S0 + (j + 1) * .65) - .004, -.002, .004, ((.78, .75, .68, 1), (.46, .20, .17, 1))[(i + j) % 2], 0)
        for x in (-4.1, -1.9, 1.9, 4.1):                                          # the front windows, pale; blinds over their upper half
            m.bx(x - .95, x + .95, S0, S0 + .012, .95, 2.45, (.66, .72, .78, 1), 0); [m.bx(x - 1.0, x + 1.0, S0, S0 + .05, z - .03, z + .03, STEEL, .004) for z in (.93, 1.70, 2.47)]; [m.bx(x + q - .03, x + q + .03, S0, S0 + .05, .93, 2.47, STEEL, .004) for q in (-.98, 0, .98)]; [m.bx(x - .94, x + .94, S0 + .05, S0 + .08, 2.40 - k * .085, 2.415 - k * .085, warm, 0) for k in range(8)]
        m.bx(-.55, .55, S0, S0 + .02, 0, 2.35, (.60, .67, .74, 1), 0); [m.bx(q - .05, q + .05, S0, S0 + .07, 0, 2.40, STEEL, .005) for q in (-.55, 0, .55)]; m.bx(-.60, .60, S0, S0 + .07, 2.33, 2.43, STEEL, .005)
        for k, x in enumerate((-4.60, -2.30, 2.30, 4.60)):                         # booths under the windows
            for s in (-1, 1): m.rbox((x + s * .80, .78, .30), (.52, 1.20, .30), .06, vinyl, ch=.03); m.rbox((x + s * 1.02, .78, .78), (.14, 1.20, .70), .05, vinyl, ch=.03); m.bx(x + s * .80 - .22, x + s * .80 + .22, .22, 1.34, 0, .16, DARK, 0)
            m.bx(x - .40, x + .40, .16, 1.36, .735, .775, (.80, .76, .66, 1), .010); m.cyl((x, .76, .02), (x, .76, .735), .045, STEEL, 12); m.lathe((x - .22, .32, .775), [(.030, 0), (.034, .05), (.028, .10), (.016, .115), (0, .118)], (.84, .85, .84, 1), 10); m.bx(x - .10, x + .02, .26, .34, .775, .90, STEEL, .006)
        a, b = -2.6, 3.4                                                           # the counter with its stools, the back counter under the pass
        m.bx(a, b, 3.92, 4.34, 0, 1.00, (.56, .40, .28, 1), .008); m.bx(a - .06, b + .06, 3.76, 4.46, 1.00, 1.05, (.80, .76, .66, 1), .015); m.bx(a - .06, b + .06, 3.745, 3.762, .985, 1.055, STEEL, 0)
        for k in range(12): m.bx(a + .02 + k * .50, a + .48 + k * .50, 3.905, 3.921, .12, .94, (.64, .46, .32, 1), .006)
        for k in range(8):
            x = a + .42 + k * .74; m.lathe((x, 3.40, 0), [(.19, 0), (.19, .012), (.06, .040), (.036, .07), (.036, .68), (.10, .70)], STEEL, 16); m.lathe((x, 3.40, .70), [(.170, 0), (.185, .012), (.185, .050), (.170, .085), (.0, .100)], vinyl, 18)
            if k % 2: m.lathe((x + .30, 4.10, 1.05), [(.026, 0), (.030, .05), (.024, .09), (.014, .105), (0, .108)], (.84, .85, .84, 1), 10); m.bx(x + .36, x + .47, 4.06, 4.14, 1.05, 1.19, STEEL, .005); m.lathe((x + .20, 4.10, 1.05), [(.028, 0), (.028, .13), (.018, .16), (.012, .19)], (.68, .16, .12, 1), 10)
        m.bx(-2.6, 2.9, 5.42, 5.98, 0, .92, (.62, .64, .66, 1), .008); m.bx(-2.62, 2.92, 5.38, 5.99, .92, .955, STEEL, .006)
        for k in range(3): m.lathe((2.20 + .22 * k, 5.70, .955), [(.075, 0), (.085, .02), (.07, .13), (.04, .15), (.05, .165)], ((.28, .16, .10, 1), (.76, .80, .80, 1), (.28, .16, .10, 1))[k], 14)
        for k in range(10): m.lathe((-2.3 + .13 * (k % 5), 5.62 + .14 * (k // 5), .955), [(.030, 0), (.038, .13), (.033, .13), (.026, .012), (0, .010)], (.80, .84, .84, 1), 10)
        for x in (-1.6, .2, 2.0): m.cyl((x, 4.10, 2.35), (x, 4.10, C), .012, DARK, 8); m.lathe((x, 4.10, 2.08), [(.17, 0), (.165, .03), (.10, .15), (.035, .21), (.028, .28), (0, .285)], (.58, .20, .16, 1), 18); m.blob((x, 4.10, 2.10), .055, (1.0, .92, .72, 1), 0, 0, 5, 10)
    m.done()
    # ── the cook line ──
    m = Mass("Kitchen_Line"); dk = (.20, .20, .22, 1); ld = .85; ly = KN - .025 - ld / 2; F = ly - ld / 2
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        m.bx(-2.5, 3.0, KN - .030, KN - .010, .90, 2.05, pan, 0)
        for i in range(1, 6): m.bx(-2.5 + i * .92 - .004, -2.5 + i * .92 + .004, KN - .034, KN - .028, .90, 2.05, shade(pan, .8), 0)
        rx = -1.90                                                                 # the range, its oven, pots left on it
        m.bx(rx - .45, rx + .45, F, F + ld, .10, .90, pan, .010); m.bx(rx - .43, rx + .43, F + .02, F + .80, .90, .925, dk, .004)
        for i in range(3):
            for j in range(2):
                bx, by = rx - .27 + i * .27, ly - .20 + j * .37
                for a in range(4): m.bx(bx - .11 + a * .064, bx - .095 + a * .064, by - .15, by + .15, .925, .945, (.12, .12, .13, 1), 0)
        m.lathe((rx - .27, ly + .16, .945), [(.150, 0), (.160, .006), (.160, .290), (.168, .294), (.168, .304), (.150, .306), (.03, .318), (.03, .340)], STEEL, 22); [m.tube([(rx - .27 + s * .160, ly + .13, 1.17), (rx - .27 + s * .200, ly + .13, 1.17), (rx - .27 + s * .200, ly + .19, 1.17), (rx - .27 + s * .160, ly + .19, 1.17)], .008, STEEL, 7) for s in (-1, 1)]
        m.lathe((rx + .26, ly - .18, .945), [(.095, 0), (.110, .010), (.115, .110), (.120, .114), (.108, .114), (.100, .014), (0, .012)], STEEL_DK, 20); m.cyl((rx + .26, ly - .28, 1.040), (rx + .20, ly - .52, 1.075), .010, dk, 8)
        m.bx(rx - .38, rx + .38, F - .028, F, .20, .70, shade(pan, .92), .008); m.bx(rx - .24, rx + .24, F - .034, F - .026, .36, .58, dk, 0); m.cyl((rx - .32, F - .065, .655), (rx + .32, F - .065, .655), .013, STEEL, 10); [m.cyl((rx + s * .30, F - .02, .655), (rx + s * .30, F - .065, .655), .009, STEEL, 8) for s in (-1, 1)]
        for i in range(7): m.lathe((rx - .36 + i * .12, F, .81), [(.022, .002), (.022, -.006), (.018, -.026), (.012, -.030)], dk, 12, axis='Y')
        gx = -.50                                                                  # the flat-top on its cold base: Ben's station
        m.bx(gx - .90, gx + .90, F + .02, F + ld, .10, .58, pan, .010); m.bx(gx - .90, gx + .90, F, F + ld, .60, .94, shade(pan, .9), .010); m.bx(gx - .87, gx + .87, F + .07, F + ld - .05, .94, .975, dk, .006)
        for s in (-1, 1): m.bx(gx + s * .885 - .012, gx + s * .885 + .012, F + .06, F + ld - .03, .94, 1.14, pan, .004)
        m.bx(gx - .90, gx + .90, F + ld - .06, F + ld - .035, .94, 1.14, pan, .004)
        for s in (-1, 1): m.bx(gx + s * .45 - .42, gx + s * .45 + .42, F, F + .022, .14, .54, shade(pan, 1.08), .006); m.cyl((gx + s * .45 - .26, F - .036, .475), (gx + s * .45 + .26, F - .036, .475), .011, STEEL, 10); [m.cyl((gx + s * .45 + q * .24, F + .004, .475), (gx + s * .45 + q * .24, F - .036, .475), .008, STEEL, 8) for q in (-1, 1)]
        for i in range(6): m.lathe((gx - .75 + i * .30, F, .77), [(.026, .002), (.026, -.006), (.021, -.030), (.014, -.034)], dk, 12, axis='Y')
        m.bx(gx - .70, gx - .58, ly + .02, ly + .24, .980, 1.004, STEEL_DK, .004); m.cyl((gx - .64, ly + .02, .995), (gx - .64, ly - .24, 1.030), .011, OAK, 8); m.bx(gx + .30, gx + .385, ly - .10, ly + .02, .980, .984, STEEL, 0); m.cyl((gx + .342, ly - .10, .985), (gx + .350, ly - .34, 1.020), .010, dk, 8)      # the press; the spatula
        fx = .85                                                                   # the fryer, baskets hung up
        m.bx(fx - .40, fx + .40, F, F + ld, .10, .92, pan, .010); m.bx(fx - .36, fx + .36, F + ld - .10, F + ld, .92, 1.26, pan, .006)
        for s in (-1, 1):
            m.bx(fx + s * .19 - .165, fx + s * .19 + .165, F + .10, F + .62, .915, .925, (.34, .24, .10, 1), 0); x, y, z = fx + s * .19, F + .62, 1.04
            for q in ((x - .13, x + .13, y - .012, y + .012), (x - .13, x + .13, y + .118, y + .142), (x - .142, x - .118, y, y + .13), (x + .118, x + .142, y, y + .13)): m.bx(*q, z - .02, z + .14, (.40, .41, .43, 1), .003)
            m.bx(x - .13, x + .13, y, y + .13, z - .022, z - .010, (.40, .41, .43, 1), 0); m.cyl((x, y - .01, z + .13), (x, y - .26, z + .20), .011, dk, 8)
            m.bx(fx + s * .19 - .175, fx + s * .19 + .175, F - .018, F + .002, .16, .74, shade(pan, 1.08), .006); m.bx(fx + s * .05 - .010, fx + s * .05 + .010, F - .040, F - .018, .52, .68, STEEL, .003)
        lx = 2.10                                                                  # the cold counter: boards, a knife, tubs in the rail
        m.bx(lx - .80, lx + .80, F, F + ld, .10, .86, pan, .010); m.bx(lx - .81, lx + .81, F - .015, F + ld, .86, .895, shade(pan, 1.1), .006)
        for s in (-1, 1): m.bx(lx + s * .40 - .375, lx + s * .40 + .375, F - .018, F + .002, .15, .80, shade(pan, 1.08), .008); m.bx(lx + s * .08 - .012, lx + s * .08 + .012, F - .045, F - .018, .44, .66, STEEL, .004)
        m.bx(lx - .55, lx - .08, F + .10, F + .44, .895, .920, WHITE, .006); m.bx(lx - .42, lx - .20, F + .24, F + .27, .920, .928, STEEL, .002); m.bx(lx - .20, lx - .08, F + .243, F + .267, .920, .940, dk, .003)
        m.bx(lx - .10, lx + .78, F + ld - .30, F + ld - .02, .895, 1.01, pan, .006)
        for i in range(5): m.bx(lx - .07 + i * .168, lx + .08 + i * .168, F + ld - .27, F + ld - .05, 1.004, 1.018, ((.46, .62, .30, 1), (.76, .24, .18, 1), (.88, .84, .72, 1), (.80, .62, .24, 1), (.60, .66, .40, 1))[i], .003)
        for x in (rx - .40, rx + .40, gx - .84, gx + .84, fx - .35, fx + .35, lx - .74, lx + .74): m.cyl((x, F + .08, 0), (x, F + .08, .10), .022, STEEL_DK, 8)
        # the hood over it, its filters, the ticket rail, the shelf of pans
        m.prism([(KN - 1.10, 2.06), (KN - 1.10, 2.20), (KN - .72, 2.62), (KN - .01, 2.62), (KN - .01, 2.06)], -2.55, 3.05, shade(pan, 1.04), 'X'); m.bx(-2.56, 3.06, KN - 1.12, KN - 1.09, 2.02, 2.12, pan, .006); m.bx(-.10, .60, KN - .75, KN - .15, 2.62, C, STEEL_DK, 0)
        for i in range(11):
            with m.at(-2.30 + i * .505, KN - .42, 2.055, roll=.0): m.bx(-.235, .235, -.24, .24, -.020, .004, (.42, .43, .44, 1), .003); [m.bx(-.225, .225, -.21 + k * .070, -.18 + k * .070, -.028, -.018, (.30, .31, .32, 1), 0) for k in range(7)]
        for x in (-1.5, .3, 2.1): m.lathe((x, KN - .86, 2.06), [(.0, -.060), (.050, -.056), (.066, -.030), (.066, 0)], (1.0, .92, .72, 1), 14)
        m.bx(-1.30, 1.20, KN - 1.150, KN - 1.118, 1.955, 2.000, STEEL_DK, .004)
        for x, t in ((-.92, .02), (-.30, -.03), (.44, .04)):
            with m.at(x, KN - 1.156, 1.965, pitch=t): m.bx(-.045, .045, -.003, .003, -.150, 0, (.94, .92, .84, 1), 0)
    m.done()
    # ── the island, the pass counter, what stands on them ──
    m = Mass("Kitchen_Island"); ix, iy = .65, 8.30
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        m.bx(ix - 1.25, ix + 1.25, iy - .38, iy + .38, .900, .945, pan, .010); m.bx(ix - 1.18, ix + 1.18, iy - .32, iy + .32, .235, .262, shade(pan, .9), .005)
        for sx in (-1, 0, 1):
            for sy in (-1, 1): m.cyl((ix + sx * 1.18, iy + sy * .32, .02), (ix + sx * 1.18, iy + sy * .32, .90), .021, STEEL, 12); m.lathe((ix + sx * 1.18, iy + sy * .32, 0), [(.030, 0), (.026, .030)], dk, 10)
        for s in (0, 1): [m.lathe((ix + .84 + s * .29, iy + .12, .945 + k * .012), [(.070, 0), (.125, .010), (.130, .014), (.120, .016), (.068, .006)], WHITE, 22) for k in range(8 - 2 * s)]
        for i, c in enumerate(((.74, .14, .10, 1), (.86, .68, .16, 1), WHITE)): m.lathe((ix - .96 + i * .085, iy + .24, .945), [(.030, 0), (.033, .004), (.033, .130), (.026, .150), (.010, .158), (.005, .195)], c, 14)
        m.bx(ix - .58, ix - .12, iy - .22, iy + .10, .945, .965, WHITE, .005); m.lathe((ix + .30, iy + .22, .945 + .048), [(.020, -.22), (.048, -.215), (.048, .215), (.020, .22)], (.80, .82, .82, 1), 16, axis='X'); D.can(m, ix + .32, iy - .16, .945, .078, .176, label=(.62, .16, .12, 1), turn=-PI / 2)
        m.lathe((ix + .60, iy - .10, .945), [(.075, 0), (.110, .010), (.160, .105), (.166, .110), (.152, .110), (.100, .018), (0, .014)], STEEL, 24)
        for i, (w, h, c) in enumerate(((.44, .20, CARD), (.40, .24, (.62, .58, .50, 1)), (.46, .17, CARD))): D.carton(m, ix - .82 + i * .72, iy, .262, w, .50, h, c, yaw=.05 * (i - 1), label=PAPER if i == 1 else None)
        py = KS + .03                                                             # the pass: a counter under the opening, plates, the lamp over it
        m.bx(-.60, 2.00, py, py + .66, .10, .87, pan, .010); m.bx(-.62, 2.02, py - .01, py + .69, .87, .905, shade(pan, 1.1), .008)
        for i in range(4): m.bx(-.55 + i * .645, .055 + i * .645, py + .655, py + .672, .16, .82, shade(pan, 1.08), .008); m.bx(-.08 + i * .645, -.055 + i * .645, py + .672, py + .700, .60, .78, STEEL, .004)
        for i in range(3): m.lathe((.10 + i * .34, py + .36, .905), [(.070, 0), (.130, .012), (.135, .016), (.124, .018), (.068, .006)], WHITE, 22); [m.lathe((.10 + i * .34, py + .36, .911 + .012 * k), [(.070, 0), (.130, .012), (.135, .016), (.124, .018), (.068, .006)], WHITE, 22) for k in range(1, 5 - i)]
        m.lathe((1.62, py + .30, .905), [(.040, 0), (.048, .006), (.046, .024), (.020, .044), (.006, .048), (.006, .058)], BRASS, 18); m.bx(-.50, 1.90, KS + .04, KS + .26, 1.86, 1.95, STEEL_DK, .008); m.bx(-.45, 1.85, KS + .07, KS + .23, 1.850, 1.862, (1.0, .56, .30, 1), 0)
        for x in (-.40, 1.80): m.bx(x - .016, x + .016, KS + .13, KS + .17, 1.95, C, STEEL_DK, 0)
        # the swing door into the dining room, its round light and kick plate
        m.bx(2.97, 4.23, KS - .075, KS - .030, .012, 2.13, (.52, .42, .30, 1), .005); m.bx(3.06, 4.14, KS - .032, KS - .022, .06, .42, STEEL, .002); m.lathe((3.60, KS - .032, 1.55), [(.0, .004), (.150, .004), (.150, .014), (.185, .014), (.190, .002)][::-1], STEEL, 26, axis='Y'); m.bx(4.02, 4.10, KS - .032, KS - .020, .95, 1.25, STEEL, .003)
        for s, x in ((-1, 2.95), (1, 4.25)): m.bx(x - (.02 if s > 0 else .06), x + (.06 if s > 0 else .02), KS - .11, KS + .022, 0, 2.19, STEEL_DK, .005)
        m.bx(2.89, 4.31, KS - .11, KS + .022, 2.13, 2.21, STEEL_DK, .005)
    m.done()
    # ── the far end: the walk-in, crates, the wire shelves; the bucket by the door ──
    m = Mass("Kitchen_Far")
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        x1 = -3.70; m.bx(KW + .01, x1, 6.20, 8.70, .02, 2.55, (.66, .68, .70, 1), .008)
        for y in (6.62, 7.62, 8.16): m.bx(x1 - .002, x1 + .010, y - .010, y + .010, .06, 2.52, (.50, .52, .54, 1), 0)
        m.bx(x1, x1 + .070, 6.68, 7.56, .06, 2.08, (.74, .76, .78, 1), .014); m.bx(x1 + .062, x1 + .078, 6.76, 7.48, .10, .52, STEEL, .003); m.bx(x1 + .07, x1 + .13, 7.38, 7.50, 1.00, 1.14, STEEL_DK, .010); m.cyl((x1 + .125, 7.30, 1.06), (x1 + .125, 7.52, 1.09), .016, dk, 10, ch=.004)
        for z in (.46, 1.72): m.bx(x1 + .06, x1 + .09, 6.62, 6.82, z - .035, z + .035, STEEL_DK, .006)
        m.lathe((x1, 8.02, 1.72), [(.062, .002), (.066, .012), (.060, .022), (0, .020)], WHITE, 20, axis='X'); m.bx(x1, x1 + .012, 7.78, 8.02, 1.26, 1.58, PAPER, .002)
        for i, (w, z) in enumerate(((.9, 2.55), (.5, 2.55))): m.bx(KW + .25, KW + .25 + 1.1, 6.6 + i * 1.0, 6.6 + i * 1.0 + w * .9, z, z + (.36, .24)[i], (STEEL_DK, CARD)[i], .010)
        for k, (cx, cy, cz, c) in enumerate(((-3.38, 6.32, 0, (.68, .26, .18, 1)), (-3.38, 6.32, .285, (.28, .38, .58, 1)), (-2.98, 6.33, 0, (.66, .66, .62, 1)))): crate(m, cx, cy, cz, c)
        sx, y0, y1 = KW + .27, 8.95, 10.80                                          # wire shelves in the corner, sacks and cans
        for x in (sx - .22, sx + .22):
            for y in (y0, y1): m.cyl((x, y, 0), (x, y, 1.95), .016, STEEL, 10)
        for zi, z in enumerate((.22, .74, 1.26, 1.78)):
            for x in (sx - .22, sx - .07, sx + .07, sx + .22): m.bx(x - .010, x + .010, y0, y1, z - .020, z, STEEL, 0)
            for k in range(7): y = y0 + (y1 - y0) * k / 6; m.bx(sx - .22, sx + .22, y - .007, y + .007, z - .014, z - .002, STEEL, 0)
            for k in range(4):
                y = y0 + .24 + k * .46
                if zi == 0: m.soft((sx, y, z + .115), (.40, .42, .23), (.84, .80, .70, 1), .32, .3, seg=18)
                elif (zi + k) % 3 == 0: D.carton(m, sx, y, z, .36, .38, .28, yaw=PI / 2, hand=False)
                else: [D.can(m, sx - .10 + .18 * a, y - .09 + .18 * b, z, .078, .176, label=((.62, .16, .12, 1), (.80, .60, .16, 1), (.22, .40, .26, 1))[(k + zi) % 3], turn=0, far=True) for a in (0, 1) for b in (0, 1)]
        rx, ry = -3.05, KN - .36                                                    # the rack of sheet pans at the end of the line
        for x in (rx - .26, rx + .26):
            for y in (ry - .31, ry + .31): m.bx(x - .014, x + .014, y - .014, y + .014, .08, 1.78, STEEL, 0); m.lathe((x, y, 0), [(.034, .004), (.034, .062), (.012, .080)], dk, 10)
            for z in (.10, 1.76): m.bx(x - .012, x + .012, ry - .31, ry + .31, z - .012, z + .012, STEEL, 0)
        for y in (ry - .31, ry + .31): m.bx(rx - .26, rx + .26, y - .012, y + .012, 1.748, 1.772, STEEL, 0)
        for k in range(9):
            z = .24 + k * .165; [m.bx(x - .020, x + .020, ry - .31, ry + .31, z - .016, z - .008, STEEL, 0) for x in (rx - .245, rx + .245)]
            m.loft([[(rx + u, ry + v, z + q) for u, v in rring(a, b, .02, 2)] for a, b, q in ((.42, .60, -.008), (.45, .64, .016), (.455, .645, .016), (.42, .60, -.002))], shade(STEEL, .92 + .1 * (k % 2)))
            if k % 3 == 1: m.soft((rx, ry, z + .024), (.36, .52, .050), (.78, .60, .36, 1), .35, seg=16)
    m.done()
    # ── by the office door: the dish pit against that wall, a bin, a mat before the line ──
    m = Mass("Kitchen_Near")
    with m.at(f[0], f[1], f[2], yaw=f[3]):
        a, b = 8.34, 10.06; m.bx(KE - .70, KE, a, b, .855, .885, pan, .006); m.bx(KE - .025, KE, a, b, .885, 1.32, pan, .003); m.bx(KE - .70, KE - .682, a, b, .885, .925, pan, .003)
        for y in (a + .04, b - .04): [m.cyl((x, y, 0), (x, y, .86), .020, STEEL, 10) for x in (KE - .64, KE - .06)]
        for y in (8.78, 9.24, 9.70): m.rbox((KE - .37, y, .745), (.50, .42, .22), .04, shade(pan, .85), ch=.010); m.bx(KE - .59, KE - .15, y - .18, y + .18, .8855, .8875, (.34, .37, .39, 1), 0); m.tube([(KE - .05, y, .88), (KE - .05, y, 1.12), (KE - .10, y, 1.20), (KE - .26, y, 1.20), (KE - .30, y, 1.14)], .013, STEEL, 9)
        m.bx(KE - .40, KE, a, b, 1.72, 1.745, pan, .004); [m.prism([(KE, 1.72), (KE - .36, 1.72), (KE - .03, 1.48), (KE, 1.48)], y - .012, y + .012, STEEL_DK, 'Y') for y in (a + .2, b - .2)]
        for i, y in enumerate((8.66, 9.20, 9.74)): crate(m, KE - .21, y, 1.745, (.30, .40, .56, 1), .36, .48, .13)
        m.lathe((4.55, 9.05 + .2, 0), [(.180, 0), (.190, .01), (.235, .62), (.250, .63), (.250, .68), (.230, .70), (.20, .705), (0, .72)], (.34, .38, .34, 1), 22)
        m.loft([[(x, y, z) for x, y in ((-2.2 + k, 9.05 + k), (2.6 - k, 9.05 + k), (2.6 - k, 9.86 - k), (-2.2 + k, 9.86 - k))] for z, k in ((.001, 0), (.008, 0), (.020, .035))], (.15, .15, .16, 1))
        for i in range(26): m.bx(-2.12 + i * .18, -2.02 + i * .18, 9.10, 9.81, .019, .026, (.18, .18, .19, 1), .003)
        for i, (x, c) in enumerate(((4.62, (.84, .83, .78, 1)), (4.90, (.36, .24, .20, 1)))):
            m.bx(x - .05, x + .05, KS, KS + .020, 1.70, 1.78, TRIM, .004); m.tube([(x, KS + .018, 1.74), (x, KS + .060, 1.735), (x, KS + .070, 1.755)], .007, STEEL, 8)
            with m.at(x, KS, 0, yaw=PI): D.apron(m, 0, 1.735, y=-.014, col=c, w=.44, h=.84, seed=i + 7)
        m.bx(5.06, 5.30, KS, KS + .10, 1.30, 1.62, WHITE, .010); m.bx(5.09, 5.27, KS + .098, KS + .104, 1.33, 1.42, (.70, .74, .74, 1), 0)
    m.done()


def crate(m, x, y, z, col, w=.33, d=.33, h=.28):
    """a plastic milk crate: corner posts, three rails a side with the light showing between, a gridded floor"""
    for sx in (-1, 1):
        for sy in (-1, 1): m.bx(x + sx * w / 2 - (.022 if sx > 0 else 0), x + sx * w / 2 + (.022 if sx < 0 else 0), y + sy * d / 2 - (.022 if sy > 0 else 0), y + sy * d / 2 + (.022 if sy < 0 else 0), z, z + h, col, .003)
    for q0, q1 in ((0, .05), (h * .42, h * .42 + .035), (h - .045, h)):
        for s in (-1, 1): m.bx(x - w / 2 + .01, x + w / 2 - .01, y + s * (d / 2 - .008) - .008, y + s * (d / 2 - .008) + .008, z + q0, z + q1, col, .002); m.bx(x + s * (w / 2 - .008) - .008, x + s * (w / 2 - .008) + .008, y - d / 2 + .01, y + d / 2 - .01, z + q0, z + q1, col, .002)
    for s in (-1, 0, 1): m.bx(x + s * w * .25 - .011, x + s * w * .25 + .011, y - d / 2 + .004, y - d / 2 + .013, z, z + h, col, 0); m.bx(x + s * w * .25 - .011, x + s * w * .25 + .011, y + d / 2 - .013, y + d / 2 - .004, z, z + h, col, 0)
    m.bx(x - w / 2 + .01, x + w / 2 - .01, y - d / 2 + .01, y + d / 2 - .01, z + .004, z + .012, shade(col, .8), 0)


# ════════════════════════════════════════════════════════════════ the lot behind the diner, through the window
def build_back_lot():
    G = -.15; asph = (.33, .33, .35, 1); conc = (.62, .60, .56, 1); stucco = (.80, .77, .70, 1)
    m = Mass("Lot_Ground")
    m.bx(-14.9, -3.3, -26, 30, G - .20, G, asph, 0); m.bx(-15.4, -14.9, -26, 30, G - .20, G + .13, conc, .02)
    for k in range(22): m.bx(-3.30, -2.10, -.10 + k * 1.22 + .008, 1.12 + k * 1.22 - .008, G - .2, G + .02, shade(conc, .96 + .05 * (k % 3) / 2), .008)
    m.bx(-3.44, -3.30, -.1, 27, G - .2, G + .02, shade(conc, .9), .01)
    m.bx(-100, -15.4, -100, 100, G - .5, G - .02, (.40, .46, .30, 1), 0); m.bx(-15.4, 60, 30, 100, G - .5, G - .02, (.40, .46, .30, 1), 0)
    white = (.80, .79, .74, 1)                                                     # the staff's stalls, nose to the building; patches and a drain
    for y in (-3.55, -.65, 2.25, 5.15, 8.05): m.bx(-12.9, -7.9, y - .05, y + .05, G, G + .006, white, 0)
    for y in (-2.10, .80, 3.70, 6.60): m.prism([(-.09, 0), (.09, 0), (.06, .13), (-.06, .13)], y - .85, y + .85, conc, 'Y', c=(-7.62, 0, G))
    for (x, y, r, sd) in ((-6.0, 3.4, .9, 1), (-9.6, 5.9, 1.1, 2), (-5.2, 7.5, .7, 3)):
        rnd = random.Random(sd); P = [(x + r * rnd.uniform(.75, 1.15) * math.cos(a * PI / 5), y + r * .7 * rnd.uniform(.75, 1.15) * math.sin(a * PI / 5)) for a in range(10)]; m.prism(P, G - .02, G + .016, shade(asph, .78), 'Z')
    m.bx(-5.35, -4.75, 1.55, 2.15, G - .02, G + .010, DARK, 0); [m.bx(-5.32 + k * .075, -5.28 + k * .075, 1.58, 2.12, G + .008, G + .018, (.45, .46, .47, 1), 0) for k in range(8)]
    m.done()
    # the corner of the kitchen block standing out past the office: its end wall, coping, meters, a lamp, a downpipe
    m = Mass("Lot_Block"); x0, x1, y1 = -3.77, -2.1, .02
    m.bx(x0, x1, -.10, y1, G - .2, 3.85, stucco, 0); m.bx(x0, x1 + .02, -11.2, -.10, 3.12, 3.85, stucco, 0); m.bx(x0, x0 + .09, -11.2, -.10, G - .2, 3.12, stucco, 0); m.bx(x0 - .06, x1 + .08, -11.3, y1 + .06, 3.85, 3.97, (.44, .43, .42, 1), .015); m.bx(x0 - .012, x1, y1, y1 + .012, G, .55, shade(stucco, .72), 0)
    for z in (1.35, 2.15, 2.95): m.bx(x0, x1, y1, y1 + .008, z, z + .020, shade(stucco, .84), 0)
    m.bx(-3.30, -2.95, y1, y1 + .15, 1.15, 1.75, (.52, .54, .54, 1), .015); m.lathe((-3.12, y1 + .15, 1.55), [(.10, 0), (.10, .05), (.07, .085), (0, .09)], (.74, .77, .77, 1), 18, axis='Y'); m.cyl((-3.12, y1 + .07, 1.75), (-3.12, y1 + .07, 3.4), .030, STEEL_DK, 10); m.cyl((-3.12, y1 + .07, G), (-3.12, y1 + .07, 1.15), .030, STEEL_DK, 10)
    m.cyl((-2.55, y1 + .06, G + .12), (-2.55, y1 + .06, 3.8), .045, shade(stucco, .9), 12); [m.bx(-2.62, -2.48, y1, y1 + .11, z, z + .04, shade(stucco, .8), .004) for z in (.6, 1.9, 3.1)]; m.tube([(-2.55, y1 + .06, G + .16), (-2.55, y1 + .10, G + .09), (-2.55, y1 + .34, G + .06)], .045, shade(stucco, .9), 12)
    m.bx(-3.55, -3.25, y1, y1 + .12, 2.45, 2.64, STEEL_DK, .015); m.bx(-3.52, -3.28, y1 + .02, y1 + .135, 2.42, 2.46, (1.0, .90, .66, 1), 0); m.done()
    # dumpster in its block enclosure, the grease bin on its pallet, crates
    m = Mass("Lot_Dumpster"); x, y = -6.70, -6.40; block = (.64, .62, .57, 1); green = (.24, .38, .28, 1)
    with m.at(x, y, G, yaw=PI / 2):                                                # its long side along the building
        wallrun(m, -1.55, 1.55, .86, 1.06, 1.85, block); 
        for s in (-1, 1):
            for r in range(9): [m.bx(s * 1.45 - .10, s * 1.45 + .10, -.86 + c * .43 - (.215 if r % 2 else 0) + .005, -.44 + c * .43 - (.215 if r % 2 else 0) - .005, r * .205 + .004, r * .205 + .200, shade(block, .92 + .1 * ((r * 3 + c * 5) % 4) / 3), .010) for c in range(4)]
        m.bx(-1.60, 1.60, .82, 1.10, 1.85, 1.92, conc, .015)
        m.prism([(-.58, .16), (.56, .16), (.62, 1.36), (-.30, 1.36), (-.66, .98)], -.96, .96, green, 'X')
        for u in (-.80, -.40, 0, .40, .80): m.prism([(-.60, .18), (-.64, .18), (-.72, .98), (-.34, 1.40), (-.30, 1.36), (-.66, .98)], u - .035, u + .035, shade(green, .85), 'X')
        m.bx(-1.00, 1.00, -.70, -.62, .92, 1.02, shade(green, .85), .010); [m.bx(s * .95, s * 1.10, -.30, .30, .55, .78, shade(green, .8), .010) for s in (-1, 1)]
        for s in (-1, 1): m.prism([(.62, 1.37), (.60, 1.43), (-.30, 1.43), (-.70, 1.02), (-.68, .97), (-.28, 1.37)], s * .48 - .455, s * .48 + .455, (.16, .16, .17, 1), 'X')
        for sx in (-1, 1): [m.cyl((sx * .80 - .03, sy, .08), (sx * .80 + .03, sy, .08), .08, DARK, 12, ch=.01) for sy in (-.45, .45)]
        m.rbox((2.35, .25, .62), (.72, .72, 1.00), .06, (.30, .28, .24, 1), ch=.03); m.bx(1.97, 2.73, -.13, .63, 1.12, 1.19, (.20, .19, .17, 1), .015)
        for k in range(5): m.bx(1.80, 2.92, -.28 + k * .245, -.14 + k * .245, .095, .115, OAK, .004)
        for q in (1.84, 2.32, 2.80): m.bx(q - .045, q + .045, -.26, .84, 0, .095, OAK, .004)
    m.done()
    pickup("Lot_Truck", (-10.90, 9.75, G), 0.0, col=(.40, .44, .40, 1.0))        # Ben's truck, the only one in yet
    # the pole at the lot's edge: crossarms, the can, the lamp, wires away both ways
    m = Mass("Lot_Pole"); x, y = -13.9, 1.35; wood = (.40, .33, .27, 1)
    m.cyl((x, y, G - .2), (x + .03, y, 9.4), .165, wood, 14, r1=.120)
    for z in (8.9, 8.1): m.bx(x - .07, x + .07, y - 1.20, y + 1.20, z, z + .13, wood, .01); [m.lathe((x, y + q, z + .13), [(.030, 0), (.060, .03), (.045, .08), (.060, .11), (.03, .16)], (.60, .52, .46, 1), 10) for q in (-1.05, -.50, .50, 1.05)]
    m.lathe((x + .42, y, 6.70), [(.24, 0), (.27, .03), (.27, .82), (.29, .85), (.24, .93), (.06, .96)], (.56, .58, .57, 1), 18); m.bx(x + .12, x + .24, y - .06, y + .06, 6.85, 7.5, STEEL_DK, .01); [m.lathe((x + .42 + q, y, 7.62), [(.025, 0), (.055, .04), (.035, .09), (.05, .14), (.02, .22)], (.60, .52, .46, 1), 10) for q in (-.12, .12)]
    m.tube([(x + .10, y, 6.05), (x + .9, y, 6.35), (x + 1.7, y, 6.42)], .040, STEEL_DK, 8); m.rbox((x + 1.95, y, 6.38), (.62, .24, .12), .05, STEEL_DK, ch=.02); m.bx(x + 1.75, x + 2.15, y - .08, y + .08, 6.30, 6.325, (1.0, .88, .62, 1), 0)
    for q in (-1.05, 1.05):
        for y1 in (-46, 48): m.tube([(x + (.6 if y1 > 0 else -.6) * t, y + q + (y1 - y - q) * t, 9.12 - 1.5 * 4 * t * (1 - t) * .6) for t in (0, .12, .25, .38, .5, .65, .8, 1)], .030, DARK, 5)
    m.done()
    make_board_fence("Lot_Fence", (-15.15, -26, ), (-15.15, 30), h=1.95, z0=G + .10, seed=4, detail=1, col=(.52, .48, .40, 1.0), rails='R')
    # over the fence: the backs of two rows of shops, trees between, roofs, the woods
    shop("Shop_0", -29.0, -11.5, 9.5, 21.0, 4.6, (.70, .58, .47, 1), 1); shop("Shop_1", -30.5, 15.5, 10.5, 19.0, 5.4, (.76, .73, .66, 1), 2); shop("Shop_2", -31.0, 40.0, 11.0, 22.0, 4.8, (.64, .56, .50, 1), 5)
    for i, (x, y, h) in enumerate(((-19.2, -.6, 6.6), (-18.8, 11.9, 5.3), (-20.4, -22.0, 8.2), (-19.8, 17.6, 4.4), (-19.4, 30.0, 7.4))): make_live_oak("Lot_Tree_%d" % i, x, y, h, z0=G - .05, seed=i + 3, detail=1 if i < 2 else .5)
    make_roofs_far("Far_Roofs", [(-50, -30, "+X", False), (-49, -13, "+X", True), (-52, 4, "+X", False), (-50, 21, "+X", True), (-52, 38, "+X", False), (-47, 56, "+X", False), (-66, -4, "+X", True), (-66, 14, "+X", False), (-30, 66, "-Y", True), (-12, 70, "-Y", False), (6, 72, "-Y", True)], z0=G, seed=6)
    make_treeline_far("Far_Trees", (-78, -78), (-78, 82), 10.0, z0=G, seed=2, fine=0); make_treeline_far("Far_Trees_N", (-78, 86), (34, 86), 10.0, z0=G, seed=3, fine=0)


def wallrun(m, x0, x1, y0, y1, h, col):
    """a block wall along x, courses broken over each other"""
    m.bx(x0 + .01, x1 - .01, y0 + .008, y1 - .008, 0, h, shade(col, .74), 0)
    for r in range(int(h / .205)):
        o = -.20 if r % 2 else 0; n = int((x1 - x0) / .40) + 2
        for i in range(n):
            a, b = max(x0, x0 + o + i * .40), min(x1, x0 + o + (i + 1) * .40)
            if b - a > .06: m.bx(a + .005, b - .005, y0, y1, r * .205 + .004, r * .205 + .200, shade(col, .92 + .1 * ((r * 3 + i * 5) % 4) / 3), .008)


def shop(name, x, y, d, w, h, col, seed):
    """the back of a row of small shops: a parapet, steel doors under hoods, high barred windows, downpipes, coolers on the roof"""
    m = Mass(name); G = -.17; f = x + d / 2; rnd = random.Random(seed); a, b = y - w / 2, y + w / 2; n = max(2, int(w / 6))
    m.bx(x - d / 2, f, a, b, G - .2, h, col, 0); m.bx(x - d / 2 - .1, f + .10, a - .1, b + .1, h, h + .16, (.50, .49, .46, 1), .03); m.bx(f, f + .05, a, b, G, .50, shade(col, .72), 0); m.bx(f, f + .06, a, b, h - .62, h - .48, shade(col, 1.12), .01)
    for i in range(n):
        u0 = a + w * i / n; W = w / n; m.bx(f, f + .09, u0 - .15, u0 + .15, G, h - .1, shade(col, .92), .01); q = u0 + W * (.30 if i % 2 else .66)
        m.bx(f - .02, f + .05, q - .62, q + .62, G, 2.32, shade(col, .55), .01); m.bx(f, f + .075, q - .50, q + .50, G + .02, 2.22, ((.42, .46, .46, 1), (.52, .40, .32, 1), (.36, .42, .50, 1))[(i + seed) % 3], .01); m.lathe((f + .075, q + .38, 1.05), [(.045, 0), (.045, .05), (.03, .07)], STEEL, 10, axis='X'); m.prism([(0, 2.46), (.75, 2.40), (.75, 2.46), (0, 2.60)], q - .85, q + .85, (.44, .43, .42, 1), 'Y', c=(f, 0, 0))
        r = u0 + W * (.74 if i % 2 else .22)
        for z0, z1, y0, y1 in ((1.85, 2.80, r - .75, r + .75),): m.bx(f, f + .08, y0 - .09, y1 + .09, z0 - .09, z1 + .09, WHITE, .01); m.bx(f + .06, f + .085, y0, y1, z0, z1, (.24, .28, .32, 1), 0); [m.bx(f + .08, f + .115, y0 + k * .30 - .018, y0 + k * .30 + .018, z0, z1, STEEL_DK, 0) for k in range(1, 5)]
        m.cyl((f + .09, u0 + W * .48, G), (f + .09, u0 + W * .48, h - .3), .06, shade(col, .86), 10); m.bx(f + .01, f + .2, u0 + W * .43, u0 + W * .53, h - .42, h - .16, shade(col, .86), .01)
        X = x - .5 + rnd.uniform(-1.5, 1.5); Y = u0 + W * .5; k = rnd.uniform(.9, 1.3); m.bx(X - k, X + k, Y - .8, Y + .8, h + .16, h + 1.15, (.62, .63, .62, 1), .03); m.lathe((X, Y, h + 1.15), [(.55, 0), (.58, .10), (.50, .12), (0, .06)], (.40, .41, .42, 1), 16); [m.bx(X + k, X + k + .02, Y - .7, Y + .7, h + .32 + j * .14, h + .39 + j * .14, (.44, .45, .45, 1), 0) for j in range(5)]
        if i % 2 == 0: m.bx(f + .10, f + 1.0, r - .45, r + .45, G, G + .95, (.56, .58, .56, 1), .04); [m.bx(f + 1.0, f + 1.02, r - .38, r + .38, G + .15 + j * .13, G + .21 + j * .13, (.40, .41, .41, 1), 0) for j in range(6)]
        if i % 2 == 1: m.bx(f + .5, f + 1.9, r - 1.0, r + 1.0, G + .1, G + 1.25, (.26, .34, .48, 1), .05); m.bx(f + .45, f + 1.95, r - 1.05, r + 1.05, G + 1.25, G + 1.34, DARK, .03)
    m.done()


def main():
    clear_scene()
    build_shell()
    build_desk()
    build_north_wall()
    build_west_wall()
    build_east_wall()
    build_south_wall()
    build_kitchen()
    build_back_lot()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/pit_stop_office.glb"))
    print(f"\n[build_pit_stop_office] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
