"""Vol 5 · the Roberts' house: kitchen, front hall, living room, dining room, the back hall and everything outside. The second deep build
(2027-01-01), after the one that replaced the box-built set of 2026-08 to 2026-12.

Used by vol5_ch6_lovers (the preset roberts_kitchen), vol5_ch20_judgement (roberts_kitchen_ch20) and vol5_ch21_world (roberts_kitchen_world).
What the text says of the place: "Their small house, nestled precariously on the edge of what was left of Graustark"; "Cobbled together from
salvaged lumber, secondhand furniture"; "The faucet had been at it since 1973, give or take"; "some unidentifiable bird just outside the window,
probably plotting the demise of Mackenzie's newly sprouted tomato seedlings"; "a chipped mug that declared World's Okayest Weaver"; "rich in
reclaimed driftwood sculptures and thriving sourdough starter"; "a tapestry that hung now in the back hallway, depicting nothing recognizable";
"sitting at the loom in the spare room"; "The radio on the windowsill"; "a stray piece of Philip's driftwood from the windowsill"; "the
stubbornly latched back door"; "walked back down the steps, across the gravel drive, to a station wagon idling at the curb"; "The morning light
through the screen door making a soft grid on the worn pine floor"; "the small table by the door - the table where they kept the keys and the
unopened mail and the bowl of pinecones"; "the gaping void down the road"; "the cedar one he had hung in 2018"; "Philip's shed".

The kitchen, the living room and the dining room stand where Andy's ten paintings of 2027-01-01 put them (they were painted on the box-built set):
the ten were measured against each other, one room was solved from all of them, and walls, beams, cupboards and furniture were built to that.
Blender metres, y north, z 0 the floor; the ground is at -.46. x -5.4..5.4, y .1..7.1, ceiling 2.72; sink at (-2, 6.7), the long island on the
middle line, the front hall between two partitions, living room west, dining room east. What no painting shows is new: the front hall, a back
hall with its stair and the latched back door (ch 21 has a bedroom upstairs), the porch, the garden, and a street of Graustark round it all,
down to the barricade where the road stops at the sinkhole. The book says a worn pine floor; the paintings have clay tiles, so clay tiles it is.
Parts tagged __roberts_kitchen / __roberts_kitchen_ch20 show in that preset only. The plan drops from the paint what people pick up or what drives
away: the Polaroid, its envelope, the wrench, the toolbox, the Weaver mug, the casserole, the driftwood, the station wagon.
No lettering but the mug's own words, which are the book's. Plan: v5_roberts_kitchen.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (_BT, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp
from _props import deep_backrooms as B, deep_den as D, deep_gallatin as G, deep_graustark as K, deep_in as I, deep_out as O, deep_plants as P, deep_textile as T, deep_wreck as W, deep_old_rooms as R
from _props.deep_desert import noise, smooth

XW, XE, YS, YN, CEIL = -5.4, 5.4, .10, 7.10, 2.72
Z = -.60                                                  # the street; the yard lies .14 over it
PW, PE = (-1.36, -1.24), (1.24, 1.36)                     # the two partitions of the front hall
CREAM, PLASTER, TERRA = (.80, .74, .59, 1), (.78, .70, .54, 1), (.60, .34, .22, 1)
WHITE = (.84, .81, .72, 1)
WOOD, WOODD, PINE, BUTCHER = (.44, .31, .20, 1), (.32, .22, .14, 1), (.52, .36, .22, 1), (.52, .35, .21, 1)
ENAMEL, RUST, BRONZE, IRON = (.86, .84, .77, 1), (.44, .24, .13, 1), (.30, .22, .14, 1), (.13, .13, .135, 1)
CERAMIC, PAPER = R.CERAMIC, R.PAPER
HALL = (3.50, 4.40, 0., 2.10)                              # the doorway to the back hall, in the north wall past the refrigerator
SINKW, EASTW = (-2.65, -1.35, 1.64, 2.46), (2.90, 4.26, 1.00, 2.20)
LIVW, DINW, FRONT = (-5.03, -3.5, 1.20, 2.34), (2.70, 4.20, .86, 2.07), (-.49, .49, 0., 2.06)


# ── shell ──────────────────────────────────────────────────────────
def neg(h): return (-h[1], -h[0], h[2], h[3])


def quad(h): a, b, c, d = h; c = c - .01 if c == 0 else c; return [(a, c), (b, c), (b, d), (a, d)]


def shell():
    """old plaster over boards: the walls, the two partitions, the beams that hang in the openings, square clay tiles underfoot"""
    LIGHT = (-.49, .49, 2.16, 2.46)                       # the light over the front door
    H = {'N': [SINKW, HALL], 'S': [neg(LIVW), neg(DINW), FRONT, LIGHT], 'W': [], 'E': [neg(EASTW)]}
    for k, at, a, b in (('N', YN, XW, XE), ('S', YS, -XE, -XW), ('W', XW, YS, YN), ('E', XE, -YN, -YS)):
        s = Shape(f"Wall_{k}", 40)
        with W.on_wall(s, k, at): e = .2 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.35, CEIL + .1, .2, PLASTER, [quad(h) for h in H[k]])
        s.emit()
    s = Shape("Partitions", 40)
    for (a, b), y1 in ((PW, 3.58), (PE, 1.98)): s.box(((a + b) / 2, (YS + y1) / 2, CEIL / 2), (b - a, y1 - YS, CEIL + .1), PLASTER, ch=.004)
    s.emit()
    # rough posts at the ends of the partitions; the two boxed beams that hang from the ceiling in front of them
    s = Shape("Partition_Posts", 40)
    for k, x in ((-1, PW[0]), (1, PW[1])): s.box((x + k * .013, 3.445, CEIL / 2), (.027, .270, CEIL), WOOD, ch=.005)
    s.box(((PE[0] + PE[1]) / 2, 1.92, 1.08), (.29, .17, 2.16), WOOD, ch=.008); s.emit()
    s = Shape("Foyer_Header", 40); s.box((.04, 2.50, (2.30 + CEIL) / 2), (2.52, .15, CEIL - 2.30), CREAM, ch=.006); s.box((.05, 2.50, 2.235), (2.54, .18, .15), WOOD, ch=.010)
    s.emit(); s = Shape("Living_Header", 40); x1 = -3.05; R.beam(s, (XW, 3.40, (2.12 + CEIL) / 2), (x1, 3.40, (2.12 + CEIL) / 2), .15, CEIL - 2.12, WOOD, seed=9, knots=0)
    [s.box((x, 3.40, 2.42), (.05, .162, .61), IRON, ch=.003) for x in (x1 - .30, XW + .5)]; s.emit()
    b = Shape("Batten_Lamp", 40); EN = (.80, .79, .73, 1)   # a shop light on two chains under the beam
    b.prism([(-.055, 0), (.055, 0), (.045, .06), (-.045, .06)], 2.26, EN, 'x', (.05, 2.555, 2.03)); b.rod((-1.04, 2.555, 2.018), (1.14, 2.555, 2.018), .018, (.93, .92, .84, 1), 12); [b.box((.05 + k * 1.115, 2.555, 2.022), (.04, .07, .05), EN, ch=.004) for k in (-1, 1)]; [b.rod((.05 + k * .8, 2.555, 2.08), (.05 + k * .8, 2.555, 2.17), .005, IRON, 5) for k in (-1, 1)]; b.emit()
    f = Shape("Floor", 40); g = random.Random(3); x = XW - .1
    for i in range(-11, 11):
        for j in range(-1, 15):
            x0, x1, y0, y1 = max(XW - .05, i * .5), min(XE + .05, i * .5 + .5), max(YS - .05, j * .5), min(YN + .05, j * .5 + .5)
            if x1 - x0 > .03 and y1 - y0 > .03: f.box(((x0 + x1) / 2, (y0 + y1) / 2, -.018 + g.uniform(-.0012, .0008)), (x1 - x0 - .012, y1 - y0 - .012, .036), shade(TERRA, g.uniform(.86, 1.14)), ch=.0035)
    f.box((0, (YS + YN) / 2, -.014), (10.9, 7.1, .02), (.62, .54, .42, 1), ch=0); f.box((0, (YS + YN) / 2, -.13), (11.2, 7.4, .18), WOODD, ch=0); f.emit()
    c = Shape("Ceiling", 40); c.box((0, (YS + YN) / 2, CEIL + .08), (11.2, 7.4, .16), (.74, .67, .53, 1), ch=0); c.emit()
    # crown, picture rail, skirting, and the dining room's panelling to the height of its window sill
    s = Shape("Mouldings", 40); WH = (.80, .75, .62, 1); BR = (.42, .30, .20, 1)
    def run_(k, at, a, b, sk=(), cream=False, crown=True):
        with W.on_wall(s, k, at):
            if crown: s.prism([(0, CEIL), (-.085, CEIL), (-.085, CEIL - .018), (-.030, CEIL - .075), (0, CEIL - .085)], b - a, WH, 'x', ((a + b) / 2, 0, 0)); s.box(((a + b) / 2, -.016, CEIL - .128), (b - a, .032, .052), BR, ch=.006)
            for p, q in R.free(a, b, sk): s.box(((p + q) / 2, -.011, .078), (q - p, .022, .156), WH if cream else BR, ch=.004); s.box(((p + q) / 2, -.014, .162), (q - p, .028, .016), shade(WH if cream else BR, 1.06), ch=.004)
    run_('N', YN, XW, XE, [(-2.90, 1.62), (HALL[0] - .1, HALL[1] + .1)]); run_('W', XW, YS, YN); run_('E', XE, -YN, -4.60); run_('E', XE, -4.60, -YS, cream=True)
    run_('S', YS, -PE[0], -PW[1], [(-.6, .6)], True); run_('S', YS, -PW[0], -XW); run_('S', YS, -XE, -PE[1], cream=True)
    run_('W', PW[1], YS, 3.30); run_('E', PW[0], -3.30, -YS); run_('E', PE[0], -1.82, -YS, cream=True); run_('W', PE[1], YS, 1.82, cream=True); s.emit()
    s = Shape("Dining_Boards", 40)
    with W.on_wall(s, 'E', XE):
        R.boards(s, -4.60, -YS, .17, .95, [(-EASTW[1] - .1, -EASTW[0] + .1, .93, 2.)], WH, h=.105, seed=7, upright=True, odd=.02, chips=0, t=.008, gap=.003, butt=99., vary=.02)
        for a, b in R.free(-4.60, -YS, [(-EASTW[1] - .11, -EASTW[0] + .11)]): s.box(((a + b) / 2, -.017, .965), (b - a, .034, .040), WH, ch=.008)
    with W.on_wall(s, 'S', YS):
        R.boards(s, -XE, -PE[1], .17, .95, [(-DINW[1] - .1, -DINW[0] + .1, .74, 2.)], WH, h=.105, seed=9, upright=True, odd=.02, chips=0, t=.008, gap=.003, butt=99., vary=.02)
        for a, b in R.free(-XE, -PE[1], [(-DINW[1] - .11, -DINW[0] + .11)]): s.box(((a + b) / 2, -.017, .965), (b - a, .034, .040), WH, ch=.008)
    with W.on_wall(s, 'W', PE[1]): R.boards(s, YS, 1.82, .17, .95, [], WH, h=.105, seed=11, upright=True, odd=.02, chips=0, t=.008, gap=.003, butt=99., vary=.02); s.box((.96, -.017, .965), (1.72, .034, .040), WH, ch=.008)
    s.emit()
    l = Shape("Ceiling_Dome", 40)                          # an enamelled drum close under the ceiling
    for x, y in ((-.24, 4.14),): l.lathe([(0, -.195), (.03, -.19), (.03, -.175), (.155, -.165), (.165, -.155), (.165, -.045), (.150, -.035), (.150, 0), (0, 0)], [IRON, IRON, EN, EN, EN, EN, IRON, IRON, IRON], 28, 'z', (x, y, CEIL))
    l.lathe([(0, -.045), (.05, -.043), (.065, -.030), (.07, 0), (0, 0)], EN, 18, 'z', (.95, 2.70, CEIL)); l.emit()


def windows():
    w, g = Shape("Window_Sashes", 40), Shape("Window_Sashes_Glass", 40); c = (.80, .77, .67, 1)
    for k, at, h, sill in (('N', YN, SINKW, None), ('S', YS, neg(LIVW), .10), ('S', YS, neg(DINW), .10)):
        with W.on_wall(w, k, at), W.on_wall(g, k, at): R.sash(w, g, *h, 0., .20, c, (3, 1), (3, 1)); R.casing(w, *h, c, y=0., sill=sill, seed=int(at * 7 + h[0]), w=.15, head=.16)
    with W.on_wall(w, 'N', YN): w.box((-2.0, -.05, 1.615), (1.66, .17, .05), c, ch=.008); w.box((-2.0, -.012, 1.57), (1.60, .022, .07), c, ch=.004)
    with W.on_wall(w, 'E', XE), W.on_wall(g, 'E', XE):      # one wide pane looking at the field
        h = neg(EASTW); R.frame(w, *h, .03, .20, .045, c); R.casing(w, *h, c, y=0., w=.15, head=.16, seed=3); g.box(((h[0] + h[1]) / 2, .12, (h[2] + h[3]) / 2), (h[1] - h[0] - .07, .005, h[3] - h[2] - .07), R.GLASS, ch=0)
    with W.on_wall(w, 'S', YS), W.on_wall(g, 'S', YS): R.frame(w, -.49, .49, 2.16, 2.46, .0, .20, .03, c); R.casing(w, -.49, .49, 2.16, 2.46, c, w=.09, y=0., head=.09, seed=8); g.box((0, .10, 2.31), (.93, .005, .25), R.GLASS, ch=0); [w.box((u, .10, 2.31), (.02, .03, .25), c, ch=.003) for u in (-.155, .155)]
    w.emit(); g.emit()
    s = Shape("E_Sill", 40); s.box((5.31, 3.58, .985), (.28, 1.86, .045), (.66, .56, .42, 1), ch=.010); s.box((5.385, 3.58, .93), (.03, 1.74, .075), c, ch=.005); s.emit()


def doors():
    c = (.80, .77, .67, 1); s, g = Shape("Door_Casings", 40), Shape("Door_Glass", 40)
    with W.on_wall(s, 'S', YS): R.frame(s, *FRONT, -.0, .20, .03, c, foot=False); R.casing(s, *FRONT, c, y=0., head=.06, seed=4); s.box((0, .10, .008), (.96, .24, .028), shade(WOOD, 1.1), ch=.006)
    with W.on_wall(s, 'N', YN): R.frame(s, *HALL, 0., .20, .03, c, foot=False); R.casing(s, *HALL, c, y=0., seed=6)
    s.emit()
    d = Shape("Front_Door", 40)                            # open wide, resting against the bench
    with d.at((.455, .10, .012), 62), g.at((.455, .10, .012), 62): R.panel_door(d, .915, 2.02, (.36, .44, .42, 1), g=g, glazed=(.60, .92), rows=((.10, .28), (.35, .55)), seed=3, chips=16)
    d.emit(); g.emit()
    # the screen door, hung outside on its own frame; the mesh is drawn open enough to throw a grid
    s, m = Shape("ScreenDoor", 40), Shape("ScreenDoor_Mesh", 40); y = -.115; c = (.62, .55, .42, 1)
    for x in (-.50, .50): s.box((x, y + .01, 1.03), (.07, .055, 2.10), c, ch=.005)
    s.box((0, y + .01, 2.10), (1.07, .055, .08), c, ch=.005)
    for x in (-.40, .40): s.box((x, y, 1.03), (.10, .032, 2.0), shade(c, 1.1), ch=.005)
    for z, h in ((.13, .20), (.92, .10), (1.98, .10)): s.box((0, y, z), (.70, .032, h), shade(c, 1.1), ch=.005)
    s.bar((-.35, y, .25), (.35, y, .86), .05, .028, shade(c, 1.05), up=(0, 1, 0)); s.bar((-.35, y, .86), (.35, y, .25), .05, .026, shade(c, 1.05), up=(0, 1, 0))
    for a, b in ((.23, .87), (.97, 1.93)):
        [m.box((-.35 + .70 * i / 14, y + .002, (a + b) / 2), (.005, .004, b - a), (.24, .25, .25, 1), ch=0) for i in range(1, 14)]; n = int((b - a) / .05); [m.box((0, y + .002, lerp(a, b, i / n)), (.70, .004, .005), (.24, .25, .25, 1), ch=0) for i in range(1, n)]
    s.tube([(.37, y - .016, .93), (.37, y - .05, .95), (.37, y - .05, 1.07), (.37, y - .016, 1.09)], .008, IRON, 7); s.tube([(-.43, y + .02, 1.2), (-.38, y + .05, 1.2), (-.20, y + .03, 1.2)], .006, R.STEEL, 6); s.emit(); m.emit()


# ── kitchen: the run ───────────────────────────────────────────────
CT, CY = .96, 6.38                                        # counter top, the fronts of the bases
def top(s, x0, x1, hole=None, seed=0):
    """a worktop of planks glued on edge, oiled and scarred"""
    g = random.Random(seed); y = CY - .03
    while y < YN - .03:
        w = g.uniform(.075, .12); w = min(w, YN - .004 - y); cs = [hole[:2]] if hole and y + w > hole[2] and y < hole[3] else []
        for a, b in R.free(x0, x1, cs): s.box(((a + b) / 2, y + w / 2, CT - .024 + g.uniform(0, .0012)), (b - a, w - .001, .048), shade(BUTCHER, g.uniform(.86, 1.12)), ch=.0035)
        y += w


def run():
    s = Shape("Counter_Top", 40); top(s, -2.94, -.385, (-2.42, -1.58, 6.2, 6.94), 2); top(s, .425, 1.66, None, 5); s.emit()
    b = Shape("Base_Cabinets", 40); c = CREAM; d = shade(c, .82); yc, dp = (CY + YN) / 2 + .003, YN - CY - .006
    for x0, x1 in ((-2.90, -.40), (.44, 1.64)):
        b.box(((x0 + x1) / 2, yc + .04, .05), (x1 - x0 - .03, dp - .08, .10), shade(WOODD, .7), ch=0); b.box(((x0 + x1) / 2, yc, .115), (x1 - x0, dp, .03), c, ch=.003)
        for x in (x0 + .012, x1 - .012): b.box((x, yc, .46), (.024, dp, .90), c, ch=.004)
        b.box(((x0 + x1) / 2, YN - .01, .50), (x1 - x0, .02, .80), d, ch=0)
    b.box((-2.655, yc, .50), (.47, dp - .004, .79), d, ch=0); b.box((-1.33, yc, .50), (.53, dp - .004, .79), d, ch=0); b.box((-.735, yc, .50), (.64, dp - .004, .79), d, ch=0); b.box((1.04, yc, .50), (1.16, dp - .004, .79), d, ch=0)
    R.drawers(b, -2.88, -2.43, .74, .90, CY, c); R.cupboard_door(b, -2.88, -2.27, .13, .72, c, CY, 1, seed=1, chips=0); R.cupboard_door(b, -2.25, -1.74, .13, .72, c, CY, -1, seed=5, chips=0)
    b.box((-2.0, CY + .012, .735), (.90, .024, .03), c, ch=.003)
    with b.at((-1.700, CY - .004, 0), -93): R.cupboard_door(b, 0., .44, .09, .86, c, 0., 1, seed=6, chips=0)
    b.box((-1.335, CY - .009, .82), (.50, .020, .16), c, ch=.005); R.cupboard_door(b, -1.59, -1.08, .13, .72, c, CY, 1, seed=2, chips=0)
    R.drawers(b, -1.05, -.42, .74, .90, CY, c); R.cupboard_door(b, -1.05, -.42, .13, .72, c, CY, -1, seed=3, chips=0)
    R.drawers(b, .46, 1.04, .74, .90, CY, c); R.drawers(b, 1.04, 1.62, .74, .90, CY, c); R.cupboard_door(b, .46, 1.04, .13, .72, c, CY, 1, seed=3, chips=0); R.cupboard_door(b, 1.04, 1.62, .13, .72, c, CY, -1, seed=4, chips=0); b.emit()
    u = Shape("Wall_Cabinets", 40); yf = 6.68; yc = (yf + YN) / 2
    for x0, x1 in ((-1.22, -.38), (.42, 1.60)):
        u.box(((x0 + x1) / 2, yc, 1.955), (x1 - x0, YN - yf - .004, .75), c, ch=.005); u.box(((x0 + x1) / 2, yc - .012, 2.345), (x1 - x0 + .05, YN - yf + .02, .03), c, ch=.006); m = (x0 + x1) / 2
        R.cupboard_door(u, x0 + .01, m, 1.60, 2.31, c, yf, 1, seed=7, chips=0); R.cupboard_door(u, m, x1 - .01, 1.60, 2.31, c, yf, -1, seed=8, chips=0)
    u.emit()
    t = Shape("Backsplash", 40); TW = (.85, .83, .75, 1); x = -2.90
    while x < 1.66:
        for i in range(5): t.box((x + .0595, YN - .008, CT + .0605 + .1195 * i), (.1165, .016, .1165), TW, ch=.003)
        x += .1195
    t.box((-.62, YN - .004, 1.26), (4.56, .008, .60), (.66, .62, .52, 1), ch=0); t.emit()
    p = Shape("Sink_Pipes", 40); PV, CP = (.78, .78, .75, 1), (.62, .36, .22, 1)
    p.tube([(-2.0, 6.66, .72), (-2.0, 6.66, .44), (-1.98, 6.68, .36), (-1.92, 6.74, .345), (-1.87, 6.80, .38), (-1.86, 6.82, .46), (-1.86, 6.90, .50), (-1.86, 7.05, .50)], .022, PV, 10)
    for x in (-2.10, -1.90): p.tube([(x, 7.02, .14), (x, 7.02, .40), (x, 7.00, .60), (x, 6.99, .92)], .008, CP, 7)
    p.emit()


def sink():
    s = Shape("Sink_Basin", 40); E = ENAMEL; x0, x1, y0, y1 = -2.415, -1.585, 6.345, 6.935; zt, zf = CT + .006, .775; t = .024
    # one deep enamelled box with a wide apron; rust where the tap has dripped since 1973
    ring = lambda a, b, c, d, z, r=.05: [(x, y, z) for x, y in _rr(a, b, c, d, r)]
    s.loft([ring(x0, x1, y0, y1, .742), ring(x0 - .0, x1, y0, y1, zt - .01), ring(x0 + .004, x1 - .004, y0 + .004, y1 - .004, zt), ring(x0 + t, x1 - t, y0 + t, y1 - .10, zt), ring(x0 + t + .008, x1 - t - .008, y0 + t + .008, y1 - .108, zt - .02), ring(x0 + t + .03, x1 - t - .03, y0 + t + .03, y1 - .13, zf + .02, .09), ring(x0 + .14, x1 - .14, y0 + .12, y1 - .20, zf + .008, .10)], E, caps=False)
    s.add([(x, y, zf + .008) for x, y in _rr(x0 + .14, x1 - .14, y0 + .12, y1 - .20, .10)], [list(range(24))], E, closed=False); s.add([(x, y, .742) for x, y in _rr(x0, x1, y0, y1, .05)], [list(range(24))[::-1]], E, closed=False)
    s.lathe([(.046, 0), (.046, .003), (.036, .003), (.030, -.004), (0, -.004)], R.STEEL, 20, 'z', (-2., 6.63, zf + .010)); [s.box((-2. + .012 * i, 6.63, zf + .0085), (.004, .05, .003), IRON, ch=0) for i in (-1, 0, 1)]
    s.emit()
    # the bridge tap: two risers, a bar, a tall bent neck that turns down over the bowl, white cross handles
    f = Shape("Sink_Faucet", 40); y = 6.885; c = BRONZE
    for k in (-1, 1):
        x = -2. + k * .10; f.lathe([(.030, 0), (.030, .008), (.020, .014), (.016, .03), (.016, .085), (.021, .09), (.021, .125), (.015, .13), (.012, .155), (0, .157)], c, 16, 'z', (x, y, zt)); f.rod((x, y, zt + .145), (x, y - .0, zt + .16), .010, c, 8)
        for a in (.4, 1.97): f.rod((x - .030 * math.cos(a), y - .030 * math.sin(a), zt + .165), (x + .030 * math.cos(a), y + .030 * math.sin(a), zt + .165), .0062, CERAMIC, 8)
        f.lump((x, y, zt + .168), .012, CERAMIC, noise=0, n=8, m=5)
    f.tube([(-2.10, y, zt + .108), (-1.90, y, zt + .108)], .013, c, 10); f.lathe([(.022, -.03), (.024, 0), (.018, .03), (.014, .05)], c, 14, 'z', (-2., y, zt + .11))
    f.tube([(-2., y, zt + .12), (-2., y, zt + .27), (-2., y - .015, zt + .325), (-2., y - .055, zt + .365), (-2., y - .105, zt + .370), (-2., y - .155, zt + .345), (-2., y - .180, zt + .300), (-2., y - .185, zt + .255)], [.0125] * 6 + [.012, .013], c, 12); f.lathe([(.013, 0), (.017, -.004), (.017, -.022), (.011, -.024), (0, -.022)][::-1], shade(c, 1.2), 14, 'z', (-2., y - .185, zt + .255))
    f.lathe([(0, 0), (.0035, .004), (.0045, .009), (.002, .018), (0, .024)], (.84, .88, .88, 1), 10, 'z', (-2., y - .185, zt + .205)); f.box((-2.04, y - .005, zt + .02), (.03, .012, .03), (.78, .76, .68, 1), ch=.002) ; f.tube([(-2.012, y, zt + .14 + .003 * i) for i in range(3)], .016, (.82, .80, .74, 1), 10); f.emit()
    w = Shape("Sink_Standing_Water", 40); w.add([(-2. + .22 * math.cos(a) * (1 + .1 * math.sin(3 * a)), 6.61 + .14 * math.sin(a), zf + .0155) for a in [6.2832 * i / 20 for i in range(20)]], [list(range(20))], (.60, .68, .70, 1), closed=False); w.emit()
    # the wrench: a long adjustable one, laid on the worktop left of the bowl
    w = Shape("Wrench__roberts_kitchen", 40)
    with w.at((-2.66, 6.62, CT + .009), 66): wrench(w)
    w.emit()
    d = Shape("Sink_Towel", 40); PL = lambda p, q: D.plaid(p, q, (.80, .74, .62, 1), (.52, .36, .32, 1), (.56, .24, .20, 1)); yy = y0
    d.cloth(lambda a, b: (-2.02 + .30 * a + .010 * math.sin(b * 7), (yy - .010 - .006 * math.sin(a * 12 + b * 2) if b < .72 else yy + (b - .72) * .40), (.50 + (zt + .006 - .50) * b / .72 if b < .72 else zt + .008)), 16, 24, .004, (.80, .74, .62, 1), PL); d.emit()


def _rr(x0, x1, y0, y1, r, n=6):
    o = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): o += [(cx + r * math.cos(math.radians(a0 + 90 * i / (n - 1))), cy + r * math.sin(math.radians(a0 + 90 * i / (n - 1)))) for i in range(n)]
    return o


def wrench(w, k=1.):
    c = (.44, .44, .43, 1); w.prism([(-.15 * k, -.011), (.055 * k, -.016), (.055 * k, .016), (-.15 * k, .011)], .012, c, 'z'); w.prism([(-.142 * k, -.005), (.03 * k, -.008), (.03 * k, .008), (-.142 * k, .005)], .0155, shade(c, .7), 'z')
    w.prism([(.045, -.022), (.085, -.030), (.122, -.022), (.128, -.006), (.092, -.006), (.084, .006), (.094, .018), (.128, .018), (.122, .032), (.085, .034), (.045, .022)], .017, shade(c, 1.15), 'z'); w.lathe([(.008, -.012), (.008, .012)], shade(c, .8), 12, 'y', (.068, .0, .0)); w.lathe([(.006, -.010), (.012, -.010), (.012, .010), (.006, .010)], c, 14, 'z', (-.150 * k, 0, 0), loop=True)


def stove():
    s = Shape("Stove_Body", 40); c = ENAMEL; y = 6.42; K_ = (.16, .16, .165, 1)
    with s.at((.02, -.05, .035)):
        s.box((0, 6.77, .49), (.79, .66, .80), c, ch=.018); s.box((0, 6.77, .05), (.70, .58, .10), K_, ch=0)
        for k in (-1, 1): s.lathe([(0, 0), (.026, 0), (.020, .05), (.026, .09), (0, .09)], R.STEEL, 10, 'z', (k * .34, 6.50, 0))
        s.box((0, y + .006, .50), (.70, .04, .46), shade(c, 1.03), ch=.015); s.box((0, y - .014, .55), (.36, .012, .20), K_, ch=.004); R.frame(s, -.20, .20, .435, .665, y - .024, y - .010, .022, R.STEEL)
        for k in (-1, 1): s.tube([(k * .27, y - .012, .735), (k * .27, y - .055, .735)], .009, R.STEEL, 8)
        s.tube([(-.31, y - .055, .735), (.31, y - .055, .735)], .012, R.STEEL, 10); s.box((0, y + .006, .175), (.70, .04, .15), shade(c, .99), ch=.012); s.tube([(-.09, y - .015, .19), (-.09, y - .04, .19), (.09, y - .04, .19), (.09, y - .015, .19)], .008, R.STEEL, 8)
        s.box((0, y + .004, .83), (.78, .05, .11), shade(c, 1.02), ch=.012)
        for i in range(5): x = -.30 + .15 * i; s.lathe([(0, -.044), (.018, -.042), (.021, -.020), (.027, -.016), (.027, 0), (0, 0)], K_ if i != 2 else (.64, .16, .12, 1), 16, 'y', (x, y - .020, .83)); s.box((x, y - .066, .838), (.005, .006, .022), CERAMIC, ch=0)
        s.box((0, 6.77, .905), (.80, .67, .034), shade(c, 1.0), ch=.012); s.box((0, 6.78, .9235), (.70, .55, .006), K_, ch=0)
        for bx in (-.19, .19):
            for by in (6.62, 6.93):
                s.lathe([(0, 0), (.045, 0), (.050, .010), (.032, .016), (.030, .024), (0, .026)], (.28, .28, .28, 1), 18, 'z', (bx, by, .926))
                for i in range(4): a = math.pi / 2 * i + .785; s.bar((bx + .03 * math.cos(a), by + .03 * math.sin(a), .962), (bx + .125 * math.cos(a), by + .125 * math.sin(a), .962), .010, .014, K_); s.box((bx + .125 * math.cos(a), by + .125 * math.sin(a), .946), (.012, .012, .036), K_, ch=0)
                s.tube([(bx + .125 * math.cos(a), by + .125 * math.sin(a), .962) for a in [6.2832 * i / 16 for i in range(16)]], .006, K_, 6, loop=True)
        s.box((0, 6.77, -.02), (.70, .58, .06), K_, ch=0)
    s.emit()
    h = Shape("Hood_Body", 40); c = CREAM; x0, x1 = -.37, .41; Q = lambda a, b0, z: [(x0 - a, b0, z), (x1 + a, b0, z), (x1 + a, YN - .003, z), (x0 - a, YN - .003, z)]
    h.loft([Q(.045, 6.50, 1.60), Q(.045, 6.50, 1.665), Q(.03, 6.52, 1.68), Q(0, 6.72, 1.86), Q(0, 6.72, CEIL - .10), Q(.03, 6.68, CEIL - .08), Q(.035, 6.675, CEIL)], c); h.box((.02, 6.79, 1.598), (.60, .40, .006), (.42, .41, .38, 1), ch=0); h.emit()
    d = Shape("Dishtowel", 40); PL = lambda p, q: D.plaid(p, q, (.82, .76, .64, 1), (.54, .34, .30, 1), (.60, .24, .18, 1)); yy = y - .105             # clean an hour ago, over the oven's rail
    d.cloth(lambda a, b: (-.06 + (a - .5) * (.22 + .02 * math.sin(b * 5)), yy + (-.018 - .010 * math.sin(a * 11 + b * 2) if b < .62 else .016 if b > .70 else -.018 + (b - .62) * .42), (.38 + .405 * b / .62 if b < .62 else .787 if b < .70 else .780 - (b - .70) * .62)), 16, 26, .0035, WHITE, PL); d.emit()


def kettle(s, x, y, z, yaw=0., c=(.24, .36, .40, 1)):
    with s.at((x, y, z), yaw):
        s.lathe([(0, 0), (.088, 0), (.100, .012), (.104, .05), (.092, .10), (.058, .128), (.046, .130), (.046, .136), (.030, .142), (.010, .146), (.012, .160), (0, .166)], c, 24); s.tube([(.088, 0, .062), (.135, 0, .085), (.158, 0, .125), (.172, 0, .132)], [.020, .015, .011, .011], c, 10); s.tube([(-.070, 0, .118), (-.082, 0, .19), (-.03, 0, .235), (.04, 0, .232), (.078, 0, .185), (.066, 0, .120)], .0065, IRON, 8); s.rod((-.035, 0, .236), (.045, 0, .234), .012, WOOD, 10)
        [s.lathe([(0, 0), (.006, .002), (.004, .003), (0, .003)], IRON, 8, 'x', (.1035, .01 * i, .03 + .012 * i)) for i in range(2)]


def counter_things():
    s = Shape("Counter_Things", 40); g = random.Random(11); z = CT
    kettle(s, .14, 6.60, z + .05, 200, (.56, .36, .22, 1))
    for i, (x, h) in enumerate(((-.88, .22), (-.705, .18), (-.54, .165))): R.crock(s, x, 6.74, z, r=.068, h=h, col=(.80, .76, .66, 1), lid=True)
    # the dish rack: wire, four plates; spoons in a crock; boards against the tiles
    x0, x1, y0, y1 = -1.52, -1.10, 6.56, 6.92; ST = (.50, .50, .49, 1)
    for zz in (.02, .11): s.tube([(a, b, z + zz) for a, b in _rr(x0, x1, y0, y1, .03, 4)], .006, ST, 6, loop=True)
    [s.tube([(x, y0, z + .11), (x, y0, z + .02), (x, y1, z + .02), (x, y1, z + .11)], .0045, ST, 5) for x in [lerp(x0 + .03, x1 - .03, i / 9) for i in range(10)]]
    [R.plate(s, 0, 0, 0, r=.125, col=CERAMIC) if False else s.lathe([(0, 0), (.06, 0), (.075, .006), (.128, .018), (.130, .022), (.072, .011), (0, .006)], (CERAMIC, CERAMIC, (.76, .66, .50, 1), CERAMIC)[i], 26, 'x', (-1.44 + .052 * i, 6.76, z + .155)) for i in range(4)]
    R.mug(s, -1.17, 6.62, z + .02, CERAMIC, yaw=30); R.crock(s, .94, 6.90, z, r=.060, h=.16, col=CERAMIC); [s.tube([(.94 + .02 * math.cos(i * 1.3), 6.90 + .02 * math.sin(i * 1.3), z + .05), (.94 + .06 * math.cos(i * 1.3), 6.90 + .045 * math.sin(i * 1.3), z + .28 + .02 * (i % 3))], .006, WOOD, 6) for i in range(6)]; [s.lump((.94 + .063 * math.cos(i * 1.3), 6.90 + .048 * math.sin(i * 1.3), z + .30 + .02 * (i % 3)), .026, WOOD, k=1.4, noise=0, n=8, m=5) for i in range(6)]
    for i, (x, w, h) in enumerate(((-.97, .20, .36), (-.84, .15, .28), (1.50, .19, .34))):
        with s.at((x, YN - .040 - .012 * i, z), 0, pitch=0): s.prism(_rr(-w / 2, w / 2, 0, h, .03) , .020, shade((.56, .38, .24, 1), .9 + .12 * i), 'y'); s.box((0, 0, h + .035), (.05, .020, .09), shade((.56, .38, .24, 1), .9 + .12 * i), ch=.008)
    s.lathe([(0, 0), (.055, 0), (.058, .01), (.050, .20), (.054, .21), (.050, .225), (.012, .25), (.014, .27), (0, .275)], (.62, .62, .60, 1), 22, 'z', (.62, 6.82, z)); s.tube([(.668, 6.82, z + .19), (.72, 6.82, z + .18), (.72, 6.82, z + .07), (.672, 6.82, z + .05)], .007, WOODD, 7); s.tube([(.57, 6.82, z + .15), (.53, 6.82, z + .20), (.52, 6.82, z + .215)], [.012, .009, .007], (.62, .62, .60, 1), 7)
    s.lathe([(0, 0), (.022, 0), (.026, .01), (.016, .04), (.020, .09), (.014, .12), (.018, .15), (.008, .17), (.012, .185), (0, .195)], WOODD, 14, 'z', (.80, 6.80, z))
    R.crock(s, .30, 6.86, z + .045, r=.085, h=.12, col=(.60, .60, .58, 1), lid=True)          # a pot at the back of the range
    s.box((.90, 6.985, 1.375), (.62, .13, .022), WOOD, ch=.004); [R.jar(s, .655 + .098 * i, 6.99, 1.386, r=.030, h=.10, fill=((.62, .34, .18, 1), (.70, .54, .24, 1), (.40, .38, .22, 1))[i % 3], lid=(.20, .17, .14, 1)) for i in range(6)]
    D.bottle(s, -1.52 - .03, 6.98, z, h=.20, r=.033, col=(.30, .42, .32, 1)); s.emit()
    m = Shape("Mug_Weaver", 40); x, y = -1.30, 6.46; c = (.80, .74, .62, 1); R.mug(m, x, y, z, c, r=.047, h=.105, yaw=180, chip=True)
    F = lambda u, v: (x + .0472 * math.sin(u / .0472), y - .0472 * math.cos(u / .0472), z + v)
    for t, v in (("WORLD'S", .071), ("OKAYEST", .050), ("WEAVER", .029)): R.words(m, t, F, 0., v, .0125, (.16, .13, .15, 1), out=(0, -1, 0))
    m.emit()
    v = Shape("Counter_Plants", 60); a = P.pot(v, 1.36, 6.76, z, r=.075, h=.13); P.bushy(v, 1.36, 6.76, a, h=.22, r=.15, n=60, seed=4, size=.06); v.emit()
    v = Shape("Sink_Window_Plants", 60)                      # five pots along the sill and one that trails down to the counter
    a = P.pot(v, -2.44, 7.02, 1.64, r=.058, h=.10); P.pothos(v, -2.44, 7.00, a, r=.06, seed=3, vines=5, fall=.62, toward=-1.5708, wide=1.2, size=.075, lean=.05); a = P.pot(v, -2.07, 7.02, 1.64, r=.066, h=.11); P.bushy(v, -2.07, 7.02, a, h=.20, r=.12, n=46, seed=5, size=.06)
    v.lathe([(0, 0), (.05, 0), (.095, .045), (.098, .05), (.088, .05), (.045, .010), (0, .008)], CERAMIC, 22, 'z', (-1.77, 7.01, 1.64)); a = P.pot(v, -1.52, 7.02, 1.64, r=.058, h=.10); P.bushy(v, -1.52, 7.02, a, h=.18, r=.10, n=40, seed=7, size=.045, col=(.34, .46, .28, 1)); R.crock(v, -1.37, 7.02, 1.64, r=.034, h=.11, col=(.30, .31, .32, 1)); v.emit()
    t = Shape("Cabinet_Top_Things", 50); z = 2.361; CO = (.66, .40, .26, 1)
    a = P.pot(t, -1.04, 6.86, z, r=.075, h=.12, col=(.66, .58, .44, 1)); P.bushy(t, -1.04, 6.86, a, h=.15, r=.11, n=34, seed=8, size=.06); t.lathe([(0, 0), (.085, 0), (.09, .01), (.09, .15), (.095, .155), (.085, .155), (.08, .02), (0, .015)], CO, 24, 'z', (-.80, 6.86, z)); a = P.pot(t, -.52, 6.84, z, r=.07, h=.11, col=(.60, .48, .36, 1)); P.pothos(t, -.52, 6.80, a, r=.07, seed=12, vines=6, fall=.80, toward=-1.3, wide=1.3, size=.085)
    a = P.pot(t, .56, 6.84, z, r=.06, h=.09, col=(.56, .44, .32, 1)); P.bushy(t, .56, 6.84, a, h=.14, r=.10, n=30, seed=9, size=.055)
    for x, r, h in ((.78, .085, .15), (1.30, .10, .11)): t.lathe([(0, 0), (r - .008, 0), (r, .01), (r, h), (r + .006, h + .005), (r - .01, h + .012), (.02, h + .03), (.018, h + .045), (0, h + .05)], CO, 24, 'z', (x, 6.86, z)); t.tube([(x + k * r, 6.82, z + h * .7) if j in (0, 3) else (x + k * (r + .03), 6.82 + .03 * (j - 1), z + h * .7) for k in (1,) for j in range(4)], .006, CO, 6)
    R.crock(t, 1.06, 6.86, z, r=.075, h=.13, col=CERAMIC, lid=True); t.emit()


def fridge():
    s = Shape("Fridge_Body", 50); c = (.80, .77, .65, 1); x0, x1, yf, yb = 1.71, 2.49, 6.23, 7.07; zt = 2.06
    ring = lambda a, z, r=.07: [(x, y, z) for x, y in _rr(x0 + a, x1 - a, yf + a, yb, r)]
    s.loft([ring(.02, .05), ring(0, .08), ring(0, zt - .16), ring(.008, zt - .07), ring(.035, zt - .02), ring(.09, zt)], c); [s.lathe([(0, 0), (.024, 0), (.018, .06), (0, .06)], IRON, 10, 'z', (x, y, 0)) for x in (x0 + .08, x1 - .08) for y in (yf + .08, yb - .08)]
    dr = lambda z0, z1, e=0.: s.loft([[(x, y, z) for x, y in _rr(x0 + .004 + a, x1 - .004 - a, yf - .070 + b, yf - .004, .034)] for z, a, b in ((z0, .012, .012), (z0 + .012, 0, 0), (z1 - .012 - 5 * e, 0, 0), (z1 - 2 * e, .02 * (e > 0), .006), (z1, .012 + 2 * e, .012 + e))], shade(c, 1.04)); dr(.14, 1.085); dr(1.105, zt - .01, .02)
    s.box(((x0 + x1) / 2, yf - .03, .10), (.70, .03, .07), IRON, ch=0)
    for za, zb in ((.78, 1.06), (1.14, 1.40)): s.tube([(x0 + .075, yf - .071, za), (x0 + .075, yf - .112, za + .025), (x0 + .075, yf - .112, zb - .025), (x0 + .075, yf - .071, zb)], .013, R.STEEL, 9); [s.box((x0 + .075, yf - .074, z), (.035, .012, .05), R.STEEL, ch=.003) for z in (za, zb)]
    s.emit(); t = Shape("Fridge_Top", 40); z = zt + .002; t.lathe([(0, 0), (.095, 0), (.10, .01), (.155, .17), (.165, .18), (.15, .18), (.095, .03), (0, .02)], CERAMIC, 26, 'z', (2.00, 6.62, z)); t.lathe([(0, 0), (.07, 0), (.085, .05), (.075, .11), (.08, .12), (.068, .12), (.06, .02), (0, .015)], (.62, .38, .24, 1), 22, 'z', (2.27, 6.50, z)); t.emit(); v = Shape("Fridge_Plant", 60); P.pothos(v, 2.00, 6.60, z + .17, r=.11, seed=9, vines=7, fall=.75, toward=-.5, wide=2.2, size=.095); v.emit()


def sack(s, x, y, z, w, d, h, c, seed=0):
    """a cloth sack of flour standing on z: a slumped square body, its neck rolled down"""
    L = []
    for t, f in ((0, .90), (.04, 1.), (.30, 1.06), (.62, 1.0), (.82, .86), (.90, .80), (.94, .88), (1.0, .88), (1.0, .76), (.93, .70)):
        L.append([(x + f * (w / 2) * max(-1, min(1, 1.3 * math.cos(a))) * (1 + .05 * math.sin(3 * a + seed + 4 * t)), y + f * (d / 2) * max(-1, min(1, 1.3 * math.sin(a))) * (1 + .06 * math.sin(2 * a + seed * 2 + 5 * t)), z + h * t + (.012 * math.sin(2 * a + seed) if t > .6 else 0)) for a in [6.2832 * i / 24 for i in range(24)]])
    s.loft(L, c)


def island():
    """a long box of upright boards under a top of thick planks"""
    s = Shape("Island", 40); x0, x1, y0, y1, h = -.68, .52, 2.17, 4.96, 1.01; g = random.Random(4); c = CREAM; bx0, bx1, by0, by1 = x0 + .05, x1 - .05, y0 + .05, y1 - .05
    n = 8
    for i in range(n): s.box((lerp(x0, x1, (i + .5) / n), (y0 + y1) / 2, h - .045), ((x1 - x0) / n - .002, y1 - y0, .09), shade(BUTCHER, g.uniform(.84, 1.12)), ch=.006)
    s.box(((bx0 + bx1) / 2, (by0 + by1) / 2, .46), (bx1 - bx0 - .03, by1 - by0 - .03, .92), shade(c, .85), ch=0)
    def face(a, b, fx):
        L = abs(b - a); k = round(L / .19)
        for i in range(k): t = lerp(a, b, (i + .5) / k); fx(t, L / k - .004, .46, .92, .015, .004)
        fx((a + b) / 2, L + .03, .08, .16, .030, .006)
    for sg, xx in ((-1, bx0), (1, bx1)): face(by0, by1, lambda t, w, z, hh, d, ch, sg=sg, xx=xx: s.box((xx + sg * (d / 2 - .015), t, z), (d, w, hh), c, ch=ch))
    for sg, yy in ((-1, by0), (1, by1)): face(bx0, bx1, lambda t, w, z, hh, d, ch, sg=sg, yy=yy: s.box((t, yy + sg * (d / 2 - .015), z), (w, d, hh), c, ch=ch))
    s.emit()
    # the small painted rack that stands on it, jars and mugs under it, herbs on top
    k = Shape("Island_Rack", 40); xa, xb, ya, yb = .13, .43, 2.74, 3.76
    k.box(((xa + xb) / 2, (ya + yb) / 2, h + .385), (xb - xa, yb - ya, .11), c, ch=.006); [k.box((x, y, h + .165), (.075, .075, .33), c, ch=.006) for x in (xa + .045, xb - .045) for y in (ya + .06, yb - .06)]; k.emit()
    k = Shape("Island_Rack_Things", 50); k.box((.27, 3.24, h + .045), (.20, .50, .08), (.46, .46, .44, 1), ch=.006); [R.jar(k, .23 + .075 * (i % 2), 3.06 + .092 * (i // 2), h + .088, r=.036, h=.13, fill=((.46, .30, .18, 1), (.62, .50, .30, 1), (.34, .24, .18, 1))[i % 3], lid=(.24, .20, .16, 1)) for i in range(10)]
    for y in (2.94, 3.58):
        R.crock(k, .36, y, h, r=.055, h=.16, col=CERAMIC)
        if y < 3: [k.tube([(.36, y, h + .05), (.36 + .05 * math.cos(i * 1.6), y + .05 * math.sin(i * 1.6), h + .25)], .006, WOOD, 6) for i in range(5)]
    for i, (y, r) in enumerate(((3.02, .075), (3.28, .09), (3.52, .075))): k.lathe([(0, 0), (r, 0), (r + .006, .05), (r - .004, .05), (r - .01, .012), (0, .01)], (.52, .44, .32, 1), 18, 'z', (.28, y, h + .441)); P.bushy(k, .28, y, h + .47, h=.16, r=.13, n=54, seed=30 + i, size=.045, flowers=6 if i != 1 else 0, bloom=(.86, .84, .76, 1))
    k.emit()
    t = Shape("Island_Things", 40)                         # a tray with the wooden spoons, a mill, oil, a sprig; a book with the egg bowl; fruit on a cloth
    with t.at((-.42, 3.66, h), 0):
        t.box((0, 0, .012), (.36, .50, .022), WOOD, ch=.006); [t.box((k_ * .172, 0, .03), (.016, .50, .04), WOOD, ch=.004) for k_ in (-1, 1)]; [t.box((0, k_ * .242, .03), (.34, .016, .04), WOOD, ch=.004) for k_ in (-1, 1)]
        R.crock(t, -.02, .14, .023, r=.075, h=.17, col=CERAMIC); [t.tube([(-.02, .14, .06), (-.02 + .075 * math.cos(i * 1.1), .14 + .06 * math.sin(i * 1.1), .27 + .015 * (i % 3))], .006, WOOD, 6) for i in range(7)]; [t.lump((-.02 + .08 * math.cos(i * 1.1), .14 + .065 * math.sin(i * 1.1), .295 + .015 * (i % 3)), .027, WOOD, k=1.4, noise=0, n=8, m=5) for i in range(7)]
        t.lathe([(0, 0), (.028, 0), (.032, .01), (.020, .05), (.026, .11), (.017, .15), (.022, .18), (0, .20)], WOODD, 14, 'z', (-.07, -.06, .023)); [D.bottle(t, .02 + .06 * i, -.10 - .03 * i, .023, h=.21, r=.028, col=(.24, .28, .14, 1)) for i in range(2)]; R.mug(t, -.10, .03, .023, CERAMIC, yaw=200)
        a = P.pot(t, .08, .05, .023, r=.05, h=.09, col=(.5, .5, .48, 1)); P.bushy(t, .08, .05, a, h=.17, r=.10, n=40, seed=3, size=.045)
    t.box((.02, 4.34, h + .018), (.24, .31, .034), (.52, .48, .40, 1), yaw=4, ch=.004); t.box((.02, 4.34, h + .046), (.22, .28, .022), (.66, .58, .44, 1), yaw=7, ch=.003); t.lathe([(0, 0), (.05, 0), (.105, .045), (.108, .05), (.098, .05), (.045, .010), (0, .008)], CERAMIC, 24, 'z', (.02, 4.33, h + .058)); [t.lump((.02 + .045 * math.cos(2.1 * i), 4.33 + .045 * math.sin(2.1 * i), h + .102), .030, (.78, .56, .38, 1), k=.85, noise=0, seed=i, n=10, m=7) for i in range(3)]
    t.box((-.28, 2.50, h + .004), (.34, .34, .006), (.78, .70, .58, 1), yaw=12, ch=0); t.lathe([(0, 0), (.07, 0), (.14, .035), (.143, .04), (.132, .04), (.065, .010), (0, .008)], CERAMIC, 26, 'z', (-.28, 2.50, h + .007)); [t.lump((-.28 + .055 * math.cos(2.1 * i), 2.50 + .055 * math.sin(2.1 * i), h + .060), .040, (.80, .46, .16, 1), noise=.02, seed=i, n=10, m=7) for i in range(3)]; t.emit()
    c = Shape("Casserole_Dish", 40); x, y, z = .27, 4.66, h; BL = (.44, .54, .62, 1)
    E = lambda a, b, zz, r=.07: [(x + p, y + q, z + zz) for p, q in _rr(-a, a, -b, b, r)]
    c.loft([E(.165, .115, 0), E(.175, .125, .01), E(.190, .140, .070), E(.196, .146, .074), E(.196, .146, .080), E(.182, .132, .080), E(.170, .120, .02), E(.10, .07, .016)], BL)
    for k in (-1, 1): c.tube([(x + k * .188, y - .05, z + .062), (x + k * .225, y - .04, z + .066), (x + k * .225, y + .04, z + .066), (x + k * .188, y + .05, z + .062)], .010, BL, 8)
    c.emit(); f = Shape("Casserole_Foil", 20)              # pressed back over it: the dents of fingers all along one edge
    def foil(a, b):
        u, v = (2 * a - 1) * .222, (2 * b - 1) * .172; e = max(abs(u) - .192, abs(v) - .142, 0.) / .03; d = .0035 * (noise(u * 60, v * 60, 2) - .5) + .006 * (noise(u * 22, v * 22, 4) - .5)
        for k in range(5): d -= .012 * math.exp(-(((u + .10 - .052 * k) / .013) ** 2 + ((v + .118 - .008 * (k % 2)) / .016) ** 2))
        return (x + u * (1 - .12 * e), y + v * (1 - .14 * e), z + .088 + d - .036 * e)
    f.cloth(foil, 34, 26, .0016, (.74, .75, .75, 1), lambda a, b: shade((.74, .75, .75, 1), .80 + .4 * noise(a * 26, b * 20, 7))); f.emit()
    for i, (a, b) in enumerate(((-1.06, 4.02), (-1.04, 3.46), (.86, 2.36))):   # stools, turned legs and a seat worn to a dish
        s = Shape(f"Stool_{i}", 40); cc = shade(WOODD, (1.1, 1.0, 1.05)[i])
        with s.at((a, b, 0), 20 * i):
            s.lathe([(0, .670), (.16, .670), (.182, .680), (.186, .700), (.178, .718), (.10, .714), (0, .708)], cc, 26)
            for k in range(4): q = math.pi / 4 + k * math.pi / 2; s.tube([(.115 * math.cos(q), .115 * math.sin(q), .675), (.16 * math.cos(q), .16 * math.sin(q), .36), (.205 * math.cos(q), .205 * math.sin(q), 0)], [.018, .024, .020], cc, 9)
            for zz, f in ((.20, .182), (.38, .157)): [s.rod((f * math.cos(math.pi / 4 + k * 1.5708), f * math.sin(math.pi / 4 + k * 1.5708), zz + .05 * (k % 2)), (f * math.cos(math.pi / 4 + (k + 1) * 1.5708), f * math.sin(math.pi / 4 + (k + 1) * 1.5708), zz + .05 * (k % 2)), .012, cc, 7) for k in range(4)]
        s.emit()


def braided(name, x, y, w, d, col, yaw=0., band=None, r=.016):
    """a braided rug: one rope laid round and round"""
    s = Shape(name, 50); k = 0
    with s.at((x, y, 0), yaw):
        s.box((0, 0, .005), (w - .02, d - .02, .008), shade(col, .8), ch=0); o = r
        while o < min(w, d) / 2: c = band if band and k in (3, 4, 9, 10) else shade(col, .92 + .12 * (k % 2)); s.tube([(a, b, .008) for a, b in _rr(-w / 2 + o, w / 2 - o, -d / 2 + o, d / 2 - o, min(.06, min(w, d) / 2 - o), 4)], [r * .9] * 16, c, 6, loop=True); o += r * 1.9; k += 1
    s.emit()


def kitchen_floor():
    """rugs, the bins, and what is out because of the tap"""
    JUTE = (.58, .48, .33, 1); braided("Sink_Rug", -2.28, 5.86, .98, .84, JUTE, -2.); braided("Range_Runner", .10, 5.66, 2.60, .80, JUTE)
    r = Shape("Kitchen_Carpet", 50)
    with r.at((-2.22, 4.82, 0)): D.carpet(r, 1.55, 1.10, ((.44, .17, .15, 1), (.20, .22, .30, 1), (.66, .52, .34, 1)), seed=21)
    r.emit(); ZN = (.52, .53, .52, 1)
    def bin_(s, x, y, r0, h):
        s.lathe([(0, 0), (r0 * .90, 0), (r0 * .92, .01), (r0, h), (r0 + .012, h + .006), (r0 + .012, h + .022), (r0 - .005, h + .022), (r0 * .9, .02), (0, .015)], ZN, 28, 'z', (x, y, 0)); s.lathe([(0, h + .075), (.03, h + .072), (r0 * .6, h + .055), (r0 + .016, h + .026), (r0 + .018, h + .010), (0, h + .010)][::-1], shade(ZN, 1.08), 28, 'z', (x, y, 0)); s.tube([(x - .05, y, h + .068), (x - .045, y, h + .105), (x + .045, y, h + .105), (x + .05, y, h + .068)], .008, IRON, 7); [s.lathe([(r0 * f + .001, zz - .010), (r0 * f + .010, zz), (r0 * f + .001, zz + .010)], ZN, 28, 'z', (x, y, 0), loop=True) for f, zz in ((.935, h * .3), (.97, h * .7))]
        [s.tube([(x + k * (r0 * .98), y - .05, h * .8), (x + k * (r0 + .035), y - .045, h * .76), (x + k * (r0 + .035), y + .045, h * .76), (x + k * (r0 * .98), y + .05, h * .8)], .007, IRON, 6) for k in (-1, 1)]
    b = Shape("Kitchen_Bin", 40); bin_(b, -1.40, 5.94, .155, .40); b.emit(); b = Shape("Big_Bin", 40); bin_(b, 4.72, 6.05, .21, .78); b.emit()
    t = Shape("Toolbox", 40); c = (.50, .16, .13, 1)
    with t.at((-3.55, 5.72, 0), 24):
        for k in (-1, 1): t.box((0, k * .10, .075), (.44, .008, .15), c, ch=.002); t.box((k * .218, 0, .085), (.008, .20, .17), c, ch=.002)
        t.box((0, 0, .006), (.44, .20, .010), c, ch=0); t.box((0, .165, .165), (.44, .15, .010), c, roll=58, ch=.002); t.box((0, .02, .115), (.42, .13, .006), (.62, .60, .54, 1), ch=0); [t.box((0, .02 + k * .062, .128), (.42, .006, .03), (.62, .60, .54, 1), ch=0) for k in (-1, 1)]
        for i in range(5): t.rod((-.17 + .03 * i, .0 + .014 * i, .124), (.02 + .03 * i, .012 * i - .02, .124), .0045, R.STEEL, 6); t.rod((.02 + .03 * i, .012 * i - .02, .125), (.11 + .03 * i, .012 * i - .025, .126), .011, ((.80, .60, .14, 1), (.16, .30, .48, 1), (.16, .16, .16, 1))[i % 3], 8)
        t.lathe([(.020, 0), (.032, 0), (.032, .018), (.020, .018)], (.88, .87, .82, 1), 18, 'z', (-.15, .05, .12), loop=True)
    with t.at((-3.20, 5.52, .004), -35): wrench(t, .8)
    with t.at((-3.16, 5.86, .026), 70): t.box((0, 0, 0), (.14, .05, .05), (.22, .22, .22, 1), ch=.012); t.lathe([(0, .07), (.030, .07), (.033, .10), (.029, .10), (.026, .075), (0, .074)], (.86, .86, .82, 1), 18, 'x')
    t.emit()
    b = Shape("Corner_Pot", 40); b.lathe([(0, 0), (.14, 0), (.145, .01), (.185, .27), (.195, .28), (.195, .30), (.175, .30), (.13, .03), (0, .02)], (.74, .70, .60, 1), 28, 'z', (-5.04, 6.60, 0)); b.lathe([(0, .26), (.175, .26), (.175, .27), (0, .27)], (.26, .19, .13, 1), 24, 'z', (-5.04, 6.60, 0)); b.emit()
    p = Shape("Corner_Plant", 60); P.pothos(p, -5.04, 6.60, .27, r=.14, seed=6, vines=9, fall=.24, toward=None, size=.12, crown=34); p.emit()
    c = Shape("Calendar", 40)
    with W.on_wall(c, 'W', XW):
        u = 6.10; c.box((u, -.005, 1.72), (.40, .010, .62), (.84, .80, .70, 1), ch=.002); c.box((u, -.011, 1.87), (.38, .003, .30), (.52, .54, .46, 1), ch=0); c.cloth(lambda a, b: (u + (a - .5) * .385, -.011 - .014 * (1 - b) ** 2, 1.415 + .30 * b), 4, 6, .001, PAPER); c.lathe([(0, -.014), (.006, -.012), (.004, 0)], R.BRASS, 8, 'y', (u, -.01, 2.01))
    c.emit(); c = Shape("Clock", 40)                         # an eight-sided wooden clock between the two rooms
    with W.on_wall(c, 'W', XW), c.at((4.00, 0, 2.18)):
        o = [(math.cos(math.pi / 8 + math.pi / 4 * i), math.sin(math.pi / 8 + math.pi / 4 * i)) for i in range(8)]; c.prism([(.225 * a, .225 * b) for a, b in o], .045, WOODD, 'y', (0, -.023, 0)); c.lathe([(0, -.050), (.172, -.050), (.176, -.046), (0, -.046)], (.84, .78, .62, 1), 32, 'y')
        c.bar((0, -.053, 0), (-.085, -.053, -.035), .010, .003, IRON); c.bar((0, -.055, 0), (-.135, -.055, -.025), .007, .003, IRON); c.lathe([(0, -.060), (.010, -.058), (.010, -.050), (0, -.050)], IRON, 10, 'y')
    c.emit(); m = B.Mass("Switches")
    with m.at(PW[0], 0, 0, yaw=-math.pi / 2): B.screw_plate(m, -3.27, 1.56)
    with m.at(PW[1], 0, 0, yaw=math.pi / 2): B.screw_plate(m, 2.46, 1.60)
    m.done()



def east_sill():
    z = 1.009; r = Shape("Sill_Radio", 40); c = (.80, .76, .62, 1)
    with r.at((5.305, 3.14, z), -90):                     # its face to the room
        r.prism(_rr(-.155, .155, 0, .165, .035), .11, c, 'y'); r.prism(_rr(-.138, .03, .018, .147, .02), .006, (.66, .60, .46, 1), 'y', (0, -.057, 0)); [r.box((-.124 + .0185 * i, -.0625, .083), (.006, .006, .112), shade(c, .8), ch=0) for i in range(8)]
        r.lathe([(0, -.008), (.038, -.007), (.041, 0), (0, 0)], (.88, .80, .58, 1), 24, 'y', (.088, -.055, .102)); [r.lathe([(0, -.020), (.011, -.018), (.013, 0), (0, 0)], (.20, .15, .11, 1), 14, 'y', (x, -.055, .036)) for x in (.062, .114)]; r.tube([(-.06, .0, .165), (-.055, .0, .19), (.055, .0, .19), (.06, .0, .165)], .008, shade(c, .8), 7)
    r.emit(); from _props.deep_desert import root
    d = Shape("Sill_Driftwood", 50); DR = (.62, .56, .48, 1); root(d, [(5.24, 3.64, z + .030), (5.27, 3.72, z + .045), (5.25, 3.80, z + .038), (5.28, 3.88, z + .048)], .028, .012, DR, 3, n=10, fine=5); d.emit()
    v = Shape("Sill_Plants", 60); a = P.pot(v, 5.30, 4.13, z, r=.068, h=.12); P.pothos(v, 5.27, 4.13, a, r=.06, seed=14, vines=7, fall=.78, toward=3.1416, wide=1.5, size=.08, lean=.06); a = P.pot(v, 5.30, 3.50, z, r=.066, h=.12); P.bushy(v, 5.30, 3.50, a, h=.20, r=.14, n=50, seed=12, size=.055, col=(.34, .46, .24, 1)); v.lathe([(0, 0), (.06, 0), (.13, .030), (.133, .035), (.12, .035), (.055, .010), (0, .008)], CERAMIC, 24, 'z', (5.29, 3.96, z)); v.emit()


# ── front hall ─────────────────────────────────────────────────────
def front_hall():
    s = Shape("Hall_Table", 40); c = (.40, .26, .16, 1); x0, x1, y0, y1 = -1.215, -.815, .60, 1.40
    for i in range(3): s.box((lerp(x0, x1, (i + .5) / 3), 1.0, .767), ((x1 - x0) / 3 - .002, .84, .026), shade(c, (1.0, 1.1, .92)[i]), ch=.005)
    for x in (x0 + .035, x1 - .035):
        for y in (y0 + .04, y1 - .04): s.box((x, y, .66), (.05, .05, .19), c, ch=.004); s.lathe([(.014, 0), (.022, .02), (.018, .05), (.021, .25), (.025, .45), (.018, .50), (.025, .53), (.024, .57)], c, 12, 'z', (x, y, 0))
    for x in (x0 + .03, x1 - .03): s.box((x, 1.0, .69), (.022, .70, .12), c, ch=.003)
    for y in (y0 + .03, y1 - .03): s.box((-1.015, y, .69), (.30, .022, .12), c, ch=.003)
    with s.at((x1 - .018, 1.0, 0), 90): R.drawers(s, -.20, .20, .635, .745, 0., shade(c, 1.1), metal=R.BRASS)
    s.box((-1.015, 1.0, .16), (.34, .74, .020), shade(c, .9), ch=.004); [s.box((-1.02 + .02 * (i % 2), .80 + .005 * i, .182 + .026 * i), (.24, .18, .024), ((.40, .46, .44, 1), (.58, .30, .22, 1), (.72, .62, .42, 1), (.30, .34, .46, 1))[i % 4], yaw=5 * (i % 3) - 4, ch=.003) for i in range(4)]
    s.emit(); k = Shape("Hall_Keys", 40); z = .7805
    k.tube([(-1.06 + .019 * math.cos(a), .70 + .019 * math.sin(a), z + .002) for a in [6.2832 * i / 14 for i in range(14)]], .0016, R.STEEL, 5, loop=True)
    for i, a in enumerate((-20, 25, 70, 200)):
        with k.at((-1.06 + .018 * math.cos(math.radians(a)), .70 + .018 * math.sin(math.radians(a)), z + .0016 + .0012 * i), a): k.lathe([(0, 0), (.012, 0), (.012, .002), (0, .002)], (R.BRASS, R.STEEL)[i % 2], 12, 'z', (.010, 0, 0)); k.box((.042, 0, .001), (.044, .007, .002), (R.BRASS, R.STEEL)[i % 2], ch=0); [k.box((.045 + .007 * j, .005, .001), (.003, .004, .002), (R.BRASS, R.STEEL)[i % 2], ch=0) for j in range(3)]
    k.box((-1.03, .745, z + .003), (.03, .05, .005), (.56, .36, .20, 1), yaw=30, ch=.001); k.emit()
    m = Shape("Unopened_Mail", 40)
    for i in range(6): m.box((-1.0 + .008 * (i % 3), 1.07 + .006 * (i % 2), z + .003 + .0045 * i), (.235, .11, .0035), ((.90, .88, .82, 1), (.84, .80, .68, 1), (.80, .84, .86, 1))[i % 3], yaw=78 + 9 * (i % 4) - 12, ch=.001)
    m.box((-1.0, 1.05, z + .0292), (.03, .024, .0008), (.44, .52, .60, 1), yaw=70, ch=0); m.box((-.998, 1.07, z + .0292), (.10, .004, .0006), (.4, .4, .42, 1), yaw=70, ch=0); m.emit()
    b = Shape("Pinecone_Bowl", 40); x, y = -1.04, 1.29; b.lathe([(0, 0), (.05, 0), (.055, .006), (.098, .055), (.104, .070), (.096, .070), (.050, .014), (0, .012)], (.44, .29, .17, 1), 28, 'z', (x, y, z)); g = random.Random(3)
    for i, (a, d, h) in enumerate(((.2, .042, .045), (2.0, .045, .046), (3.9, .044, .045), (5.2, .040, .060), (1.1, .008, .078))):
        with b.at((x + d * math.cos(a), y + d * math.sin(a), z + h), math.degrees(a) + 40 * i, pitch=60 + 20 * i): [b.add([(0, 0, t), (r * math.cos(q - .34), r * math.sin(q - .34), t - .004), (r * 1.15 * math.cos(q), r * 1.15 * math.sin(q), t + .002), (r * math.cos(q + .34), r * math.sin(q + .34), t - .004), (r * .7 * math.cos(q), r * .7 * math.sin(q), t - .010)], [[0, 1, 2], [0, 2, 3], [4, 2, 1], [4, 3, 2], [0, 4, 1], [0, 3, 4]], shade((.40, .27, .17, 1), .85 + .1 * (j % 4)), closed=False) for j in range(34) for t, r, q in [((j / 34 - .5) * .058, .0205 * math.sin(math.pi * min(.96, .18 + j / 38)) ** .8 + .003, j * 2.4)]]; b.lathe([(0, -.027), (.012, -.02), (.014, 0), (.008, .02), (0, .027)], (.30, .20, .13, 1), 8)
    b.emit()
    # what the boy brought
    p = Shape("The_Polaroid__roberts_kitchen", 40)
    with p.at((-.925, .855, z), 12): p.box((0, 0, .0016), (.088, .107, .0022), (.90, .88, .82, 1), ch=0); p.box((0, .009, .0030), (.079, .079, .0006), (.62, .48, .30, 1), ch=0); p.prism([(-.0395, -.0305), (-.006, .004), (.006, .004), (.0395, -.0305)], .0004, (.44, .36, .28, 1), 'z', (0, .0, .0035)); [p.prism([(k * .0395, -.0305), (k * .0395, .048), (k * .008, .020), (k * .008, .004)], .0004, (.40, .24, .17, 1) if k > 0 else (.48, .32, .22, 1), 'z', (0, 0, .0036)) for k in (-1, 1)]; p.lump((.003, .006, .0042), .0035, (.16, .14, .16, 1), k=.2, noise=0, n=8, m=4); p.box((.003, -.005, .0041), (.008, .020, .0008), (.20, .20, .26, 1), ch=0)
    p.emit(); e = Shape("Envelope__roberts_kitchen", 40)
    with e.at((-1.10, .90, z), 14):
        e.cloth(lambda a, b: ((a - .5) * .165, (b - .5) * .115, .005 + .0055 * abs(math.sin(a * 7 + b * 3)) * (.4 + .6 * abs(math.cos(b * 5))) + .004 * noise(a * 7, b * 6, 2)), 14, 10, .0022, (.84, .78, .64, 1)); e.cloth(lambda a, b: ((a - .5) * .16, .055 + .050 * b * (1 - .8 * abs(2 * a - 1)), .010 + .020 * b), 8, 4, .001, (.80, .74, .60, 1)); [e.ribbon([(-.035 + .010 * i, -.012 - .016 * j + .003 * math.sin(i * 2.1 + j)) for i in range(7 - 2 * j)], .0022, lambda u, v: (u, v, .0155), (.18, .20, .30, 1), lift=.0006, t=.0008, out=(0, 0, 1)) for j in (0, 1)]
    e.emit()
    I.make_framed("Foyer_Mirror", (PW[1], 1.0, 1.58), '+X', .46, .62, bar=.05, deep=.03, mat=.004, picture='boat', col=(.50, .36, .22, 1), seed=2, name="Foyer_Mirror_Frame", picture_name="Foyer_Mirror_Backing"); m = Shape("Foyer_Mirror_Glass", 40); m.box((PW[1] + .046, 1.0, 1.58), (.005, .38, .54), (.66, .72, .72, 1), ch=.002); m.emit()
    for i, (y, z_, w, h, pc) in enumerate(((1.56, 1.66, .20, .26, 'flower'), (1.56, 1.33, .16, .20, 'bayou'))): I.make_framed(f"Foyer_Photo_{i}", (PW[1], y, z_), '+X', w, h, bar=.022, deep=.018, mat=.02, picture=pc, col=WOODD, seed=i + 4)
    # bench, coats over it, what came in from the garden
    b = Shape("Foyer_Bench", 40); c = (.46, .34, .22, 1); x0, x1, y0, y1 = .86, 1.20, 1.02, 1.84
    for i in range(3): b.box((lerp(x0, x1, (i + .5) / 3), (y0 + y1) / 2, .435), (.110, y1 - y0, .028), shade(c, (1., .9, 1.1)[i]), ch=.005)
    for y in (y0 + .10, y1 - .10): b.prism([(-.15, 0), (-.07, 0), (-.03, .10), (.03, .10), (.07, 0), (.15, 0), (.13, .42), (-.13, .42)], .03, c, 'y', (1.03, y, 0))
    b.box((1.03, (y0 + y1) / 2, .22), (.03, y1 - y0 - .2, .09), c, ch=.004); b.emit()
    I.make_coat_hooks("Foyer", (PE[0], 1.43, 1.78), '-X', w=.78, hooks=4, col=WOOD, hang=(('shirt', 0, 1), ('shirt', 2, 3)), seed=2)
    g = Shape("Garden_Gloves", 40)                       # her gloves and trowel by the door
    for i, (x, y, a) in enumerate(((.95, 1.72, 30), (1.04, 1.77, 10))):
        with g.at((x, y, .45), a): g.lump((0, 0, .016), .040, (.62, .52, .34, 1), k=.45, noise=.08, seed=i, n=12, m=6, floor=.001); [g.tube([(.02, -.027 + .018 * j, .016), (.055, -.030 + .020 * j, .018), (.085 - .01 * abs(j - 1.5), -.034 + .022 * j, .012)], [.0105, .010, .008], (.62, .52, .34, 1), 7) for j in range(4)]; g.tube([(-.01, .03, .016), (.03, .055, .014)], [.011, .009], (.62, .52, .34, 1), 7); g.lathe([(.024, -.075), (.030, -.07), (.027, -.03)], (.44, .30, .22, 1), 12, 'x', (0, 0, .024))
    with g.at((1.10, 1.64, .458), 96): g.rod((-.12, 0, .008), (-.02, 0, .008), .012, (.52, .30, .18, 1), 9); g.tube([(-.02, 0, .008), (.02, 0, .014)], .005, R.STEEL, 6); g.cloth(lambda a, b: (.02 + .14 * a, (b - .5) * .07 * math.sqrt(max(0.02, 1 - (a * .9) ** 3)), .004 + .03 * (b - .5) ** 2 * 4), 8, 6, .002, (.46, .46, .44, 1))
    g.emit(); m = Shape("Door_Mat", 50); m.box((-.10, .62, .009), (.86, .52, .016), (.44, .32, .20, 1), ch=.005); [m.box((-.10, .42 + .05 * i, .018), (.80, .030, .006), shade((.44, .32, .20, 1), .8 + .1 * (i % 3)), ch=.002) for i in range(9)]; m.emit()
    from _props.deep_ramos import boot
    from _props.deep_in import Solid
    S = Solid(); boot(S, -1.02, .36, 0., 1.35, (.40, .27, .17, 1), side=-1, slump=.05); boot(S, -.84, .34, 0., 1.75, (.40, .27, .17, 1), side=1, slump=.2); S.emit("Work_Boots")
    from _props.deep_textile import woven
    r = Shape("Foyer_Runner", 50)
    with r.at((-.02, 2.02, 0), 90): D.carpet(r, 1.50, .74, ((.42, .17, .14, 1), (.20, .22, .30, 1), (.66, .50, .30, 1)), seed=4, medallion=True)
    r.emit(); l = Shape("Foyer_Lamp", 40); l.lathe([(0, -.19), (.05, -.185), (.10, -.14), (.115, -.09), (.10, -.045), (.075, -.03), (.075, 0), (0, 0)], [(.92, .86, .70, 1)] * 5 + [R.BRASS] * 3, 22, 'z', (0, 1.0, CEIL)); l.emit()
    m = B.Mass("Foyer_Switch")
    with m.at(PE[0], 0, 0, yaw=-math.pi / 2): B.screw_plate(m, -.94, 1.20)
    m.done()
    # ch 20 only: the tomato seedlings in their flat on the bench, two bare already
    Tg = "__roberts_kitchen_ch20"; s = Shape("Seedlings" + Tg, 50); x, y, z = 1.02, 1.30, .450; s.box((x, y, z + .008), (.18, .46, .012), (.17, .17, .18, 1), ch=.003); [s.box((x + k * .088, y, z + .024), (.006, .46, .040), (.17, .17, .18, 1), ch=0) for k in (-1, 1)]; [s.box((x, y + k * .228, z + .024), (.18, .006, .040), (.17, .17, .18, 1), ch=0) for k in (-1, 1)]; g = random.Random(5)
    for i in range(8):
        px, py = x - .042 + .084 * (i % 2), y - .165 + .11 * (i // 2); s.lathe([(0, 0), (.032, 0), (.040, .062), (.042, .066), (.036, .066), (.034, .056), (0, .056)], (.48, .34, .22, 1), 14, 'z', (px, py, z + .014)); hh = g.uniform(.10, .16); s.tube([(px, py, z + .068), (px + .006, py, z + .068 + hh * .5), (px - .004, py + .004, z + .068 + hh)], .0028, (.42, .54, .28, 1), 5)
        bare = i in (1, 2, 5, 6)
        for j in range(6): a = j * 2.4; (P.leaf(s, (px, py, z + .068 + hh * (.5 + .1 * j)), a, .045, .020, (.32, .52, .20, 1), up=.3, droop=.9) if not bare else P.leaf(s, (px + .05 * math.cos(a), py + .05 * math.sin(a), z + (.072 if j % 3 == 0 else .022)), a * 1.3, .040, .018, (.36, .48, .20, 1), up=0., droop=.2))
    s.emit()


# ── living room ────────────────────────────────────────────────────
def living_room():
    LINEN = (.72, .65, .52, 1); PL = lambda p, q: D.plaid(p, q, (.72, .64, .50, 1), (.34, .26, .24, 1), (.52, .24, .20, 1))
    s = Shape("Sofa", 50)
    with s.at((-4.28, .62, 0), 180): D.sofa(s, w=2.02, d=.92, seats=3, h=.92, seat=.48, col=LINEN, seed=3, wood=LINEN)
    with s.at((-4.28, .62, 0), 180): s.cloth(lambda a, b: (-1.005 + 2.01 * a, -.462 + .004 * math.sin(40 * a), .02 + .24 * b), 40, 3, .010, LINEN)       # its slipcover reaches the floor
    s.emit(); q = Shape("Sofa_Quilt", 50)
    with q.at((-3.36, .62, 0), 90): D.drape(q, -.36, .30, [(-.215, .10), (-.205, .50), (-.18, .68), (-.10, .735), (.0, .745), (.09, .72), (.15, .60), (.17, .50)], LINEN, seed=4, folds=2, paint=PL, fringe=.03)
    for i, (x, y, yw, c, p) in enumerate(((-3.72, .46, 200, LINEN, PL), (-3.98, .42, 185, LINEN, None), (-4.86, .46, 165, (.66, .56, .42, 1), None))):
        with q.at((x, y, .50), yw): D.cushion(q, (0, 0, .19), (.44, .15, .40), c, seed=5 + i, r=.07)
    q.emit(); s = Shape("Floor_Lamp", 40); x, y = -3.08, .40; s.lathe([(0, 0), (.14, 0), (.145, .012), (.05, .03), (.016, .05), (.013, .06), (.020, .12), (.012, .18), (.012, .80), (.020, .84), (.012, .90), (.012, 1.60), (.02, 1.62), (0, 1.66)], (.24, .20, .16, 1), 20, 'z', (x, y, 0)); s.lathe([(.235, 1.64), (.240, 1.64), (.115, 1.95), (.110, 1.95)], (.84, .74, .52, 1), 36, 'z', (x, y, 0), loop=True); s.lathe([(0, 1.66), (.022, 1.68), (.030, 1.72), (.018, 1.78), (0, 1.79)], (.96, .90, .70, 1), 12, 'z', (x, y, 0)); [s.rod((x, y, 1.66), (x + .195 * math.cos(q), y + .195 * math.sin(q), 1.76), .005, IRON, 6) for q in (.3, 2.4, 4.5)]; s.emit()
    s = Shape("Coffee_Table", 40); c = WOODD; x0, x1, y0, y1 = -4.56, -3.80, 1.08, 1.70
    for i in range(4): s.box(((x0 + x1) / 2, lerp(y0, y1, (i + .5) / 4), .425), (x1 - x0, (y1 - y0) / 4 - .002, .036), shade(c, (1.05, 1.2, 1., 1.12)[i]), ch=.005)
    leg = lambda s, x, y, h, c: (s.box((x, y, h - .07), (.075, .075, .14), c, ch=.005), s.lathe([(.022, 0), (.034, .02), (.026, .05), (.036, .09), (.042, (h - .14) * .6), (.030, h - .19), (.040, h - .165), (.030, h - .14)], c, 14, 'z', (x, y, 0)))
    for x in (x0 + .06, x1 - .06): [leg(s, x, y, .407, c) for y in (y0 + .06, y1 - .06)]
    [s.box(((x0 + x1) / 2, y, .36), (x1 - x0 - .16, .022, .08), c, ch=.003) for y in (y0 + .05, y1 - .05)]; [s.box((x, (y0 + y1) / 2, .36), (.022, y1 - y0 - .16, .08), c, ch=.003) for x in (x0 + .05, x1 - .05)]; s.emit()
    t = Shape("Coffee_Table_Things", 40); z = .444; [R.mug(t, -3.94 - .11 * i, 1.28 + .09 * i, z, ((.62, .54, .42, 1), (.52, .54, .52, 1))[i], yaw=30 + 60 * i) for i in range(2)]
    for i in range(3): t.box((-4.18 + .008 * i, 1.40, z + .016 + .034 * i), (.25 - .01 * i, .19, .032), ((.72, .64, .48, 1), (.42, .52, .46, 1), (.34, .42, .40, 1))[i], yaw=(8, 3, 12)[i], ch=.003)
    R.crock(t, -4.36, 1.36, z, r=.06, h=.14, col=(.50, .46, .38, 1)); P.bushy(t, -4.36, 1.36, z + .13, h=.20, r=.13, n=44, seed=9, size=.045, flowers=9, bloom=(.84, .74, .36, 1)); t.lathe([(0, 0), (.05, 0), (.095, .05), (.098, .055), (.088, .055), (.045, .010), (0, .008)], (.42, .48, .56, 1), 22, 'z', (-4.46, 1.58, z)); t.emit()
    braided("Living_Rug", -4.17, 1.68, 2.24, 2.68, (.62, .52, .36, 1)); c = Shape("Living_Carpet", 50)
    with c.at((-4.24, 1.68, .018)): D.carpet(c, 1.72, 1.94, ((.44, .17, .15, 1), (.20, .23, .32, 1), (.68, .54, .34, 1)), seed=7)
    c.emit(); I.make_real_bookcase("Living", XW, 1.69, '+X', w=1.42, h=2.22, d=.31, shelves=5, col=WOODD, seed=4, fill=('mixed', 'mixed', 'books', 'books', 'books'), top_things=(('plant', .25, .0),))
    v = Shape("Bookcase_Plant", 60); a = P.pot(v, -5.22, 2.12, 2.262, r=.08, h=.13); P.pothos(v, -5.20, 2.14, a, r=.07, seed=17, vines=5, fall=1.35, toward=1.2, wide=1.0, size=.085); P.bushy(v, -5.22, 2.12, a, h=.16, r=.14, n=30, seed=3, size=.07); v.emit()
    # an old enamelled ice chest stood on a dead gas heater: what Philip meant to fix next
    s = Shape("Ice_Chest", 40); c = (.50, .50, .47, 1); x0, x1, y0, y1 = -1.90, -1.395, 2.30, 2.97; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for z0, z1, e in ((.03, .515, 0.), (.535, .955, 0.), (.975, 1.06, .012)): s.loft([[(x, y, z) for x, y in _rr(x0 - e + a, x1 + 0 - a, y0 - e + a, y1 + e - a, .035)] for z, a in ((z0, .012), (z0 + .012, 0), (z1 - .014, 0), (z1, .014))], c)
    s.box((xm, ym, .74), (x1 - x0 - .05, y1 - y0 - .05, .46), shade(c, .6), ch=0); s.box((xm, ym, .02), (x1 - x0 - .06, y1 - y0 - .06, .04), IRON, ch=0)
    [s.box((x0 - .004, ym, .66 + .026 * i), (.010, .36, .010), shade(c, .6), ch=.002) for i in range(8)]; s.box((x0 - .018, ym, .965), (.014, .12, .05), (.40, .34, .24, 1), ch=.003); s.emit()
    for i, (y, z, w, h, pc) in enumerate(((2.86, 1.95, .47, .55, 'flower'), (2.35, 2.20, .46, .42, 'landscape'), (2.33, 1.67, .47, .52, 'leaves'), (1.62, 2.08, .50, .48, 'landscape'), (1.58, 1.50, .52, .50, 'boat'))): I.make_framed(f"Gallery_{i}", (PW[0], y, z), '-X', w, h, bar=.030, deep=.024, mat=.06, picture=pc, col=(WOODD, (.50, .38, .22, 1), (.40, .30, .18, 1))[i % 3], seed=i + 20)
    for i, (y, z, w, h, pc) in enumerate(((2.63, 2.01, .28, .33, 'landscape'), (2.66, 1.60, .24, .34, 'landscape'))): I.make_framed(f"Kitchen_Photo_{i}", (PW[1], y, z), '+X', w, h, bar=.026, deep=.02, mat=.03, picture=pc, col=WOODD, seed=i + 60)
    I.make_framed("Sofa_Frame", (-5.24, YS, 1.84), '+Y', .22, .36, bar=.022, deep=.02, mat=.025, picture='landscape', col=WOODD, seed=71)
    a = Shape("Armchair", 50); OL = (.50, .46, .34, 1)
    with a.at((-4.46, 2.64, 0), 92): D.club(a, col=OL, w=.92, d=.90, seed=3, wood=OL, worn=1.05); D.drape(a, -.30, .26, [(.14, .50), (.20, .64), (.28, .82), (.34, .88), (.41, .86), (.47, .70), (.48, .44)], LINEN, seed=8, folds=2, paint=PL, fringe=.04)
    a.emit(); s = Shape("Side_Table", 40); c = WOODD; x, y = -3.75, 3.10
    s.box((x, y, .545), (.50, .48, .034), shade(c, 1.15), ch=.006); [leg(s, x + a_ * .19, y + b_ * .18, .528, c) for a_ in (-1, 1) for b_ in (-1, 1)]; [s.box((x, y + b_ * .18, .47), (.32, .022, .09), c, ch=.003) for b_ in (-1, 1)]; [s.box((x + a_ * .19, y, .47), (.022, .30, .09), c, ch=.003) for a_ in (-1, 1)]; s.box((x, y, .15), (.36, .34, .022), c, ch=.003); s.emit()
    s = Shape("Side_Lamp", 40); D.lamp(s, x - .10, y - .06, .563, h=.46, body=(.44, .34, .26, 1), r=.19); s.box((x - .02, y + .09, .577), (.20, .14, .026), (.60, .52, .40, 1), yaw=12, ch=.003); s.box((x - .02, y + .09, .602), (.17, .12, .022), (.42, .30, .22, 1), yaw=20, ch=.003); s.lathe([(0, 0), (.04, 0), (.042, .12), (.036, .12), (.034, .01), (0, .008)], (.40, .30, .22, 1), 18, 'z', (x - .15, y + .12, .563)); R.crock(s, x - .19, y - .02 + .17, .563, r=.001, h=.002) if False else None
    R.crock(s, x + .16, y - .14, .563, r=.040, h=.09, col=CERAMIC); P.bushy(s, x + .16, y - .14, .65, h=.15, r=.09, n=30, seed=13, size=.035, flowers=7, bloom=(.84, .72, .28, 1)); s.emit()
    d = Shape("Cream_Drum", 40); d.lathe([(0, 0), (.225, 0), (.23, .01), (.23, .36), (.236, .365), (.236, .40), (.22, .415), (0, .42)], (.76, .72, .60, 1), 34, 'z', (-5.07, 4.42, 0)); [d.box((-5.07 + .01 * i, 4.42, .437 + .034 * i), (.20, .29, .032), ((.74, .66, .50, 1), (.56, .42, .30, 1), (.30, .36, .30, 1))[i], yaw=(4, -6, 9)[i], ch=.003) for i in range(3)]; d.emit()
    d = Shape("Dough_Crock", 40); R.crock(d, -5.24, 3.50, 0, r=.085, h=.20, col=CERAMIC, lid=True); d.emit()     # her starter, in the warm corner
    loom()


def loom():
    """an upright tapestry loom against the wall of the living room: two posts on feet, a beam above and below, the warp strung tight"""
    s = Shape("Loom_Frame", 40); c = shade(WOOD, 1.0); x, y0, y1 = -5.14, 2.76, 3.30; ym = (y0 + y1) / 2
    for y in (y0, y1): s.box((x, y, .74), (.07, .07, 1.48), c, ch=.006); s.box((x + .02, y, .03), (.44, .07, .06), c, ch=.008); s.bar((x + .20, y, .06), (x + .02, y, .36), .04, .03, c)
    for z, h in ((1.46, .09), (.34, .08)): s.box((x, ym, z), (.085, y1 - y0 + .10, h), c, ch=.006)
    s.box((x + .045, ym, .98), (.035, y1 - y0 + .04, .045), shade(c, 1.1), ch=.004); s.emit()
    w = Shape("Loom_Warp", 40); n = 30; YN_ = (.70, .62, .46, 1)
    for i in range(n): y = lerp(y0 + .05, y1 - .05, i / (n - 1)); w.rod((x + .012, y, .37), (x + .012, y, 1.43), .0032, YN_, 5)
    w.box((x - .004, ym, .90), (.006, y1 - y0 - .08, 1.04), (.30, .26, .22, 1), ch=0); w.emit()
    k = Shape("Loom_Cloth_Woven", 50); CW_ = ((.72, .62, .42, 1), (.40, .46, .52, 1), (.62, .30, .20, 1), (.80, .74, .60, 1))
    def pic(a, b): u, v = a * 5., b * 4.; q = math.sin(u * 1.1 + 1.7 * math.sin(v * .9)) + math.cos(v * 1.3 + 1.4 * math.sin(u * .7)); return CW_[0] if q > .9 else CW_[2] if q > .2 else CW_[1] if q > -.6 else CW_[3]
    k.cloth(lambda a, b: (x + .018 + .004 * math.sin(a * 9 + b * 5), lerp(y0 + .05, y1 - .05, a), .385 + (.42 + .05 * math.sin(5 * a + 1)) * b), 30, 24, .006, CW_[3], pic); k.emit()
    h = Shape("Loom_Shuttle", 40)
    with h.at((x + .055, ym + .04, 1.008), 90): h.loft([[(x_, r * .9 * math.cos(q), r * .55 * math.sin(q)) for q in [6.2832 * i / 10 for i in range(10)]] for x_, r in ((-.15, .003), (-.11, .016), (-.04, .022), (.04, .022), (.11, .016), (.15, .003))], (.44, .28, .16, 1))
    h.emit()


# ── dining room ────────────────────────────────────────────────────
def dining_room():
    s = Shape("Dining_Table", 40); x0, x1, y0, y1 = 2.94, 4.46, 1.66, 2.60; x, y, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; c = WOODD; g = random.Random(5)
    for i in range(6): s.box((x, y0 + d * (i + .5) / 6, .742), (w - .12, d / 6 - .002, .036), shade(c, g.uniform(1., 1.25)), ch=.005)
    for k in (-1, 1): s.box((x + k * (w / 2 - .03), y, .742), (.06, d, .038), shade(c, 1.1), ch=.006); [(s.box((x + k * (w / 2 - .09), y + q * (d / 2 - .09), .64), (.095, .095, .17), c, ch=.006), s.lathe([(.030, 0), (.046, .03), (.034, .07), (.046, .14), (.052, .34), (.036, .46), (.050, .50), (.036, .55)], c, 16, 'z', (x + k * (w / 2 - .09), y + q * (d / 2 - .09), 0))) for q in (-1, 1)]; s.box((x + k * (w / 2 - .09), y, .665), (.024, d - .26, .11), c, ch=.003); s.box((x, y + k * (d / 2 - .09), .665), (w - .26, .024, .11), c, ch=.003)
    s.emit()
    for i, (cx, cy, yw) in enumerate(((3.32, 2.89, .05), (3.99, 2.88, -.03), (3.48, 1.385, math.pi + .03), (4.02, 1.38, math.pi - .05))): dining_chair(i, cx, cy, math.degrees(yw))
    t = Shape("Dining_Table_Things", 40); z = .762; t.cloth(lambda a, b: (3.88 + (a - .5) * .90, 2.14 + (b - .5) * .46, z + .003 + .0015 * math.sin(a * 20)), 20, 8, .003, (.80, .74, .60, 1)); R.crock(t, 3.84, 2.14, z + .005, r=.085, h=.20, col=CERAMIC); P.bushy(t, 3.84, 2.14, z + .20, h=.28, r=.18, n=70, seed=19, size=.05, flowers=16, bloom=(.86, .80, .56, 1)); t.box((3.36, 2.10, z + .020), (.28, .20, .028), (.80, .74, .60, 1), yaw=12, ch=.003)
    [R.mug(t, x_, y_, z + .016, CERAMIC, yaw=40 * i) for i, (x_, y_) in enumerate(((4.10, 2.28), (3.62, 2.24)))]; [R.plate(t, x_, y_, z + .006, r=.075, col=CERAMIC) for x_, y_ in ((4.10, 2.28), (3.62, 2.24))]; t.emit()
    braided("Dining_Rug", 3.68, 2.26, 2.56, 2.24, (.60, .50, .35, 1), 0., (.50, .26, .22, 1))
    p = Shape("Dining_Pendant", 40); x, y = 4.05, 1.98; CO = (.50, .36, .26, 1); p.lathe([(0, 0), (.07, 0), (.06, -.025), (.014, -.035), (0, -.035)][::-1], IRON, 18, 'z', (x, y, CEIL)); p.rod((x, y, 2.12), (x, y, CEIL - .03), .010, IRON, 8); p.lathe([(.030, 2.12), (.05, 2.09), (.06, 2.03), (.12, 1.99), (.20, 1.91), (.235, 1.84), (.24, 1.84), (.206, 1.915), (.125, 2.00), (.066, 2.045), (.056, 2.10), (.035, 2.13)][::-1], CO, 30, 'z', (x, y, 0), loop=True); p.lathe([(0, 1.855), (.03, 1.86), (.038, 1.885), (.020, 1.93), (.016, 2.0), (.016, 2.05), (.042, 2.07), (.042, 2.12), (0, 2.13)], [(.96, .90, .70, 1)] * 5 + [IRON] * 4, 14, 'z', (x, y, 0)); p.emit()
    hutch(); dry_sink()
    I.make_real_bookcase("Cookbooks", PE[1] + .010, 1.0, '+X', w=1.0, h=1.30, d=.28, shelves=3, col=(.60, .56, .44, 1), seed=8, fill=('books', 'mixed', 'books'), top_things=(('plant', -.3, 0.), ('jar', .1, 0.), ('bowl', .34, 0.)))
    for i, (yy, z, w, h, pc) in enumerate(((.78, 1.78, .30, .24, 'boat'), (1.16, 1.84, .24, .32, 'flower'), (1.50, 1.74, .22, .28, 'bayou'))): I.make_framed(f"Dining_Photo_{i}", (PE[1], yy, z), '+X', w, h, bar=.024, deep=.02, mat=.025, picture=pc, col=(WOODD, (.60, .48, .28, 1))[i % 2], seed=i + 40)


def dining_chair(i, x, y, yaw):
    """a farm chair: a plank seat, square legs with rails, five flat slats under a straight crest"""
    s = Shape(f"Chair_{i}", 40); c = shade(WOODD, (1.05, 1.15, .95, 1.1)[i])
    with s.at((x, y, 0), yaw):
        s.box((0, .01, .445), (.46, .44, .032), shade(c, 1.1), ch=.008)
        for k in (-1, 1): s.box((k * .19, .185, .215), (.045, .045, .43), c, ch=.005); s.bar((k * .19, -.185, 0), (k * .19, -.195, .46), .045, .045, c); s.bar((k * .19, -.195, .44), (k * .185, -.265, .95), .042, .035, c); s.box((k * .19, 0, .20), (.022, .34, .035), c, ch=.003); s.box((k * .19, 0, .385), (.022, .34, .06), c, ch=.003)
        s.box((0, .185, .385), (.34, .022, .06), c, ch=.003); s.box((0, .185, .27), (.34, .022, .035), c, ch=.003); s.box((0, -.185, .25), (.34, .022, .035), c, ch=.003)
        with s.at((0, -.260, .90), 0, roll=0): s.box((0, 0, 0), (.44, .030, .11), c, ch=.006)
        s.box((0, -.215, .575), (.34, .022, .045), c, ch=.004); [s.bar((-.12 + .06 * j, -.217, .59), (-.12 + .06 * j, -.254, .86), .030, .012, c) for j in range(5)]
    s.emit()


def hutch():
    s, g = Shape("Hutch", 40), Shape("Hutch_Glass", 40); c = WOODD
    with s.at((XE - .004, 1.68, 0), -90):                   # its front to -y here; its back on y 0
        w = 1.34
        for k in (-1, 1): s.box((k * (w / 2 - .015), -.24, .47), (.03, .46, .93), c, ch=.004); s.box((k * (w / 2 - .035), -.17, 1.52), (.028, .30, 1.20), c, ch=.004)
        s.box((0, -.235, .05), (w - .04, .44, .08), shade(c, .8), ch=0); s.box((0, -.25, .955), (w + .05, .54, .036), shade(c, 1.1), ch=.009); s.box((0, -.012, 1.5), (w - .05, .016, 1.24), shade(c, .8), ch=0); s.box((0, -.012, .50), (w - .05, .016, .86), shade(c, .8), ch=0)
        R.drawers(s, -w / 2 + .03, 0, .74, .92, -.46, c, metal=IRON); R.drawers(s, 0, w / 2 - .03, .74, .92, -.46, c, metal=IRON); R.cupboard_door(s, -w / 2 + .03, 0, .09, .73, c, -.46, 1, IRON, 3); R.cupboard_door(s, 0, w / 2 - .03, .09, .73, c, -.46, -1, IRON, 4); s.box((0, -.455, .735), (w - .06, .02, .02), c, ch=0)
        for z in (1.345, 1.70): s.box((0, -.16, z), (w - .08, .27, .024), c, ch=.004); s.box((0, -.285, z + .045), (w - .08, .010, .018), c, ch=.002)
        s.box((0, -.18, 2.09), (w + .0, .34, .03), c, ch=.005); s.prism([(0, 2.10), (-.36, 2.10), (-.42, 2.145), (-.42, 2.165), (0, 2.165)], w + .10, c, 'x')
        for j, z in enumerate((1.357, 1.712)):
            for i in range(5): R.plate(s, -.46 + .23 * i, -.06, z, r=.105 + .008 * (i % 2), col=(CERAMIC, (.56, .66, .70, 1), (.76, .62, .42, 1))[(i + j) % 3], tilt=(0, 14))
        for i in range(4): R.mug(s, -.44 + .28 * i, -.20, 1.712, ((.62, .40, .28, 1), CERAMIC, (.40, .50, .50, 1), (.76, .68, .50, 1))[i], r=.036, h=.07, yaw=-30, full=.1, drink=(.3, .26, .22, 1))
        for i in range(6): R.jar(s, -.50 + .105 * i, -.14, .974, r=.040, h=.13, fill=((.66, .20, .16, 1), (.82, .62, .24, 1), (.50, .16, .26, 1))[i % 3], full=.95)
        s.lathe([(0, 0), (.06, 0), (.085, .03), (.09, .09), (.06, .14), (.035, .15), (.034, .16), (0, .165)], (.42, .52, .54, 1), 24, 'z', (.30, -.22, .974)); s.tube([(.385, -.22, .99), (.44, -.22, 1.02), (.47, -.22, 1.06)], [.014, .011, .009], (.42, .52, .54, 1), 8); s.tube([(.215, -.22, 1.03), (.165, -.22, 1.03), (.165, -.22, .97), (.212, -.22, .96)], .008, (.42, .52, .54, 1), 7); s.lathe([(0, 0), (.055, 0), (.11, .07), (.113, .075), (.105, .075), (.05, .012), (0, .01)], CERAMIC, 24, 'z', (.50, -.20, .974))
    s.emit()
    t = Shape("Hutch_Top_Things", 50); z = 2.168; a = P.pot(t, 5.16, 2.12, z, r=.065, h=.10, col=(.56, .42, .30, 1)); P.pothos(t, 5.14, 2.14, a, r=.06, seed=23, vines=5, fall=1.05, toward=1.9, wide=.9, size=.075, lean=.05); P.bushy(t, 5.16, 2.12, a, h=.13, r=.11, n=30, seed=24, size=.06)
    for y, r, h, c in ((1.84, .075, .17, CERAMIC), (1.64, .05, .13, CERAMIC), (1.40, .09, .21, (.58, .36, .24, 1))):
        t.lathe([(0, 0), (r * .7, 0), (r * .75, .01), (r, h * .35), (r * .86, h * .72), (r * .62, h * .86), (r * .72, h), (r * .62, h), (r * .52, h * .86), (r * .5, h * .5), (0, h * .4)], c, 24, 'z', (5.14, y, z)); t.tube([(5.14 - .0, y + r * .68, z + h * .9), (5.14, y + r * 1.35, z + h * .84), (5.14, y + r * 1.4, z + h * .5), (5.14, y + r * .95, z + h * .36)], .009, c, 7)
    t.emit()


def dry_sink():
    """under the south window: a low painted cupboard with a zinc-topped basin and the old pitcher pump"""
    s = Shape("Dry_Sink", 40); c = CREAM; x0, x1, d, h = 2.68, 4.12, .56, .80
    with s.at(((x0 + x1) / 2, YS + .012, 0), 180):
        w = x1 - x0; s.box((0, -d / 2, .44), (w, d, .70), c, ch=.006); s.box((0, -d / 2 - .01, h + .012), (w + .07, d + .05, .036), (.66, .58, .44, 1), ch=.008); [s.box((k * (w / 2 - .05), -d + .05, .05), (.08, .08, .10), c, ch=.006) for k in (-1, 1)]; [s.box((k * (w / 2 - .05), -.05, .05), (.08, .08, .10), c, ch=.006) for k in (-1, 1)]; s.box((0, -d - .004, .12), (w - .10, .016, .05), c, ch=.003)
        R.cupboard_door(s, -w / 2 + .06, 0, .16, .74, c, -d, 1, seed=5, chips=0); R.cupboard_door(s, 0, w / 2 - .06, .16, .74, c, -d, -1, seed=6, chips=0)
        s.box((-.10, -d / 2 - .02, h + .034), (.80, .36, .010), (.60, .60, .57, 1), ch=.003)
        x, y, z = -.02, -.16, h + .030; s.lathe([(.050, 0), (.050, .012), (.030, .02), (.030, .14), (.036, .15), (.036, .22), (.022, .23), (.012, .26), (.016, .28), (0, .29)], IRON, 18, 'z', (x, y, z)); s.tube([(x, y - .02, z + .17), (x, y - .09, z + .185), (x, y - .14, z + .17), (x, y - .15, z + .13)], .013, IRON, 9); s.tube([(x + .01, y, z + .25), (x + .09, y - .01, z + .27), (x + .16, y - .02, z + .20)], .009, IRON, 7)
        for k in (-1, 1): s.lathe([(0, 0), (.045, 0), (.05, .01), (.05, .07), (.042, .07), (.040, .012), (0, .010)], ((.60, .44, .32, 1), CERAMIC)[k > 0], 20, 'z', (k * .34 - .06, -.30, h + .040))
        s.lathe([(0, 0), (.07, 0), (.075, .01), (.06, .12), (.05, .17), (.056, .20), (.048, .20), (.040, .165), (0, .02)], (.46, .47, .46, 1), 22, 'z', (-.50, -.26, h + .030)); s.tube([(-.445, -.26, h + .20), (-.39, -.26, h + .19), (-.39, -.26, h + .09), (-.435, -.26, h + .07)], .007, (.46, .47, .46, 1), 7)
        s.rod((-w / 2 - .055, -.06, h - .06), (-w / 2 - .055, -d + .02, h - .06), .010, IRON, 8); [s.rod((-w / 2, yy, h - .06), (-w / 2 - .055, yy, h - .06), .008, IRON, 7) for yy in (-.08, -d + .04)]
    s.emit(); t = Shape("Dry_Sink_Towel", 40); PL = lambda p, q: D.plaid(p, q, (.74, .66, .54, 1), (.42, .26, .24, 1), (.54, .24, .20, 1)); xx = x0 - .057
    t.cloth(lambda a, b: (xx + (-.016 - .006 * math.sin(a * 12) if b < .62 else .0 if b < .70 else .016), lerp(.30, .58, a) + .008 * math.sin(b * 6), (.36 + .37 * b / .62 if b < .62 else .752 if b < .70 else .745 - (b - .70) * .8)), 14, 20, .004, (.74, .66, .54, 1), PL); t.emit()
    v = Shape("Dining_Sill_Plants", 60)
    for i, x in enumerate((4.06, 3.00, 2.82)): a = P.pot(v, x, YS + .01, .862, r=.058, h=.10); P.bushy(v, x, YS + .01, a, h=.20, r=.10, n=40, seed=50 + i, size=.05)
    v.emit(); v = Shape("Living_Sill_Plants", 60)
    for i, (x, r) in enumerate(((-3.60, .06), (-3.84, .065), (-4.04, .045), (-4.47, .055), (-4.74, .07))): a = P.pot(v, x, YS + .02, 1.182, r=r, h=r * 1.7); (P.pothos(v, x, YS + .05, a, r=.05, seed=61, vines=5, fall=.34, toward=1.5708, wide=1.2, size=.07, lean=.04) if i == 0 else P.bushy(v, x, YS + .03, a, h=.22 if i != 2 else .10, r=.11, n=44, seed=60 + i, size=.055))
    v.emit()


# ── the back hall ──────────────────────────────────────────────────
def back_hall():
    """north of the kitchen: the tapestry, the stair to the room upstairs, a shut door, and at the end the back door, hooked, bolted and chained"""
    x0, x1, y0, y1 = 3.30, 5.20, 7.32, 12.02; PL = (.76, .71, .57, 1); BACK = (3.44, 4.24, 0., 2.06); wn = (10.25, 10.95, 1.0, 2.1); BR = (.42, .30, .20, 1); c_ = (.80, .77, .67, 1); s = Shape("Back_Hall_Walls", 40)
    for k, at, a, b, t, hs in (('W', x0, y0, y1, .15, [wn]), ('E', x1, -y1, -y0, .15, []), ('S', y0, -x1, -x0, .02, [neg(HALL)]), ('N', y1, x0, x1, .15, [BACK])):
        with W.on_wall(s, k, at): e = .15 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.3, CEIL + .1 if k != 'E' else 5.2, t, PL, [quad(h) for h in hs])
    s.emit(); b = Shape("Back_Hall_Trim", 40)
    for k, at, a, e, cut in (('W', x0, y0, y1, ()), ('E', x1, -y1, -y0, [(-8.56, -7.56)]), ('S', y0, -x1, -x0, [(-HALL[1] - .1, -HALL[0] + .1)]), ('N', y1, x0, x1, [(BACK[0] - .1, BACK[1] + .1)])):
        with W.on_wall(b, k, at): [b.box(((p + q) / 2, -.011, .078), (q - p, .022, .156), BR, ch=.004) for p, q in R.free(a, e, cut)]
    with W.on_wall(b, 'S', y0): R.casing(b, *neg(HALL), c_, y=0., seed=7)
    b.emit(); f = Shape("Back_Hall_Floor", 40); g = random.Random(7); n = 15
    for i in range(n): x = lerp(x0, x1, (i + .5) / n); ys = [y0, lerp(y0, y1, g.uniform(.3, .7)), y1]; [f.box((x, (p + q) / 2, -.017), ((x1 - x0) / n - .006, q - p - .004, .034), shade(PINE, g.uniform(.80, 1.05)), ch=.003) for p, q in zip(ys, ys[1:])]
    f.box(((x0 + x1) / 2, (y0 + y1) / 2, -.13), (x1 - x0 + .2, y1 - y0 + .2, .18), WOODD, ch=0); f.box((3.95, 7.21, -.006), (.90, .26, .034), shade(WOOD, 1.1), ch=.006); f.emit()
    c = Shape("Back_Hall_Ceiling", 40); sx = 4.32; ys = 8.72
    c.box(((x0 + sx) / 2, (y0 + y1) / 2, CEIL + .06), (sx - x0, y1 - y0, .12), (.72, .66, .54, 1), ch=0); c.box(((sx + x1) / 2, (y0 + 8.97) / 2, CEIL + .06), (x1 - sx, 8.97 - y0, .12), (.72, .66, .54, 1), ch=0)
    c.box(((sx + x1) / 2, 10.52, 5.1), (1.2, 3.4, .12), (.66, .60, .50, 1), ch=0); c.box((sx - .05, 10.52, 3.9), (.10, 3.4, 2.3), shade(PL, .9), ch=0); c.box(((sx + x1) / 2, 8.92, 3.9), (1.0, .10, 2.3), shade(PL, .85), ch=0); c.box(((sx + x1) / 2, 12.08, 3.9), (1.1, .12, 2.4), shade(PL, .8), ch=0); c.emit()
    st = Shape("Back_Hall_Stair", 40); n = 13; rise = (CEIL + .18) / n; run = 3.25 / n; cst = (.44, .31, .20, 1)
    for i in range(n): y = ys + run * i; st.box(((sx + x1) / 2, y + run / 2 - .01, rise * (i + 1) - .018), (x1 - sx, run + .03, .036), shade(cst, 1.05 + .03 * (i % 3)), ch=.007); st.box(((sx + x1) / 2, y + .012, rise * (i + .5) - .01), (x1 - sx - .02, .018, rise), (.78, .74, .62, 1), ch=0)
    st.prism([(ys, 0), (ys + run * n, rise * n), (ys + run * n, rise * n - .30), (ys + .34, 0)], .035, (.78, .74, .62, 1), 'x', (sx - .005, 0, .06)); st.prism([(ys + .02, 0), (ys + run * n, 0), (ys + run * n, rise * n - .2)], .03, shade(PL, .95), 'x', (sx + .02, 0, 0))
    st.box((sx, ys - .03, .55), (.085, .085, 1.10), cst, ch=.008); st.lump((sx, ys - .03, 1.14), .052, cst, noise=0, n=12, m=8); st.bar((sx, ys - .03, .98), (sx, ys + run * 11, .98 + rise * 11 - .05), .055, .05, shade(cst, 1.1))
    for i in range(11): y = ys + run * (i + .5); st.lathe([(.011, 0), (.016, .1), (.010, .2), (.017, .45), (.010, .7), (.014, .84)], (.80, .76, .66, 1), 8, 'z', (sx, y, rise * (i + 1)))
    st.emit()
    # the tapestry: bands that curl into one another and are nothing you could name
    t = Shape("Hall_Tapestry", 50); CC = ((.34, .26, .36, 1), (.60, .30, .22, 1), (.72, .60, .38, 1), (.30, .40, .44, 1), (.20, .18, .24, 1)); w, h = .98, 1.36
    def pic(a, b):
        u, v = a * 6.2, b * 8.6; q = math.sin(u + 1.9 * math.sin(v * .55 + .6)) + math.sin(v * .9 + 1.7 * math.cos(u * .8)) + .6 * math.sin(1.3 * (u - v)); return CC[4] if q > 1.5 else CC[1] if q > .7 else CC[2] if q > 0. else CC[3] if q > -.9 else CC[0]
    with W.on_wall(t, 'W', x0):
        u = 9.05; t.cloth(lambda a, b: (u + (a - .5) * w * (1 + .012 * math.sin(b * 6)), -.030 - .010 * math.sin(a * 9 + b * 2) * (1 - b) - .004 * (pic(a, b) in (CC[1], CC[2])), .72 + h * b), 46, 60, .010, CC[0], pic); t.rod((u - w / 2 - .07, -.030, .72 + h + .012), (u + w / 2 + .07, -.030, .72 + h + .012), .016, (.60, .54, .46, 1), 10); t.tube([(u - .45, -.03, 2.10), (u, -.012, 2.26), (u + .45, -.03, 2.10)], .004, (.60, .50, .34, 1), 5); [t.tube([(u - w / 2 + w * (i + .5) / 44, -.030, .725), (u - w / 2 + w * (i + .5) / 44 + .008 * math.sin(i * 2.), -.032, .725 - .07 - .02 * (i % 3))], [.004, .002], CC[i // 3 % 4], 5) for i in range(44)]
    t.emit(); d, g = Shape("Back_Hall_Door", 40), Shape("Back_Hall_Door_Glass", 40)   # the spare room, shut, in the east wall before the stair
    with W.on_wall(d, 'E', x1): R.casing(d, -8.46, -7.66, 0, 2.02, c_, y=0.)
    with d.at((x1 - .02, 8.46, .01), -90): R.panel_door(d, .80, 2.0, (.76, .72, .60, 1), t=.04, seed=12)
    d.emit(); d = Shape("Back_Door", 40)
    with W.on_wall(d, 'N', y1): R.frame(d, *BACK, 0., .15, .03, c_, foot=False); R.casing(d, *BACK, c_, y=0., seed=5); d.box((3.84, .08, .008), (.80, .20, .028), shade(WOOD, .9), ch=.006)
    with d.at((3.472, y1 + .055, .012), 0), g.at((3.472, y1 + .055, .012), 0):
        R.panel_door(d, .736, 2.01, (.42, .46, .36, 1), g=g, glazed=(.50, .92), rows=((.10, .42),), seed=5, chips=18); [d.box((.368 + u, -.016, 1.42), (.018, .018, .80), (.45, .49, .39, 1), ch=.002) for u in (-.09, .09)]; [d.box((.368, -.016, z), (.52, .018, .018), (.45, .49, .39, 1), ch=.002) for z in (1.28, 1.56)]
        d.box((.58, -.030, 1.56), (.20, .014, .045), R.STEEL, ch=.003); d.rod((.48, -.044, 1.56), (.72, -.044, 1.56), .007, R.STEEL, 8); d.tube([(.54, -.044, 1.56), (.54, -.070, 1.55)], .006, R.STEEL, 6); d.box((.58, -.030, .30), (.20, .014, .045), IRON, ch=.003); d.rod((.48, -.044, .30), (.72, -.044, .30), .007, IRON, 8)
        d.tube([(.66, -.026, 1.80), (.64, -.05, 1.76), (.70, -.06, 1.73), (.75, -.05, 1.78), (.76, -.03, 1.82)], .006, R.BRASS, 6)
    d.emit(); g.emit(); w_, g_ = Shape("Back_Hall_Window", 40), Shape("Back_Hall_Window_Glass", 40)
    with W.on_wall(w_, 'W', x0), W.on_wall(g_, 'W', x0): R.sash(w_, g_, *wn, 0., .15, c_, (2, 2), (1, 1)); R.casing(w_, *wn, c_, y=0., sill=.06)
    w_.emit(); g_.emit(); braided("Back_Hall_Runner", 3.80, 9.35, .66, 3.0, (.46, .36, .30, 1), 0., (.34, .36, .40, 1))
    l = Shape("Back_Hall_Lamp", 40); l.lathe([(0, -.15), (.05, -.145), (.085, -.10), (.09, -.06), (.06, -.03), (.06, 0), (0, 0)], [(.92, .86, .70, 1)] * 4 + [R.BRASS] * 3, 20, 'z', (3.8, 8.7, CEIL)); l.emit()
    # what stays by a back door: boots, a shirt on a peg, her hat
    from _props.deep_ramos import boot
    from _props.deep_in import Solid
    S = Solid(); [boot(S, x, y, 0., yw, (.24, .30, .24, 1), side=k, slump=.1) for x, y, yw, k in ((3.44, 7.60, .2, -1), (3.60, 7.58, .05, 1))]; S.emit("Garden_Boots")
    I.make_coat_hooks("Back", (3.30, 7.92, 1.74), '+X', w=.70, hooks=4, col=WOOD, hang=(('shirt', 0, 0), ('shirt', 2, 2)), seed=4)
    h = Shape("Straw_Hat", 40)
    with h.at((4.82, 7.395, 1.66), 180):
        with h.at((0, 0, 0), 0, roll=90): h.lathe([(.0, .10), (.05, .10), (.088, .085), (.10, .03), (.105, .012), (.20, .0), (.21, -.004), (.20, -.008), (.10, .004), (.09, .07), (0, .09)], (.76, .64, .40, 1), 28); h.lathe([(.1005, .016), (.106, .016), (.102, .040), (.097, .040)], (.44, .26, .20, 1), 28, loop=True)
    h.emit()


# ── outside ────────────────────────────────────────────────────────
GR = -.46                                                 # the lawn round the house
def house_outside():
    g = random.Random(9); col, tr = (.70, .70, .60, 1), (.82, .80, .72, 1); s = lambda fr, x, y: O.Shape(O._house_frame(x, y, GR, fr)); H = CEIL + .25 - GR; hz = lambda z: z - GR
    def holes(L): return [((a + b) / 2, hz(z0), b - a, z1 - z0) for a, b, z0, z1 in L]
    def trimmed(F, L):
        for a, b, z0, z1 in L: F.box(a - .09, a, 0, .03, hz(z0) - .02, hz(z1) + .10, tr, skip=('-v',)); F.box(b, b + .09, 0, .03, hz(z0) - .02, hz(z1) + .10, tr, skip=('-v',)); F.box(a - .11, b + .11, 0, .045, hz(z1), hz(z1) + .11, tr, skip=('-v',)); (F.box(a - .12, b + .12, -.0, .09, hz(z0) - .05, hz(z0), tr, skip=('-v',)) if z0 > .1 else None)
    S_ = [LIVW, DINW, (FRONT[0], FRONT[1], 0., 2.46)]; F = s('-Y', 0., YS - .2); O._wall(F, XW - .2, XE + .2, .34, H, holes(S_), 'siding', col, 2, g); trimmed(F, S_); F.box(XW - .2, XE + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_S")
    N_ = [(-SINKW[1], -SINKW[0], SINKW[2], SINKW[3])]; F = s('+Y', 0., YN + .2); O._wall(F, -3.15, -XW + .2, .34, H, holes(N_), 'siding', col, 2, g); trimmed(F, N_); F.box(-3.15, -XW + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_N")
    F = s('-X', XW - .2, 0.); O._wall(F, -YN - .2, -YS + .2, .34, H, [], 'siding', col, 1, g); O._gable_wall(F.sub(lambda q: (q[0] - 3.6, q[1], q[2])), 3.7, H, .62, 'siding', col, 1); F.box(-YN - .2, -YS + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_W")
    E_ = [EASTW]; F = s('+X', XE + .2, 0.); O._wall(F, YS - .2, YN + .2, .34, H, holes(E_), 'siding', col, 2, g); trimmed(F, E_); O._gable_wall(F.sub(lambda q: (q[0] + 3.6, q[1], q[2])), 3.7, H, .62, 'siding', col, 1); F.box(YS - .2, YN + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_E")
    F = O.Shape(lambda q: (q[1], 3.6 + q[0], GR + q[2])); O._roof_gable(F, 3.7, H, .62, XW - .2, XE + .2, (.36, .35, .34, 1), 2, e=.45, gut=True); F.emit("Out_Roof")
    # the wing with the hall and the stair
    wc = (.62, .58, .50, 1); W1 = 5.0 - GR; wx0, wx1, wy0, wy1 = 3.15, 6.90, 7.30, 12.17; F = s('-Y', 0., wy0); O._wall(F, wx0, XE + .2, H, W1, [], 'siding', wc, 1, g); O._wall(F, XE + .2, wx1, .0, W1, [], 'siding', wc, 1, g); F.emit("Out_Wing_S"); F = s('+X', wx1, 0.); O._wall(F, wy0, wy1, .0, W1, [(8.9, hz(1.1), .8, 1.0), (10.4, hz(3.5), .8, 1.0)], 'siding', wc, 1, g); F.emit("Out_Wing_E")
    bd = [(-4.24, -3.44, 0., 2.06)]; F = s('+Y', 0., wy1); O._wall(F, -wx1, -wx0, 0., W1, holes(bd) + [(-5.9, hz(3.5), .70, 1.0)], 'siding', wc, 2, g); trimmed(F, bd); F.emit("Out_Wing_N"); wb = [(-10.95, -10.25, 1.0, 2.1)]; F = s('-X', wx0, 0.); O._wall(F, -wy1, -wy0, 0., W1, holes(wb), 'siding', wc, 2, g); trimmed(F, wb); F.emit("Out_Wing_W")
    r = Shape("Out_Wing_Roof", 40); r.prism([(wx0 - .35, 5.05), (wx1 + .35, 5.55), (wx1 + .35, 5.67), (wx0 - .35, 5.17)], wy1 - wy0 + .7, (.36, .35, .34, 1), 'y', (0, (wy0 + wy1) / 2, 0)); r.box(((wx0 + wx1) / 2, (wy0 + wy1) / 2, 5.02), (wx1 - wx0, wy1 - wy0, .06), (.5, .46, .4, 1), ch=0)
    [r.box(((wx0 + wx1) / 2, yy, 5.14), (wx1 - wx0, .05, .22), wc, ch=0) for yy in (wy0 + .03, wy1 - .03)]; [r.box((wx1 - .03, yy, 2.3), (.02, .8, 1.), (.20, .22, .24, 1), ch=0) for yy in ()]; r.emit(); pn = Shape("Out_Wing_Panes", 40)     # the rooms behind these two are not built: blinds down
    for a, b_, w_, h_, k in ((wx1 - .06, 8.9, 1.6, .8, 0), (wx1 - .06, 10.4, 4.0, .8, 0), (5.9, wy1 - .06, 4.0, .7, 1)): pn.box((a, b_, w_) , (.02, h_ + .05, 1.05) if not k else (h_ + .05, .02, 1.05), (.70, .66, .54, 1), ch=0)
    pn.emit()
    # the front porch: posts from four different places, a prop under one end, three steps
    p = Shape("Porch", 40); PB = (.54, .46, .36, 1); q = random.Random(4); n = 42
    for i in range(n): x = -2.9 + 5.8 * (i + .5) / n; p.box((x, -1.42, -.018 + q.uniform(-.002, .002)), (5.8 / n - .008, 2.55 + q.uniform(0, .05), .034), shade(PB, q.uniform(.82, 1.14)), ch=.003)
    p.box((0, -2.66, -.14), (5.84, .035, .20), shade(PB, .8), ch=.005); p.box((0, -1.42, -.10), (5.7, 2.4, .11), WOODD, ch=0); [p.box((x, y, GR / 2 - .1), (.22, .22, -GR + .1), (.52, .50, .46, 1), ch=.01) for x in (-2.7, -.95, .95, 2.7) for y in (-2.5, -.5)]
    for i in range(3): p.box((0, -2.84 - .30 * i, -.115 * (i + 1) - .018), (1.64, .33, .038), shade(PB, (1., .9, 1.08)[i]), ch=.006); p.box((0, -2.70 - .30 * i, -.115 * (i + 1) + .05), (1.56, .02, .10), shade(PB, .75), ch=0)
    for k in (-1, 1): p.prism([(-2.66, -.06), (-3.62, -.42), (-3.62, GR - .05), (-2.66, GR - .05)], .04, shade(PB, .8), 'x', (k * .80, 0, 0))
    R.beam(p, (-2.9, -2.50, 2.42), (2.9, -2.50, 2.42), .14, .17, shade(WOOD, .9), 51); R.beam(p, (-2.62, -2.50, 0), (-2.62, -2.50, 2.34), .14, .14, shade(WOOD, 1.1), 52); R.beam(p, (-.92, -2.50, 0), (-.92, -2.50, 2.34), .12, .12, WOOD, 53); p.lathe([(.09, 0), (.095, .05), (.07, .09), (.055, .16), (.075, .5), (.078, .9), (.055, 1.5), (.05, 2.0), (.07, 2.1), (.055, 2.16), (.08, 2.24), (.09, 2.34)], (.78, .76, .68, 1), 18, 'z', (.92, -2.50, 0)); R.beam(p, (2.60, -2.50, 0), (2.63, -2.50, 2.34), .13, .13, shade(WOOD, .8), 54); p.bar((2.0, -2.46, 0.), (2.52, -2.50, 1.5), .09, .05, (.66, .54, .36, 1))
    for a, b in ((-2.55, -.99), (.99, 2.53)): p.bar((a, -2.50, .84), (b, -2.50, .84), .07, .05, shade(PB, 1.1)); p.bar((a, -2.50, .12), (b, -2.50, .12), .05, .05, PB); [p.box((lerp(a, b, (i + .5) / 11), -2.50, .48), (.03, .03, .70), shade(PB, q.uniform(.85, 1.15)), ch=.003) for i in range(11)]
    p.emit(); r = Shape("Porch_Roof", 40); [r.prism([(-2.95, 2.50), (-.05, 2.98), (-.05, 3.02), (-2.95, 2.54)], .30, shade((.44, .40, .37, 1), q.uniform(.85, 1.12)), 'x', (-2.9 + .29 * (i + .5), 0, .004 * (i % 2))) for i in range(20)]; [r.bar((-2.75 + .55 * i, -2.85, 2.46), (-2.75 + .55 * i, -.1, 2.92), .05, .10, WOOD) for i in range(11)]; r.emit()
    f = Shape("Porch_Things", 50)                         # a rocker's worth of room: a bench swing waiting for its second chain, pots, kindling
    for i, (x, h) in enumerate(((-2.25, .26), (-1.85, .20), (2.2, .24))): a = P.pot(f, x, -.45, 0., r=.13 - .01 * i, h=h); P.bushy(f, x, -.45, a, h=.30, r=.20, n=44, seed=20 + i, size=.07, flowers=7 if i != 1 else 0, bloom=((.72, .24, .20, 1), (.80, .62, .24, 1), (.78, .70, .76, 1))[i])
    for i in range(18): f.rod((1.30 + .11 * (i % 6) , -.34, .06 + .105 * (i // 6)), (1.30 + .11 * (i % 6) + .01, -.78, .06 + .105 * (i // 6)), .050, shade((.46, .36, .26, 1), q.uniform(.8, 1.2)), 8)
    f.emit(); I.make_real_chair("Porch_Chair", -1.25, -.75, -.25, col=(.50, .54, .48, 1), cushion=False, seed=9)


def back_step():
    had = set(bpy.data.objects); p = Shape("Back_Step", 40); PB = (.50, .43, .34, 1)
    for i in range(9): p.box((-4.30, 7.38 + .13 * i, -.05), (1.5, .122, .034), shade(PB, .85 + .04 * (i * 5 % 7)), ch=.003)
    p.box((-4.30, 7.95, -.15), (1.46, 1.2, .16), WOODD, ch=0); [p.box((-4.30 + a * .62, 7.95 + b * .45, GR / 2 - .1), (.12, .12, .42), WOODD, ch=0) for a in (-1, 1) for b in (-1, 1)]
    for i in range(2): p.box((-4.30, 8.68 + .28 * i, -.19 - .135 * i), (1.3, .30, .04), shade(PB, .9), ch=.005); p.box((-4.30, 8.56 + .28 * i, -.27 - .135 * i), (1.24, .02, .14), shade(PB, .7), ch=0)
    for k in (-1, 1): p.box((-4.30 + k * .70, 8.48, .38), (.07, .07, .84), PB, ch=.005); p.bar((-4.30 + k * .70, 7.34, .78), (-4.30 + k * .70, 8.52, .78), .06, .04, shade(PB, 1.1)); p.bar((-4.30 + k * .70, 7.34, .36), (-4.30 + k * .70, 8.52, .36), .05, .03, PB)
    p.emit(); R_ = Shape("Back_Step_Roof", 40); [R_.bar((x, 7.3, 2.62), (x, 8.45, 2.30), .05, .08, WOOD) for x in (-5.05, -4.3, -3.55)]; R_.prism([(7.28, 2.68), (8.56, 2.33), (8.56, 2.36), (7.28, 2.71)], 1.8, (.46, .40, .36, 1), 'x', (-4.30, 0, 0)); [R_.bar((x, 7.32, 1.9), (x, 8.2, 2.36), .05, .05, WOOD) for x in (-5.05, -3.55)]; R_.emit()
    for o_ in bpy.data.objects:
        if o_.type == 'MESH' and o_ not in had:
            for v in o_.data.vertices: v.co.x += 8.14; v.co.y += 4.87


def garden():
    """under the kitchen window: her beds, the seedlings on their sticks, the cedar gate Doug hung, the shed, the line"""
    g = random.Random(21); s = Shape("Garden_Beds", 50); v = Shape("Garden_Seedlings", 60); SOIL = (.26, .19, .13, 1); CED = (.56, .38, .24, 1)
    for i, (x0, x1, y0, y1) in enumerate(((-3.1, -.9, 8.5, 9.6), (-3.1, -.9, 10.5, 11.6), (.1, 2.5, 8.5, 9.6), (.1, 2.5, 10.5, 11.6))):
        for a, b, w, d in (((x0 + x1) / 2, y0, x1 - x0 + .08, .05), ((x0 + x1) / 2, y1, x1 - x0 + .08, .05), (x0, (y0 + y1) / 2, .05, y1 - y0), (x1, (y0 + y1) / 2, .05, y1 - y0)): s.box((a, b, GR + .15), (w, d, .36), shade(CED, g.uniform(.8, 1.1)), ch=.006)
        s.cloth(lambda a, b, x0=x0, x1=x1, y0=y0, y1=y1, i=i: (lerp(x0 + .03, x1 - .03, a), lerp(y0 + .03, y1 - .03, b), GR + .27 + .035 * noise(a * 9, b * 5, i) + .02 * math.cos(b * 18.8)), 16, 10, .05, SOIL, lambda a, b: shade(SOIL, .85 + .3 * noise(a * 20, b * 12, 3)))
        for j in range(6 if i < 2 else 5):
            for k in range(2):
                x, y, z = lerp(x0 + .25, x1 - .25, j / (5 if i < 2 else 4)), lerp(y0 + .28, y1 - .28, k), GR + .29
                if i < 2: s.rod((x + .05, y, z - .1), (x + .05, y, z + .75), .008, (.68, .56, .36, 1), 6); h = g.uniform(.20, .34); v.tube([(x, y, z), (x + .012, y, z + h * .5), (x + .02, y, z + h)], .006, (.40, .52, .26, 1), 5); [P.leaf(v, (x + .01, y, z + h * (.35 + .09 * m)), m * 2.3 + j, .12, .055, ((.28, .46, .17, 1), (.34, .52, .20, 1))[m % 2], up=.4, droop=1.0) for m in range(8)]
                else: [P.leaf(v, (x, y, z), m * .9 + j, g.uniform(.16, .26), .09, ((.30, .44, .20, 1), (.42, .50, .24, 1), (.36, .30, .26, 1))[(i + j) % 3], up=.9, droop=1.1) for m in range(9)]
    s.emit(); v.emit()
    f = Shape("Garden_Fence", 40); L = ((-8.6, 7.6, -8.6, 15.2), (-8.6, 15.2, 9.4, 15.2), (9.4, 15.2, 9.4, 9.9))
    for x0, y0, x1, y1 in L:
        D_ = math.hypot(x1 - x0, y1 - y0); n = int(D_ / .15); ya = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(n):
            t = (i + .5) / n; x, y = lerp(x0, x1, t), lerp(y0, y1, t)
            if y0 == y1 == 15.2 and -1.1 < x < .5: continue
            f.box((x, y, GR + .72 + g.uniform(-.03, .03)), (.13, .022, 1.44), shade((.50, .44, .36, 1), g.uniform(.75, 1.15)), yaw=ya, pitch=g.uniform(-1.5, 1.5), ch=0)
        for z in (.35, 1.1): f.bar((x0, y0 + .03, GR + z), (x1, y1 + .03, GR + z), .035, .09, (.44, .38, .30, 1))
    f.emit(); t = Shape("Cedar_Gate", 40)                  # 2018: still hanging true
    for x in (-1.20, .60): t.box((x, 15.2, GR + .95), (.15, .15, 1.95), CED, ch=.012); t.lathe([(.0, .12), (.02, .11), (.10, .02), (.11, 0), (0, 0)][::-1], CED, 4, 'z', (x, 15.2, GR + 1.92))
    for i in range(10): x = -1.05 + .165 * i; h = 1.35 + .28 * math.sin(math.pi * (i + .5) / 10); t.box((x + .0, 15.2, GR + .08 + h / 2), (.155, .026, h), shade(CED, .92 + .05 * (i % 4)), ch=.004)
    for z in (.30, 1.25): t.box((-.30, 15.16, GR + z), (1.62, .04, .11), shade(CED, .9), ch=.006)
    t.bar((-1.05, 15.155, GR + .36), (.45, 15.155, GR + 1.20), .10, .035, shade(CED, .9)); [t.box((-1.02, 15.13, GR + z), (.34, .012, .05), IRON, ch=.003) for z in (.30, 1.25)]; t.tube([(.42, 15.13, GR + 1.02), (.42, 15.08, GR + 1.05), (.52, 15.08, GR + 1.05), (.60, 15.11, GR + 1.03)], .010, IRON, 7); t.emit()
    K.shed("Philips_Shed", 8.15, 13.2, '-X', w=2.6, d=2.2, col=(.50, .44, .36, 1), z0=GR, seed=3)
    c = Shape("Clothes_Line", 50)
    for x in (-7.6, -3.9): c.box((x, 12.6, GR + 1.05), (.09, .09, 2.1), (.48, .42, .34, 1), ch=.006); c.box((x, 12.6, GR + 1.98), (.08, .9, .07), (.48, .42, .34, 1), ch=.006)
    for y in (12.3, 12.9): c.tube([(-7.6, y, GR + 2.0), (-5.75, y, GR + 1.92), (-3.9, y, GR + 2.0)], .007, (.80, .78, .70, 1), 5)
    for i, (x, w, h, q) in enumerate(((-7.0, .9, .95, (.84, .80, .70, 1)), (-5.9, .55, .70, (.48, .56, .62, 1)), (-5.1, .5, .62, (.66, .36, .28, 1)))): c.cloth(lambda a, b, x=x, w=w, h=h: (x + w * a, 12.3 + .05 * math.sin(7 * a + 3 * b) * (1 - b), GR + 1.925 - h * (1 - b)), 14, 10, .006, q)
    c.emit(); w = Shape("Garden_Things", 50); w.lathe([(0, 0), (.27, 0), (.29, .02), (.31, .75), (.32, .80), (.30, .80), (.28, .05), (0, .04)], (.36, .42, .40, 1), 24, 'z', (2.72, 7.72, GR)); w.lathe([(0, .70), (.295, .70), (.295, .705), (0, .705)], (.30, .36, .36, 1), 24, 'z', (2.72, 7.72, GR)); w.tube([(2.72, 7.48, 2.7), (2.72, 7.42, 2.5), (2.72, 7.42, .8), (2.72, 7.60, .6)], .045, (.62, .62, .58, 1), 9)
    with w.at((-.15, 9.9, GR), 35): w.loft([[(-.34, -.20, .34), (.30, -.22, .30), (.30, .22, .30), (-.34, .20, .34)], [(-.42, -.28, .58), (.46, -.30, .52), (.46, .30, .52), (-.42, .28, .58)]], (.34, .44, .36, 1)); w.wheel((.52, 0, .19), .19, .07, n=18); [w.bar((-1.05, k * .28, .50), (.52, k * .05, .20), .04, .035, (.56, .44, .30, 1)) for k in (-1, 1)]; [w.bar((-.30, k * .22, .36), (-.34, k * .24, .0), .03, .03, IRON) for k in (-1, 1)]; w.lump((0, 0, .52), .26, (.30, .22, .15, 1), k=.5, noise=.2, seed=2, n=14, m=8)
    w.tube([(1.3 + .20 * math.cos(a), 7.62 + .16 * math.sin(a), GR + .03 + .006 * a) for a in [i * .45 for i in range(56)]], .013, (.26, .44, .30, 1), 6); w.emit()
    s = Shape("Garden_Path", 50)
    for i in range(16): s.lump((-.40 + .12 * math.sin(i * 1.9), 7.85 + .46 * i, GR - .005), .24, shade((.56, .53, .47, 1), g.uniform(.85, 1.12)), k=.16, noise=.16, seed=i, n=10, m=4)
    s.emit(); b = Shape("Garden_Bushes", 60)
    for i, (x, y, r, h) in enumerate(((-7.9, 8.7, .7, 1.2), (-7.9, 10.2, .6, 1.0), (5.6, 14.5, .7, 1.1), (2.6, 14.6, .7, 1.1), (-6.0, 14.4, .9, 1.5), (-3.0, 14.6, .7, 1.2), (8.5, 10.2, .7, 1.2), (-6.3, 7.8, .5, .7), (7.6, 6.6, .5, .8), (7.9, 5.4, .42, .7))): K.bush(b, x, y, GR, r, h, seed=i, flowers=(None, (.80, .76, .70, 1), (.70, .34, .40, 1))[i % 3])
    for i, (x, y) in enumerate(((-4.9, -.55), (-4.1, -.5), (-3.4, -.55), (3.4, -.5), (4.2, -.55), (5.0, -.5))): K.bush(b, x, y, GR, .42, .75, seed=i + 30, flowers=(None, (.72, .30, .28, 1))[i % 2])
    b.emit()


def street():
    """Graustark round them, and where it stops. Everything here is made with the road at 0 and then goes down to it"""
    had = set(bpy.data.objects); T_ = K.Town("Out_Town", -150., 58., -120., 110.); L = lambda **k: dict(k); KR = K.ROOFS; KN, KF = -9.1 , -16.6
    home = T_.block("Out_Home", -46., 50., KN, 62., detail=1, seed=3, cell=1.9, lots={'S': [L(at=-36.5, wall=K.WALLS[1], roof=KR[2], car='L', w=10.5, fence='picket', turned=True), L(at=-18.5, wall=K.WALLS[3], roof=KR[0], car='L', w=10.5, fence=None, detail=2, lit=()), L(at=0., house=None, car=None, width=30., dips=((1.9, 5.5),)), L(at=23.5, wall=K.WALLS[5], roof=KR[1], car='R', w=11., fence='hedge', detail=2, hip=True), L(at=38.5, wall=K.WALLS[6], roof=KR[3], car='L', w=10., fence=None)],
        'N': [L(at=a, wall=K.WALLS[(i * 2) % 7], roof=KR[i % 4], car='LR'[i % 2], w=10.5, detail=0) for i, a in enumerate((-36., -18., 0., 19., 37.))]})
    across = T_.block("Out_Across", -46., 50., -72., KF, detail=1, seed=5, cell=2.2, lots={'N': [L(at=-37., wall=K.WALLS[4], roof=KR[1], car='R', w=10.5), L(at=-19., wall=K.WALLS[0], roof=KR[3], car='L', w=11., fence='picket', detail=2), L(at=-.5, wall=K.WALLS[2], roof=KR[0], car='R', w=11.4, fence=None, detail=2, hip=True), L(at=18.5, wall=K.WALLS[6], roof=KR[2], car='L', w=10.5, fence='mesh', detail=2), L(at=37., wall=K.WALLS[3], roof=KR[1], car='R', w=10.5)], 'S': [L(at=a, wall=K.WALLS[(i * 3) % 7], roof=KR[i % 4], car=None, w=10.5, detail=0) for i, a in enumerate((-34., -14., 8., 30.))]})
    for j, (a, b) in enumerate(((KN, 62.), (-72., KF))): T_.block(f"Out_West_{j}", -120., -53.5, a, b, detail=0, seed=11 + j, cell=5., lots={('S' if j == 0 else 'N'): [L(at=c, wall=K.WALLS[(i + j) % 7], roof=KR[i % 4], car='L', w=10.5, detail=0) for i, c in enumerate((-64., -83., -102.))]})
    K.VOID[:] = [lambda x, y, z: -6.2 < x < 7.4 and -3.4 < y < 13.8 and z < 9.]
    T_.build(cracks=[(-4., -12., 15, 6), (6., -13.5, -8, 7), (16., -11.5, 30, 5), (30., -13., 80, 5), (44., -12.5, 60, 7), (50., -14., 100, 6)])
    import bmesh                                         # the house stands in its own ground, not on the grass
    for nm in ("Out_Town_Lawns",):
        me = bpy.data.objects[nm].data; bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (-5.3 < f.calc_center_median().x < 5.3 and .8 < f.calc_center_median().y < 6.5) or (3.3 < f.calc_center_median().x < 6.7 and 5. < f.calc_center_median().y < 12.)], context='FACES'); bm.to_mesh(me); bm.free()
    g = random.Random(31); d = Shape("Gravel_Drive", 60); GV = (.56, .52, .45, 1)      # crushed stone from the walk to the steps and the turning place by the house
    out_ = [(1.75, -6.62), (5.55, -6.62), (5.9, -5.4), (5.9, -4.2), (5.3, -3.45), (1.5, -3.50), (-1.2, -3.52), (-2.4, -3.9), (-2.5, -4.9), (-1.3, -5.6), (.6, -5.8)]
    d.panel(out_, lambda u, v: (u, v, .175 + .030 * (noise(u * .8, v * .8, 2) - .5)), .09, GV, step=.45, out=(0, 0, 1), paint=lambda u, v: shade(GV, .82 + .34 * noise(u * 1.7, v * 1.7, 5)))
    from _props.deep_works import inside
    for i in range(720):
        x, y = g.uniform(-2.6, 6.), g.uniform(-6.6, -3.4)
        if inside((x, y), out_): d.lump((x, y, .18), g.uniform(.018, .05), shade(GV, g.uniform(.7, 1.25)), k=.6, noise=.25, seed=i, n=5, m=3)
    d.emit()
    from _props.deep_car import make_deep_car
    make_deep_car("StationWagon", 1.66, -10.28, 4.95, (.50, .34, .24, 1), kind='wagon', along='X', plate=False)
    for i, (x, y, c, k) in enumerate(((-24., -10.2, (.30, .36, .42, 1), 'pickup'), (-8.8, -15.5, (.58, .56, .50, 1), 'sedan'), (29., -15.5, (.42, .18, .15, 1), 'sedan'))): make_deep_car(f"Out_Car_{i}", x, y, 4.7, c, kind=k, along='X' if i % 2 else '-X', plate=False)
    O.make_mailbox("Mailbox", -1.55, -8.72 + .2, -90., z0=.15, post=(.50, .38, .26, 1), badge=False)
    for i, (x, y, h, sp, dt) in enumerate(((-7.6, -5.2, 9.5, 6.5, 2), (9.6, -4.9, 8.5, 5.5, 2), (-12., 12., 11., 7.5, 1), (12.5, 18., 11., 7.5, 1), (1.5, 21., 12., 8., 1), (-9., 24., 10., 7., 1), (-27.5, -5.5, 11., 8., 1), (30., -5.2, 11., 8., 1), (-9.5, -21.5, 11.5, 8., 1), (10., -22., 11., 7.5, 1), (28., -21.5, 10., 7., 1), (-28., -22., 11., 8., 1), (-60., -6., 11., 8., 0), (-58., -21., 11., 8., 0))): K.live_oak(f"Out_Oak_{i}", x, y, .12, h=h, spread=sp, r=.46, seed=50 + i, detail=dt, moss=1.1)
    for i in range(26): x, y = g.uniform(-110, 48), g.choice((g.uniform(28, 58), g.uniform(-68, -32))); K.live_oak(f"Out_Yard_Oak_{i}", x, y, .12, h=g.uniform(8, 13), spread=g.uniform(5, 8), r=.42, seed=120 + i, detail=0)
    s = Shape("Out_Poles", 40); Pp = [G.pole(s, a, KF - .45, h=9.2, z=.1, along='x', can=i == 2, seed=i) for i, a in enumerate((-82., -52., -22.5, 7.5, 34.))]
    for a, b in zip(Pp, Pp[1:]): [G.wire(s, p, q, sag=.6, r=.015, n=8) for p, q in zip(a, b)]
    s.emit()
    from _props.deep_river import wood_edge
    w = Shape("Out_Far_Wood", 60); [wood_edge(w, (-170 + 58 * i, 112.), (-112 + 58 * i, 112.), h=14., deep=10., seed=i, fine=False, gap=2.) for i in range(4)]; [wood_edge(w, (-112 + 58 * i, -122.), (-170 + 58 * i, -122.), h=14., deep=10., seed=10 + i, fine=False, gap=2.) for i in range(4)]; [wood_edge(w, (-152., -120 + 58 * i), (-152., -62 + 58 * i), h=14., deep=10., seed=20 + i, fine=False, gap=2.) for i in range(4)]; w.emit()
    sinkhole()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in had:
            for v in o.data.vertices: v.co.z += Z


def sinkhole():
    """"the gaping void down the road": the street breaks off behind a barricade and a fence; a pit seventy metres across, its far lip with what
    is left standing on it"""
    from _props.deep_desert import cliff
    cx, cy, r0 = 96., -12., 36.; EARTH_ = (.36, .28, .20, 1); g = random.Random(6); wob = lambda a: 1 + .10 * math.sin(3 * a + 1) + .06 * math.sin(7 * a) ; o = lambda a: (cx + r0 * wob(a) * math.cos(a), cy + r0 * wob(a) * math.sin(a))
    s = Shape("Out_Sinkhole_Wall", 40); n = 90; levels = [(0., 0.), (-1.2, .3), (-2.6, .1), (-5.5, 1.4), (-9., 1.0), (-15., 3.2), (-24., 5.)]; cols = ((.30, .26, .20, 1), (.42, .30, .20, 1), (.34, .25, .18, 1), (.40, .33, .26, 1), (.28, .22, .18, 1), (.20, .17, .15, 1)); V, F, C = [], [], []
    for z, e in levels: V += [(cx + (r0 * wob(a) - e + .8 * noise(a * 9, z, 3)) * math.cos(a), cy + (r0 * wob(a) - e + .8 * noise(a * 9, z, 3)) * math.sin(a), z + (.13 if z == 0 else .6 * noise(a * 7, z, 5))) for a in [6.2832 * i / n for i in range(n)]]
    for k in range(len(levels) - 1):
        for i in range(n): j = (i + 1) % n; F.append([k * n + j, k * n + i, (k + 1) * n + i, (k + 1) * n + j]); C.append(shade(cols[k], .8 + .4 * noise(i * .7, k, 2)))
    s.add(V, [f[::-1] for f in F], C, closed=False); k = len(levels) - 1; s.add(V[k * n:], [list(range(n))], (.14, .13, .12, 1), closed=False); s.emit()
    G_ = Shape("Out_Sinkhole_Land", 60)                   # the ground round it, from its lip out
    rings = [1.0, 1.12, 1.35, 1.8, 2.6, 3.8]; V, F, C = [], [], []
    for q in rings:
        for i in range(n): a = 6.2832 * i / n; x, y = cx + r0 * wob(a) * q * math.cos(a), cy + r0 * wob(a) * q * math.sin(a); x = max(x, 57.4); V.append((x, y, .13 + .5 * (noise(x * .08, y * .08, 4) - .5) * smooth(1., 1.5, q) * smooth(57., 64., x)))
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n; f = [k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i]; xs = [V[q][0] for q in f]
            if max(xs) < 57.5: continue
            c = [sum(V[q][t] for q in f) / 4 for t in (0, 1)]; F.append(f); C.append(shade((.34, .32, .20, 1) if k > 1 else EARTH_, .82 + .36 * noise(c[0] * .2, c[1] * .2, 3)))
    G_.add(V, [f[::-1] for f in F], C, closed=False); G_.emit()
    b = Shape("Out_Barricade", 40)
    from _props.deep_works import sawhorse
    for i, y in enumerate((-10.4, -12.6, -14.8)): sawhorse(b, 51.6 + .4 * i, y, 0., 90 + 6 * i, boards=2, w=1.9)
    for i in range(14): y = -40. + 4.2 * i; b.rod((54.6, y, 0), (54.6, y, 2.0), .035, R.STEEL, 7)
    for z in (.1, 1.0, 1.98): b.rod((54.6, -40., z), (54.6, 14.6, z), .018, R.STEEL, 6)
    for i in range(260): y = -40 + 54.6 * i / 260; b.box((54.6, y, 1.04), (.006, .012, 1.9), (.52, .54, .54, 1), ch=0)
    b.emit(); h = Shape("Out_Broken_Houses", 40)          # shells on the far lip and at its sides
    for i, a in enumerate((-.9, -.45, .1, .5, .95, 1.5, -1.5)):
        q = r0 * wob(a) + 6 + 4 * (i % 2); x, y = cx + q * math.cos(a), cy + q * math.sin(a); w, d, H = 9 + i % 3, 8., 4.5 + (i * 7 % 4); c = shade(((.52, .30, .22, 1), (.60, .56, .48, 1), (.46, .44, .40, 1))[i % 3], g.uniform(.9, 1.1))
        with h.at((x, y, .1), math.degrees(a) + 90 + 8 * (i % 3 - 1)):
            for yy, L_ in ((-d / 2, w), (d / 2, w)):
                P_ = [(-w / 2, 0), (w / 2, 0)] + [(lerp(w / 2, -w / 2, t / 7), H * (.55 + .45 * noise(t * 1.3, i, 4)) - (1.2 if t % 3 == 0 else 0)) for t in range(8)]; h.panel(P_, lambda u, v, yy=yy: (u, yy, v), .30, c, holes=[[(a_, 1.), (a_ + 1.2, 1.), (a_ + 1.2, 2.4), (a_, 2.4)] for a_ in (-w * .32, w * .16)], step=9., out=(0, -1 if yy < 0 else 1, 0), grid=False)
            for xx in (-w / 2, w / 2): h.panel([(-d / 2, 0), (d / 2, 0), (d / 2, H * .6), (0, H * .85), (-d / 2, H * .5)], lambda u, v, xx=xx: (xx, u, v), .30, shade(c, .9), step=9., out=(1 if xx > 0 else -1, 0, 0), grid=False)
    h.emit(); [K.live_oak(f"Out_Rim_Oak_{i}", cx + q * math.cos(a), cy + q * math.sin(a), .1, h=10., spread=7., r=.4, seed=300 + i, detail=0) for i, (a, q) in enumerate(((-1.2, 56.), (-.7, 60.), (-.2, 62.), (.3, 58.), (.75, 62.), (1.25, 58.), (1.9, 55.), (-1.9, 55.)))]
    from _props.deep_river import wood_edge
    w = Shape("Out_Rim_Wood", 60); pts = [(62., 112.), (120., 112.), (190., 90.), (222., 30.), (222., -50.), (190., -110.), (120., -122.), (62., -122.)]; [wood_edge(w, b_, a_, h=14., deep=10., seed=40 + i, fine=False, gap=2.) for i, (a_, b_) in enumerate(zip(pts, pts[1:]))]; w.emit()


def main():
    clear_scene(); street(); shell(); windows(); doors(); run(); sink(); stove(); counter_things(); fridge(); island(); kitchen_floor(); east_sill(); front_hall(); living_room(); dining_room(); back_hall(); house_outside(); back_step(); garden()
    out("roberts_kitchen", gamma=.66)


if __name__ == "__main__": main()
