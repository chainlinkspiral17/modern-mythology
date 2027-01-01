"""Vol 5 · the Roberts' house: kitchen, front hall, living room, dining room, the back hall and everything outside. Draft 1 of the deep build
(2027-01-01), which replaces the box-built set of 2026-08 to 2026-12.

Used by vol5_ch6_lovers (the preset roberts_kitchen), vol5_ch20_judgement (roberts_kitchen_ch20) and vol5_ch21_world (roberts_kitchen_world).
What the text says of the place: "Their small house, nestled precariously on the edge of what was left of Graustark"; "Cobbled together from
salvaged lumber, secondhand furniture"; "The faucet had been at it since 1973, give or take"; "some unidentifiable bird just outside the window,
probably plotting the demise of Mackenzie's newly sprouted tomato seedlings"; "a chipped mug that declared World's Okayest Weaver"; "rich in
reclaimed driftwood sculptures and thriving sourdough starter"; "a tapestry that hung now in the back hallway, depicting nothing recognizable";
"sitting at the loom in the spare room"; "The radio on the windowsill"; "a stray piece of Philip's driftwood from the windowsill"; "the
stubbornly latched back door"; "walked back down the steps, across the gravel drive, to a station wagon idling at the curb"; "The morning light
through the screen door making a soft grid on the worn pine floor"; "the small table by the door - the table where they kept the keys and the
unopened mail and the bowl of pinecones"; "the gaping void down the road"; "the cedar one he had hung in 2018"; "Philip's shed".

It keeps the old set's plan, to the centimetre where a shot looks: 11 x 7.2 m, x -5.4..5.4, y .1..7.1 (Blender metres, y north, z 0 the floor; the
ground is at -.46), sink at (-2, 6.75), island on the middle line, front hall between two partitions, living room west, dining room east. New: a
real back door and a back hall with its stair (ch 21 has a bedroom upstairs), a ceiling at 2.75 on salvaged beams, and a whole street of Graustark
round it, down to the barricade where the road stops at the sinkhole.
Parts tagged __roberts_kitchen / __roberts_kitchen_ch20 show in that preset only. The plan drops from the paint what people pick up or what drives
away: the Polaroid, its envelope, the wrench, the Weaver mug, the station wagon.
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

XW, XE, YS, YN, CEIL = -5.4, 5.4, .10, 7.10, 2.75
Z = -.60                                                  # the street; the yard lies .14 over it
PW, PE = (-1.36, -1.24), (1.24, 1.36)                     # the two partitions of the front hall
CREAM, SAGE, GREEN, WHITE = (.82, .76, .62, 1), (.56, .62, .48, 1), (.32, .40, .33, 1), (.84, .81, .72, 1)
WOOD, WOODD, PINE, BUTCHER = (.46, .31, .19, 1), (.30, .20, .13, 1), (.52, .36, .22, 1), (.58, .40, .24, 1)
ENAMEL, RUST, BRONZE, IRON = (.86, .84, .77, 1), (.44, .24, .13, 1), (.30, .22, .14, 1), (.13, .13, .135, 1)
CERAMIC, PAPER = R.CERAMIC, R.PAPER
BACK, HALL = (-4.75, -3.85, 0., 2.08), (5.15, 6.05, 0., 2.10)                 # the back door (x), the doorway to the back hall (y)
SINKW, EASTW = (-2.65, -1.35, 1.12, 2.28), (2.60, 4.40, .96, 2.14)
LIVW, DINW, FRONT = (-5.0, -3.6, 1.06, 2.10), (2.80, 4.20, .84, 2.04), (-.49, .49, 0., 2.06)


# ── shell ──────────────────────────────────────────────────────────
def neg(h): return (-h[1], -h[0], h[2], h[3])


def quad(h): a, b, c, d = h; c = c - .01 if c == 0 else c; return [(a, c), (b, c), (b, d), (a, d)]


def shell():
    LIGHT = (-.49, .49, 2.16, 2.46)                       # the light over the front door
    H = {'N': [BACK, SINKW], 'S': [neg(LIVW), neg(DINW), FRONT, LIGHT], 'W': [], 'E': [neg(HALL), neg(EASTW)]}
    core = shade(WOODD, .8)
    for k, at, a, b in (('N', YN, XW, XE), ('S', YS, -XE, -XW), ('W', XW, YS, YN), ('E', XE, -YN, -YS)):
        s = Shape(f"Wall_{k}", 40)
        with W.on_wall(s, k, at): e = .2 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.35, CEIL + .1, .2, core, [quad(h) for h in H[k]])
        s.emit()
    # the boards people see: cream lap in the kitchen, sage uprights in the living room, a wainscot under plaster in the dining room
    s = Shape("Kitchen_Boards", 40); wd = lambda h, w=.085: (h[0] - w, h[1] + w, h[2] - (.10 if h[2] > .1 else .05), h[3] + .11)
    with W.on_wall(s, 'N', YN): R.boards(s, XW, XE, .0, CEIL, [wd(BACK), wd(SINKW)], CREAM, h=.17, seed=1)
    with W.on_wall(s, 'W', XW): R.boards(s, 3.46, YN, .0, CEIL, [], CREAM, h=.17, seed=2)
    with W.on_wall(s, 'E', XE): R.boards(s, -YN, -4.55, .0, CEIL, [wd(neg(HALL))], CREAM, h=.17, seed=3)
    s.emit()
    s = Shape("Living_Boards", 40)
    with W.on_wall(s, 'W', XW): R.boards(s, YS, 3.34, 0., CEIL, [], SAGE, h=.15, seed=4, upright=True)
    with W.on_wall(s, 'S', YS): R.boards(s, -PW[0], -XW, 0., CEIL, [wd(neg(LIVW))], SAGE, h=.15, seed=5, upright=True)
    with W.on_wall(s, 'E', PW[0]): R.boards(s, -3.40, -YS, 0., CEIL, [], SAGE, h=.15, seed=6, upright=True)
    s.emit()
    s = Shape("Dining_Boards", 40); DW = (.78, .73, .62, 1)
    with W.on_wall(s, 'E', XE):
        R.boards(s, -4.55, -YS, 0., .94, [wd(neg(EASTW))], WHITE, h=.095, seed=7, upright=True, odd=.02, chips=.3); R.boards(s, -4.55, -YS, .98, CEIL, [wd(neg(EASTW))], DW, h=.30, seed=8, odd=.1, chips=.25, t=.010, gap=.004)
        for a, b in R.free(-4.55, -YS, [(-EASTW[1] - .09, -EASTW[0] + .09)]): s.box(((a + b) / 2, -.022, .96), (b - a, .046, .05), WHITE, ch=.008)
    with W.on_wall(s, 'S', YS):
        R.boards(s, -XE, -PE[1], 0., .74, [], WHITE, h=.095, seed=9, upright=True, odd=.02, chips=.3); R.boards(s, -XE, -PE[1], .74, CEIL, [wd(neg(DINW))], DW, h=.30, seed=10, odd=.1, chips=.25, t=.010, gap=.004)
    with W.on_wall(s, 'W', PE[1]): R.boards(s, YS, 1.90, 0., .94, [], WHITE, h=.095, seed=11, upright=True, odd=.02, chips=.3); R.boards(s, YS, 1.90, .98, CEIL, [], DW, h=.30, seed=12, odd=.1, chips=.25, t=.010, gap=.004); s.box((1.0, -.022, .96), (1.8, .046, .05), WHITE, ch=.008)
    s.emit()
    s = Shape("Foyer_Boards", 40)
    with W.on_wall(s, 'W', PW[1]): R.boards(s, YS, 3.40, 0., CEIL, [], WHITE, h=.13, seed=13, upright=True, chips=.6)
    with W.on_wall(s, 'E', PE[0]): R.boards(s, -1.90, -YS, 0., CEIL, [], WHITE, h=.13, seed=14, upright=True, chips=.6)
    with W.on_wall(s, 'S', YS): R.boards(s, -PE[0], -PW[1], 0., CEIL, [wd(FRONT, .08), wd(LIGHT, .08)], WHITE, h=.13, seed=15, upright=True, chips=.6)
    s.emit()
    s = Shape("Partitions", 40)
    for (a, b), y1 in ((PW, 3.40), (PE, 1.90)): s.box(((a + b) / 2, (YS + y1) / 2, CEIL / 2), (b - a - .002, y1 - YS, CEIL + .1), core, ch=0)
    c = shade(WHITE, .96); s.box(((PW[0] + PW[1]) / 2, 3.408, CEIL / 2), (.17, .022, CEIL), c, ch=.004); s.box((0, 1.90, 2.102), (2.48, .20, .020), c, ch=.003); [s.box((k * 1.302, 1.937, CEIL / 2), (.148, .135, CEIL), c, ch=.003) for k in (-1, 1)]
    s.emit()
    # floor: old pine from three houses, worn pale down the middle of the way everybody walks
    f = Shape("Floor", 40); g = random.Random(3); y = YS - .12; n = 0
    while y < YN + .1:
        w = g.uniform(.10, .165); x = XW - .1
        while x < XE + .1:
            L = g.uniform(1.1, 3.4); e = min(XE + .1, x + L); cx, cy = (x + e) / 2, y + w / 2; worn = math.exp(-(cx / .9) ** 2) * .22 + .16 * math.exp(-((cy - 5.7) / .6) ** 2) * (abs(cx) < 3)
            c = shade(PINE if g.random() < .75 else g.choice(((.42, .28, .17, 1), (.60, .44, .28, 1), (.48, .36, .26, 1))), g.uniform(.84, 1.12) + worn); f.box((cx, cy, -.017 + g.uniform(-.0015, .0015)), (e - x - .004, w - .006, .034), c, ch=.0032)
            x = e
        y += w; n += 1
    f.box((0, (YS + YN) / 2, -.13), (11.2, 7.4, .18), WOODD, ch=0); f.emit()
    # ceiling: boards over salvaged beams
    c = Shape("Ceiling", 40); y = YS - .1
    while y < YN + .1: w = g.uniform(.13, .19); c.box((0, y + w / 2, CEIL + .011), (11.1, w - .006, .022), shade((.74, .68, .55, 1), g.uniform(.9, 1.07)), ch=.003); y += w
    c.box((0, (YS + YN) / 2, CEIL + .10), (11.2, 7.4, .15), WOODD, ch=0); c.emit()
    b = Shape("Ceiling_Beams", 40)
    for i, x in enumerate((-4.2, -2.75, 1.36 + .05, 2.9, 4.35)): R.beam(b, (x, 3.52, CEIL - .075), (x, YN, CEIL - .075), .13, .15, shade(WOOD, (.9, 1.1, .8, 1., .95)[i]), seed=i)
    R.beam(b, (-.05, 1.98, CEIL - .075), (-.05, YN, CEIL - .075), .13, .15, shade(WOOD, .85), seed=7)
    R.beam(b, (-1.36, 3.45, CEIL - .11), (XE, 3.45, CEIL - .11), .19, .22, shade(WOOD, .95), seed=8); R.beam(b, (XW, 3.40, CEIL - .11), (-1.24, 3.40, CEIL - .11), .15, .22, shade(WOOD, 1.05), seed=9)
    b.emit()
    # the cased openings: the front hall to the kitchen, the living room to the kitchen; rough posts where there is no wall
    s = Shape("Foyer_Header", 40); c = shade(WHITE, .96)
    s.box((0, 1.90, 2.43), (2.48, .13, .64), core, ch=0); [s.box((0, 1.90 + q * .072, 2.43), (2.66, .02, .64), c, ch=.004) for q in (-1, 1)]
    for q in (-1, 1): s.box((0, 1.90 + q * .088, 2.15), (2.78, .035, .11), c, ch=.006); [s.box((k * 1.30, 1.90 + q * .088, 1.05), (.15, .030, 2.10), c, ch=.006) for k in (-1, 1)]
    for k in (-1, 1): s.box((k * 1.235, 1.90, 1.05), (.02, .16, 2.1), c, ch=.004)
    s.emit(); s = Shape("Living_Header", 40)
    for x, w in ((XW + .075, .15), (PW[0] - .06, .15)): R.beam(s, (x, 3.40, 0), (x, 3.40, CEIL - .22), .15, .15, shade(WOOD, .9), seed=int(x * 10))
    for k, x in ((1, XW + .14), (-1, PW[0] - .13)): s.bar((x, 3.40, 2.08), (x + k * .42, 3.40, CEIL - .24), .09, .07, shade(WOOD, 1.05))
    s.emit(); s = Shape("Dining_Post", 40); R.beam(s, (XE - .08, 3.45, .0), (XE - .08, 3.45, CEIL - .22), .15, .15, shade(WOOD, .9), seed=31); s.bar((XE - .15, 3.45, 2.1), (XE - .55, 3.45, CEIL - .24), .09, .07, shade(WOOD, 1.05)); s.emit()
    # skirting
    s = Shape("Skirting", 40); c = shade(WHITE, .9)
    def sk(k, at, a, b, hs=()):
        with W.on_wall(s, k, at):
            for p, q in R.free(a, b, hs): s.box(((p + q) / 2, -.027, .075), (q - p, .018, .15), c, ch=.005); s.box(((p + q) / 2, -.032, .152), (q - p, .026, .018), shade(c, 1.05), ch=.005)
    sk('N', YN, XW, -2.95, [(BACK[0] - .1, BACK[1] + .1)]); sk('N', YN, 2.45, XE); sk('W', XW, YS, YN, [(3.32, 3.48)]); sk('E', XE, -YN, -YS, [(-HALL[1] - .1, -HALL[0] + .1), (-3.53, -3.37)]); sk('S', YS, -PE[0], -PW[1], [(-.6, .6)]); sk('S', YS, -PW[0], -XW); sk('S', YS, -XE, -PE[1])
    sk('W', PW[1], YS, 3.40); sk('E', PE[0], -1.84, -YS); sk('E', PW[0], -3.32, -YS); sk('W', PE[1], YS, 1.84); s.emit()


def windows():
    w, g = Shape("Window_Sashes", 40), Shape("Window_Sashes_Glass", 40); c = (.80, .77, .67, 1)
    for k, at, h, li, lo, sill in (('N', YN, SINKW, (3, 2), (3, 2), .07), ('E', XE, neg(EASTW), (4, 2), (2, 1), .16), ('S', YS, neg(LIVW), (3, 2), (1, 1), .08), ('S', YS, neg(DINW), (3, 2), (1, 1), .08)):
        with W.on_wall(w, k, at), W.on_wall(g, k, at): R.sash(w, g, *h, 0., .20, c, li, lo, raised=.16 if k == 'N' else 0.); R.casing(w, *h, c, y=-.018, sill=sill, seed=int(at * 7 + h[0]))
    with W.on_wall(w, 'S', YS), W.on_wall(g, 'S', YS): R.frame(w, -.49, .49, 2.16, 2.46, .0, .20, .03, c); R.casing(w, -.49, .49, 2.16, 2.46, c, w=.09, y=-.018, head=.09, seed=8); g.box((0, .10, 2.31), (.93, .005, .25), R.GLASS, ch=0); [w.box((u, .10, 2.31), (.02, .03, .25), c, ch=.003) for u in (-.155, .155)]
    w.emit(); g.emit()
    s = Shape("E_Sill", 40)                               # the deep shelf Philip let in under the east window
    s.box((5.27, 3.5, .945), (.27, 1.98, .045), BUTCHER, ch=.010); [s.prism([(0, 0), (-.20, 0), (-.03, -.20), (0, -.20)], .035, WOODD, 'y', (5.382, y, .922)) for y in (2.75, 3.5, 4.25)]; s.emit()


def doors():
    c = (.80, .77, .67, 1); s, g = Shape("Door_Casings", 40), Shape("Door_Glass", 40)
    with W.on_wall(s, 'S', YS): R.frame(s, *FRONT, -.0, .20, .03, c, foot=False); R.casing(s, *FRONT, c, y=-.018, head=.06, seed=4); s.box((0, .10, .008), (.96, .24, .028), shade(WOOD, 1.1), ch=.006)
    with W.on_wall(s, 'N', YN): R.frame(s, *BACK, 0., .20, .03, c, foot=False); R.casing(s, *BACK, c, y=-.018, seed=5); s.box((-4.30, .10, .008), (.88, .24, .028), shade(WOOD, .9), ch=.006)
    with W.on_wall(s, 'E', XE): R.frame(s, *neg(HALL), 0., .20, .03, c, foot=False); R.casing(s, *neg(HALL), c, y=-.018, seed=6)
    s.emit()
    d = Shape("Front_Door", 40)                            # open wide, resting against the bench
    with d.at((.455, .10, .012), 62), g.at((.455, .10, .012), 62): R.panel_door(d, .915, 2.02, (.36, .44, .42, 1), g=g, glazed=(.60, .92), rows=((.10, .28), (.35, .55)), seed=3, chips=16)
    d.emit(); d = Shape("Back_Door", 40)                   # shut: a hook, a bolt and a chain on it
    with d.at((-4.718, 7.165, .012), 0), g.at((-4.718, 7.165, .012), 0):
        R.panel_door(d, .836, 2.03, (.42, .46, .36, 1), g=g, glazed=(.50, .92), rows=((.10, .42),), seed=5, chips=18); [d.box((.418 + u, -.016, 1.44), (.018, .018, .82), (.45, .49, .39, 1), ch=.002) for u in (-.10, .10)]; [d.box((.418, -.016, z), (.60, .018, .018), (.45, .49, .39, 1), ch=.002) for z in (1.30, 1.58)]
        d.box((.66, -.030, 1.56), (.20, .014, .045), R.STEEL, ch=.003); d.rod((.56, -.044, 1.56), (.80, -.044, 1.56), .007, R.STEEL, 8); d.tube([(.62, -.044, 1.56), (.62, -.070, 1.55)], .006, R.STEEL, 6); d.box((.66, -.030, .30), (.20, .014, .045), IRON, ch=.003); d.rod((.56, -.044, .30), (.80, -.044, .30), .007, IRON, 8)
        d.tube([(.74, -.026, 1.80), (.72, -.05, 1.76), (.78, -.06, 1.73), (.84, -.05, 1.78), (.86, -.03, 1.82)], .006, R.BRASS, 6)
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
CT, CY = .92, 6.43                                        # counter top, the fronts of the bases
def top(s, x0, x1, hole=None, seed=0):
    """a worktop of planks glued on edge, oiled and scarred"""
    g = random.Random(seed); y = CY - .03
    while y < YN - .03:
        w = g.uniform(.045, .07); w = min(w, YN - .02 - y); cs = [hole[:2]] if hole and y + w > hole[2] and y < hole[3] else []
        for a, b in R.free(x0, x1, cs): s.box(((a + b) / 2, y + w / 2, CT - .022 + g.uniform(0, .0012)), (b - a, w - .001, .044), shade(BUTCHER, g.uniform(.86, 1.12)), ch=.0031)
        y += w


def run():
    s = Shape("Counter_Top", 40); BAS = (-2.44, -1.56, 6.40, 7.00); top(s, -2.93, -.415, (BAS[0], BAS[1], 6.3, 6.985), 2); top(s, .415, 1.58, None, 5); s.emit()
    b, pn = Shape("Base_Cabinets", 40), Shape("Base_Cabinets_Glass", 40); c = GREEN; d = shade(c, .78)
    for x0, x1 in ((-2.90, -.42), (.42, 1.56)):
        b.box(((x0 + x1) / 2, 6.80, .055), (x1 - x0, .56, .11), shade(WOODD, .7), ch=0)
        for x in (x0 + .012, x1 - .012): b.box((x, 6.76, .49), (.024, .64, .78), d, ch=.003)
        b.box(((x0 + x1) / 2, 7.06, .49), (x1 - x0, .02, .78), d, ch=0); b.box(((x0 + x1) / 2, 6.76, .115), (x1 - x0, .64, .02), WOOD, ch=0)
    for x in (-2.50, -1.50, -.96): b.box((x, 6.76, .49), (.024, .62, .76), d, ch=0)
    R.drawers(b, -2.90, -2.49, .70, .87, CY, c); R.cupboard_door(b, -2.90, -2.49, .12, .69, c, CY, 1, seed=1); b.box((-2.695, 6.45, .695), (.41, .03, .02), c, ch=0)
    R.drawers(b, -1.51, -.96, .12, .87, CY, c, 4, out=(0, 0, 0, .05)); b.box((-1.235, CY + .05, .775), (.47, .22, .11), WOOD, ch=0); R.drawers(b, -.96, -.42, .70, .87, CY, c); R.cupboard_door(b, -.96, -.42, .12, .69, c, CY, -1, seed=2)
    R.drawers(b, .42, .99, .70, .87, CY, c); R.drawers(b, .99, 1.56, .70, .87, CY, c); R.cupboard_door(b, .42, .99, .12, .69, c, CY, 1, seed=3); R.cupboard_door(b, .99, 1.56, .12, .69, c, CY, -1, seed=4)
    # under the sink: one door shut, one wide open on the pipes he has been at all morning
    b.box((-2.0, 6.455, .125), (1.0, .03, .03), c, ch=.003); R.cupboard_door(b, -2.485, -2.005, .14, .60, c, CY, 1, seed=5)
    with b.at((-1.515, CY, 0), -72): R.cupboard_door(b, -.48, 0, .14, .60, c, 0., -1, seed=6)
    b.emit(); pn.emit()
    p = Shape("Sink_Pipes", 40); PV, CP = (.78, .78, .75, 1), (.62, .36, .22, 1)
    p.tube([(-2.0, 6.72, .68), (-2.0, 6.72, .44), (-1.98, 6.74, .36), (-1.92, 6.80, .345), (-1.87, 6.86, .38), (-1.86, 6.88, .46), (-1.86, 6.93, .50), (-1.86, 7.05, .50)], .022, PV, 10); [p.lathe([(.021, -.018), (.030, -.016), (.030, .016), (.021, .018)], shade(PV, .9), 12, 'z', (-2.0, 6.72, z), loop=True) for z in (.46, .62)]
    for x in (-2.10, -1.90): p.tube([(x, 7.02, .14), (x, 7.02, .40), (x, 7.00, .60), (x, 6.99, .88)], .008, CP, 7); p.lathe([(0, -.02), (.022, -.018), (.022, .010), (0, .012)], (.60, .16, .12, 1), 10, 'y', (x, 6.985, .40)); p.box((x, 7.0, .40), (.02, .04, .03), R.BRASS, ch=.003)
    for i, (x, y, h, q) in enumerate(((-2.34, 6.84, .24, (.80, .76, .34, 1)), (-2.26, 6.92, .20, (.42, .56, .66, 1)), (-2.36, 6.66, .17, (.76, .74, .70, 1)))): D.bottle(p, x, y, .127, h=h, r=.036, col=q, label=PAPER)
    p.emit()


def sink():
    s = Shape("Sink_Basin", 40); E = ENAMEL; x0, x1, y0, y1 = -2.44, -1.56, 6.395, 6.985; zt, zf = CT + .006, .70; t = .024
    # one deep enamelled box with a wide apron; rust where the tap has dripped since 1973
    ring = lambda a, b, c, d, z, r=.05: [(x, y, z) for x, y in _rr(a, b, c, d, r)]
    s.loft([ring(x0, x1, y0, y1, .655), ring(x0 - .0, x1, y0, y1, zt - .01), ring(x0 + .004, x1 - .004, y0 + .004, y1 - .004, zt), ring(x0 + t, x1 - t, y0 + t, y1 - .10, zt), ring(x0 + t + .008, x1 - t - .008, y0 + t + .008, y1 - .108, zt - .02), ring(x0 + t + .03, x1 - t - .03, y0 + t + .03, y1 - .13, zf + .02, .09), ring(x0 + .14, x1 - .14, y0 + .12, y1 - .20, zf + .008, .10)], E, caps=False)
    s.add([(x, y, zf + .008) for x, y in _rr(x0 + .14, x1 - .14, y0 + .12, y1 - .20, .10)], [list(range(24))], E, closed=False); s.add([(x, y, .655) for x, y in _rr(x0, x1, y0, y1, .05)], [list(range(24))[::-1]], E, closed=False)
    s.lathe([(.046, 0), (.046, .003), (.036, .003), (.030, -.004), (0, -.004)], R.STEEL, 20, 'z', (-2., 6.68, zf + .010)); [s.box((-2. + .012 * i, 6.68, zf + .0085), (.004, .05, .003), IRON, ch=0) for i in (-1, 0, 1)]
    g = random.Random(2);
    for i, (w, h, z) in enumerate(((.010, .13, .79), (.007, .17, .78), (.005, .09, .83))): P_ = [(-2. + (i - 1) * .012 + w * math.cos(a), 6.840 - .0, z + h / 2 * math.sin(a)) for a in [6.2832 * k / 10 for k in range(10)]]; s.add([(x, 6.8735 - .05 * (CT - z_) / .22 - .0035, z_) for x, _, z_ in P_], [list(range(10))], shade(RUST, 1.3), closed=False)
    for i, (x, z) in enumerate(((-2.40, .70), (-2.392, .735), (-1.60, .895), (-1.72, .665))): R.flake(s, x, z, .011, .008, (.20, .16, .14, 1), y0 - .001, i)
    s.emit()
    # the bridge tap: two risers, a bar, a tall bent neck that turns down over the bowl, white cross handles
    f = Shape("Sink_Faucet", 40); y = 6.935; c = BRONZE
    for k in (-1, 1):
        x = -2. + k * .10; f.lathe([(.030, 0), (.030, .008), (.020, .014), (.016, .03), (.016, .085), (.021, .09), (.021, .125), (.015, .13), (.012, .155), (0, .157)], c, 16, 'z', (x, y, zt)); f.rod((x, y, zt + .145), (x, y - .0, zt + .16), .010, c, 8)
        for a in (.4, 1.97): f.rod((x - .030 * math.cos(a), y - .030 * math.sin(a), zt + .165), (x + .030 * math.cos(a), y + .030 * math.sin(a), zt + .165), .0062, CERAMIC, 8)
        f.lump((x, y, zt + .168), .012, CERAMIC, noise=0, n=8, m=5)
    f.tube([(-2.10, y, zt + .108), (-1.90, y, zt + .108)], .013, c, 10); f.lathe([(.022, -.03), (.024, 0), (.018, .03), (.014, .05)], c, 14, 'z', (-2., y, zt + .11))
    f.tube([(-2., y, zt + .12), (-2., y, zt + .27), (-2., y - .015, zt + .325), (-2., y - .055, zt + .365), (-2., y - .105, zt + .370), (-2., y - .155, zt + .345), (-2., y - .180, zt + .300), (-2., y - .185, zt + .255)], [.0125] * 6 + [.012, .013], c, 12); f.lathe([(.013, 0), (.017, -.004), (.017, -.022), (.011, -.024), (0, -.022)][::-1], shade(c, 1.2), 14, 'z', (-2., y - .185, zt + .255))
    f.lathe([(0, 0), (.0035, .004), (.0045, .009), (.002, .018), (0, .024)], (.84, .88, .88, 1), 10, 'z', (-2., y - .185, zt + .205)); f.box((-2.04, y - .005, zt + .02), (.03, .012, .03), (.78, .76, .68, 1), ch=.002) ; f.tube([(-2.012, y, zt + .14 + .003 * i) for i in range(3)], .016, (.82, .80, .74, 1), 10); f.emit()
    w = Shape("Sink_Standing_Water", 40); w.add([(-2. + .22 * math.cos(a) * (1 + .1 * math.sin(3 * a)), 6.66 + .14 * math.sin(a), zf + .0155) for a in [6.2832 * i / 20 for i in range(20)]], [list(range(20))], (.60, .68, .70, 1), closed=False); w.emit()
    # the wrench: a long adjustable one, laid on the worktop left of the bowl
    w = Shape("Wrench__roberts_kitchen", 40)
    with w.at((-2.68, 6.60, CT + .009), 66): wrench(w)
    w.emit()


def _rr(x0, x1, y0, y1, r, n=6):
    o = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): o += [(cx + r * math.cos(math.radians(a0 + 90 * i / (n - 1))), cy + r * math.sin(math.radians(a0 + 90 * i / (n - 1)))) for i in range(n)]
    return o


def wrench(w, k=1.):
    c = (.44, .44, .43, 1); w.prism([(-.15 * k, -.011), (.055 * k, -.016), (.055 * k, .016), (-.15 * k, .011)], .012, c, 'z'); w.prism([(-.142 * k, -.005), (.03 * k, -.008), (.03 * k, .008), (-.142 * k, .005)], .0155, shade(c, .7), 'z')
    w.prism([(.045, -.022), (.085, -.030), (.122, -.022), (.128, -.006), (.092, -.006), (.084, .006), (.094, .018), (.128, .018), (.122, .032), (.085, .034), (.045, .022)], .017, shade(c, 1.15), 'z'); w.lathe([(.008, -.012), (.008, .012)], shade(c, .8), 12, 'y', (.068, .0, .0)); w.lathe([(.006, -.010), (.012, -.010), (.012, .010), (.006, .010)], c, 14, 'z', (-.150 * k, 0, 0), loop=True)


def stove():
    s = Shape("Stove_Body", 40); c = ENAMEL; y = 6.42; K_ = (.16, .16, .165, 1)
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
    s.prism([(6.99, .92), (7.085, .92), (7.085, 1.30), (7.05, 1.32), (7.02, 1.30)], .79, c, 'x'); s.lathe([(0, -.012), (.045, -.010), (.050, 0), (0, 0)], CERAMIC, 20, 'y', (.0, 7.018, 1.19)); s.box((.0, 7.004, 1.20), (.003, .002, .032), IRON, ch=0); s.box((-.012, 7.004, 1.187), (.022, .002, .003), IRON, ch=0)
    for i in range(20): g = random.Random(i); R.flake(s, g.uniform(-.38, .38), g.choice((.13, .80, .86, .27)) + g.uniform(-.02, .02), .007, .005, RUST, y - .0225, i) if i % 3 == 0 else None
    s.emit()
    h = Shape("Hood_Body", 40); TN = (.50, .49, .46, 1)   # beaten tin, a stovepipe up through the ceiling
    Q = lambda a, b0, b1, z: [(-a, b0, z), (a, b0, z), (a, b1, z), (-a, b1, z)]
    h.loft([Q(.46, 6.55, 7.07, 1.60), Q(.46, 6.55, 7.07, 1.68), Q(.44, 6.58, 7.07, 1.70), Q(.19, 6.80, 7.07, 2.10), Q(.18, 6.81, 7.06, 2.16)], TN); h.lathe([(.11, 2.14), (.11, 2.36), (.118, 2.365), (.118, 2.385), (.11, 2.39), (.11, CEIL)], shade(TN, .9), 20, 'z', (0, 6.94, 0)); h.lathe([(.11, 0), (.17, 0), (.17, -.012), (.11, -.014)], TN, 20, 'z', (0, 6.94, CEIL), loop=True)
    for k in (-1, 1): [h.lathe([(0, -.006), (.007, -.004), (.008, 0), (0, 0)], shade(TN, .7), 8, 'y', (k * (.06 + .09 * i), 6.55, 1.64)) for i in range(5)]
    h.box((0, 6.78, 1.60), (.34, .14, .012), (.92, .86, .68, 1), ch=.002); [h.tube([(-.36 + .18 * i, 6.55, 1.62), (-.36 + .18 * i, 6.52, 1.60), (-.36 + .18 * i, 6.525, 1.58)], .004, IRON, 5) for i in range(5)]; h.emit()
    t = Shape("Hood_Tools", 40)                           # what hangs from its hooks
    for i, (L, kind) in enumerate(((.26, 'ladle'), (.28, 'spat'), (.24, 'whisk'), (.27, 'spoon'), (.22, 'fork'))):
        x, yy, z = -.36 + .18 * i, 6.525, 1.575; t.rod((x, yy, z), (x, yy, z - L), .0045, R.STEEL if i % 2 == 0 else WOOD, 6)
        if kind == 'ladle': t.lathe([(0, 0), (.020, .002), (.034, .016), (.038, .034), (.035, .034), (.030, .016), (0, .006)], R.STEEL, 16, 'z', (x, yy - .035, z - L - .02))
        elif kind == 'whisk': [t.tube([(x + .028 * math.sin(6.28 * q) * math.cos(a), yy + .028 * math.sin(6.28 * q) * math.sin(a), z - L + .05 - .12 * (.5 - .5 * math.cos(6.28 * q))) for q in [j / 10 for j in range(11)]], .002, R.STEEL, 4) for a in (0, 1.05, 2.1)]
        else: t.box((x, yy, z - L - .035), (.05 if kind != 'fork' else .03, .006, .08), R.STEEL if kind != 'spoon' else WOOD, ch=.002)
    t.emit()
    d = Shape("Dishtowel", 40); yy = y - .055             # clean an hour ago, over the oven's rail
    RED = (.60, .22, .18, 1); pt = lambda a, b: RED if (int(a * 12) % 4 == 0) != (int(b * 16) % 5 == 0) else (.84, .80, .70, 1)
    d.cloth(lambda a, b: ((a - .5) * (.30 + .02 * math.sin(b * 5)), yy + (-.018 - .010 * math.sin(a * 11 + b * 2) if b < .62 else .016 if b > .70 else -.018 + (b - .62) * .42), (.43 + .32 * b / .62 if b < .62 else .752 if b < .70 else .745 - (b - .70) * .62)), 16, 26, .0035, WHITE, pt); d.emit()


def kettle(s, x, y, z, yaw=0., c=(.24, .36, .40, 1)):
    with s.at((x, y, z), yaw):
        s.lathe([(0, 0), (.088, 0), (.100, .012), (.104, .05), (.092, .10), (.058, .128), (.046, .130), (.046, .136), (.030, .142), (.010, .146), (.012, .160), (0, .166)], c, 24); s.tube([(.088, 0, .062), (.135, 0, .085), (.158, 0, .125), (.172, 0, .132)], [.020, .015, .011, .011], c, 10); s.tube([(-.070, 0, .118), (-.082, 0, .19), (-.03, 0, .235), (.04, 0, .232), (.078, 0, .185), (.066, 0, .120)], .0065, IRON, 8); s.rod((-.035, 0, .236), (.045, 0, .234), .012, WOOD, 10)
        [s.lathe([(0, 0), (.006, .002), (.004, .003), (0, .003)], IRON, 8, 'x', (.1035, .01 * i, .03 + .012 * i)) for i in range(2)]


def counter_things():
    s = Shape("Counter_Things", 40); g = random.Random(11); z = CT
    kettle(s, -.19, 6.62, .970, 200)
    s.lathe([(0, 0), (.115, 0), (.125, .006), (.138, .040), (.132, .040), (.118, .010), (0, .008)], IRON, 26, 'z', (.19, 6.93, .970)); s.bar((.19 - .09, 6.93 - .10, 1.0), (.19 - .19, 6.93 - .21, 1.012), .024, .010, IRON)
    for i, (x, h) in enumerate(((-.90, .22), (-.755, .18), (-.62, .145))):       # three canisters of spatterware
        s.lathe([(0, 0), (.060, 0), (.063, .006), (.063, h - .02), (.066, h - .018), (.066, h), (.05, h + .012), (.014, h + .018), (.012, h + .03), (.018, h + .038), (0, h + .042)], (.80, .76, .66, 1), 22, 'z', (x, 6.93, z)); s.lathe([(.0635, h * .40), (.0645, h * .40), (.0645, h * .62), (.0635, h * .62)], (.30, .40, .46, 1), 22, 'z', (x, 6.93, z), loop=True)
    # the dish rack: wire, four plates, glasses upside down
    w = (.70, .70, .66, 1); cx, cy = -1.28, 6.88; s.box((cx, cy, z + .012), (.44, .34, .022), (.56, .60, .58, 1), ch=.008)
    for zz in (.045, .12): s.tube([(cx + a * .20, cy + b * .15, z + zz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .005, w, 6, loop=True)
    for i in range(12): x = cx - .19 + .0345 * i; s.tube([(x, cy - .15, z + .12), (x, cy - .15, z + .04), (x, cy + .15, z + .04), (x, cy + .15, z + .12)], .0035, w, 5)
    for i in range(4): R.plate(s, cx - .13 + .07 * i, cy + .02, z + .045, r=.115 if i else .125, col=(CERAMIC, (.52, .62, .66, 1), CERAMIC, (.70, .60, .46, 1))[i], tilt=(90, 12))
    for i, (a, b) in enumerate(((.12, -.09), (.17, .05))): s.lathe([(0, .10), (.026, .10), (.033, 0), (.030, 0), (.024, .09), (0, .092)], (.80, .85, .84, 1), 16, 'z', (cx + a, cy + b, z + .042))
    D.bottle(s, -1.50 + .0, 7.045, z, h=.20, r=.028, col=(.44, .58, .30, 1), label=PAPER)
    s.lathe([(0, 0), (.05, 0), (.055, .006), (.058, .016), (.050, .016), (.046, .006), (0, .006)], CERAMIC, 18, 'z', (-1.60, 7.03, z)) ; s.box((-1.60, 7.03, z + .022), (.06, .035, .022), (.76, .70, .44, 1), yaw=12, ch=.006)
    # east of the stove: spoons in a crock, the bread board, the starter under its cloth, paper towels, a cookbook open on its stand
    R.crock(s, .60, 6.93, z, r=.066, h=.17); [s.tube([(.60 + .015 * math.cos(i * 1.3), 6.93 + .015 * math.sin(i * 1.3), z + .05), (.60 + .06 * math.cos(i * 1.3), 6.93 + .05 * math.sin(i * 1.3), z + .30 + .02 * (i % 3))], [.005, .006], WOOD if i % 2 else (.66, .50, .32, 1), 6) for i in range(6)]; [s.lump((.60 + .063 * math.cos(i * 1.3), 6.93 + .053 * math.sin(i * 1.3), z + .32 + .02 * (i % 3)), .022, WOOD if i % 2 else (.66, .50, .32, 1), k=1.5, noise=0, n=8, m=5) for i in range(5)]
    s.lathe([(0, 0), (.060, 0), (.066, .01), (.066, .16), (.060, .18), (.060, .19), (.052, .19), (.052, .17), (0, .168)], (.80, .84, .80, 1), 22, 'z', (.79, 6.92, z)); s.lathe([(.0665, .012), (.0675, .012), (.0675, .105), (.0665, .105)], (.82, .74, .56, 1), 22, 'z', (.79, 6.92, z), loop=True); s.cloth(lambda a, b: (.79 + .085 * (2 * a - 1), 6.92 + .085 * (2 * b - 1), z + .194 - (.045 + .012 * math.sin(9 * a + 7 * b)) * max(0., math.hypot(2 * a - 1, 2 * b - 1) - .70) * 2.2), 12, 12, .002, (.78, .72, .62, 1), lambda a, b: (.48, .56, .62, 1) if (int(a * 9) + int(b * 9)) % 2 else None); s.tube([(.79 + .066 * math.cos(a), 6.92 + .066 * math.sin(a), z + .172) for a in [6.2832 * i / 16 for i in range(16)]], .003, (.56, .24, .18, 1), 5, loop=True)
    with s.at((1.12, 6.62, z), 8): s.prism([(-.22, -.13), (.18, -.13), (.20, -.11), (.20, .11), (.18, .13), (-.22, .13)], .026, (.66, .48, .30, 1), 'z', (0, 0, .013)); s.lump((-.05, 0, .07), .105, (.64, .42, .22, 1), k=.62, noise=.05, seed=2, n=14, m=8, floor=.026); [s.tube([(-.05 + .05 * i, -.07, .118 - .01 * abs(i)), (-.03 + .05 * i, .07, .122 - .01 * abs(i))], .005, (.84, .74, .56, 1), 5) for i in (-1, 0, 1)]; s.box((.13, -.02, .032), (.022, .11, .018), WOODD, yaw=20, ch=.004); s.box((.165, .105, .032), (.030, .18, .003), R.STEEL, yaw=20, ch=0)
    s.lathe([(0, 0), (.055, 0), (.055, .24), (0, .24)], (.90, .88, .82, 1), 20, 'z', (1.44, 6.96, z + .012)); s.lathe([(0, 0), (.075, 0), (.075, .012), (0, .012)], WOOD, 20, 'z', (1.44, 6.96, z)); s.lathe([(0, .25), (.016, .25), (.018, .275), (0, .285)], WOOD, 12, 'z', (1.44, 6.96, z))
    R.mug(s, -1.08, 6.60, z, (.30, .36, .42, 1), yaw=160); s.cloth(lambda a, b: (-1.545 + .18 * a + .012 * math.sin(b * 9), 6.50 + .15 * b + .01 * math.sin(a * 8), z + .012 + .018 * abs(math.sin(a * 5 + b * 4))), 10, 8, .006, (.56, .58, .50, 1))   # Philip's mug; the rag
    s.emit()
    m = Shape("Mug_Weaver", 40); x, y = -1.31, 6.57; c = (.80, .74, .62, 1); R.mug(m, x, y, z, c, r=.047, h=.105, yaw=180, chip=True)
    F = lambda u, v: (x + .0472 * math.sin(u / .0472), y - .0472 * math.cos(u / .0472), z + v)
    for t, v in (("WORLD'S", .071), ("OKAYEST", .050), ("WEAVER", .029)): R.words(m, t, F, 0., v, .0125, (.16, .13, .15, 1), out=(0, -1, 0))
    m.emit()
    # shelves over the counter west of the hood, a cupboard with old panes east of it
    s = Shape("Upper_Shelves", 40)
    for zz in (1.50, 1.90): s.box((-.86, 6.95, zz), (.80, .26, .036), shade(BUTCHER, .8), ch=.008); [s.prism([(0, 0), (-.21, 0), (-.03, -.21), (0, -.21)], .03, WOODD, 'x', (k, 7.08, zz - .018)) for k in (-1.16, -.56)]
    for i in range(6): R.jar(s, -1.20 + .135 * i, 6.94, 1.518, r=.044 + .006 * (i % 2), h=.15 + .03 * (i % 3), fill=((.66, .46, .26, 1), (.82, .76, .60, 1), (.40, .22, .14, 1), (.74, .60, .30, 1), (.34, .38, .22, 1), (.80, .72, .62, 1))[i], full=.5 + .08 * (i * 5 % 6))
    for i in range(3): [s.lathe([(0, 0), (.055, 0), (.085, .045), (.088, .05), (.082, .05), (.05, .01), (0, .008)], ((.52, .60, .62, 1), CERAMIC, (.66, .48, .32, 1))[i], 22, 'z', (-1.13, 6.94, 1.918 + .016 * i))]
    R.crock(s, -.92, 6.95, 1.918, r=.075, h=.17, lid=True); [R.mug(s, -.74 + .105 * i, 6.93, 1.918, ((.36, .44, .42, 1), CERAMIC, (.56, .34, .24, 1))[i], r=.038, h=.085, yaw=-60, drink=(.3, .26, .22, 1), full=.1) for i in range(3)]
    zs = P.pot(s, -.53, 6.95, 1.918, r=.065, h=.11); s.emit(); v = Shape("Shelf_Pothos", 60); P.pothos(v, -.53, 6.93, zs, r=.06, seed=4, vines=5, fall=.75, toward=-1.9, wide=1.8, size=.075, crown=12); v.emit()
    u, pn = Shape("Upper_Cupboard", 40), Shape("Upper_Cupboard_Glass", 40); c = (.74, .70, .58, 1); x0, x1, z0, z1 = .50, 1.58, 1.50, 2.36
    for x in (x0, x1): u.box((x, 6.92, (z0 + z1) / 2), (.024, .34, z1 - z0), c, ch=.003)
    for zz in (z0, 1.92, z1): u.box(((x0 + x1) / 2, 6.92, zz), (x1 - x0, .34, .026), c, ch=.003)
    u.box(((x0 + x1) / 2, 7.075, (z0 + z1) / 2), (x1 - x0, .012, z1 - z0), shade(c, .8), ch=0); u.box(((x0 + x1) / 2, 6.90, z1 + .035), (x1 - x0 + .07, .42, .05), c, ch=.012)
    for a, b, k, sd in ((x0, 1.04, 1, 7), (1.04, x1, -1, 8)): R.cupboard_door(u, a, b, z0, z1, c, 6.75, k, seed=sd, pane=pn); u.box(((a + b) / 2, 6.738, 1.92), (b - a - .13, .016, .018), c, ch=.002)
    for i in range(4): R.plate(u, .68 + .0, 6.94, 1.935 + .018 * i, r=.12, col=(CERAMIC, (.58, .66, .66, 1))[i % 2]); [u.lathe([(0, 0), (.03, 0), (.036, .10), (.033, .10), (.027, .01), (0, .008)], (.78, .83, .82, 1), 14, 'z', (.88 + .10 * i, 6.92, 1.933)) for i in range(1)]
    for i in range(3): R.mug(u, .62 + .12 * i, 6.90, 1.513, ((.66, .56, .38, 1), (.44, .52, .56, 1), CERAMIC)[i], r=.038, h=.09, yaw=-40, full=.1, drink=(.3, .26, .22, 1)); R.jar(u, 1.12 + .13 * i, 6.94, 1.513, r=.045, h=.17, fill=((.70, .30, .20, 1), (.80, .64, .28, 1), (.38, .42, .22, 1))[i]); u.lathe([(0, 0), (.06, 0), (.10, .06), (.095, .06), (.05, .012), (0, .01)], ((.70, .62, .46, 1), CERAMIC, (.50, .58, .60, 1))[i], 20, 'z', (1.30, 6.93, 1.935 + .022 * i))
    u.emit(); pn.emit()
    k = Shape("Spice_Shelf", 40); k.box((.98, 7.02, 1.27), (.62, .10, .022), BUTCHER, ch=.005); [k.box((x, 7.055, 1.235), (.022, .03, .06), WOODD, ch=.003) for x in (.74, 1.22)]; k.box((.98, 6.972, 1.30), (.62, .012, .016), WOODD, ch=.003)
    for i in range(8): x = .73 + .071 * i; c = ((.70, .40, .16, 1), (.56, .18, .12, 1), (.38, .42, .20, 1), (.82, .66, .26, 1), (.30, .20, .14, 1), (.66, .52, .34, 1), (.48, .30, .18, 1), (.76, .72, .60, 1))[i]; k.lathe([(0, 0), (.022, 0), (.024, .004), (.024, .062), (.018, .070), (.020, .070), (.020, .088), (0, .089)], [(.80, .82, .78, 1), c, c, (.80, .82, .78, 1), (.16, .16, .16, 1), (.16, .16, .16, 1), (.16, .16, .16, 1), (.16, .16, .16, 1)], 14, 'z', (x, 7.02, 1.281))
    k.emit()
    # plants in the sink's window: a creeper up its west side, pots on the stool
    v = Shape("Sink_Window_Plants", 60); z = SINKW[2] + .016; a = P.pot(v, -2.48, 7.03, z, r=.060, h=.10); P.bushy(v, -2.48, 7.02, a, h=.16, r=.10, n=30, seed=4, size=.05); a = P.pot(v, -1.52, 7.03, z, r=.052, h=.09, col=(.46, .52, .50, 1)); P.bushy(v, -1.52, 7.02, a, h=.13, r=.085, n=26, seed=7, size=.042, flowers=5); R.jar(v, -1.70, 7.045, z, r=.034, h=.11, fill=(.50, .60, .42, 1), full=.4)
    a = P.pot(v, -2.84, 6.98, CT, r=.085, h=.15, col=(.28, .40, .46, 1)); pts = [(-2.84, 6.98, a), (-2.80, 7.02, 1.35), (-2.76, 7.04, 1.70), (-2.72, 7.04, 2.05), (-2.55, 7.03, 2.34), (-2.20, 7.02, 2.40), (-1.85, 7.02, 2.36)]; v.tube(pts, .005, (.36, .42, .20, 1), 5); q = random.Random(6)
    for i in range(44): t = i / 44 * (len(pts) - 1); j = min(len(pts) - 2, int(t)); p = [lerp(pts[j][k_], pts[j + 1][k_], t - j) for k_ in range(3)]; P.leaf(v, tuple(p), q.uniform(-3.0, -.2), q.uniform(.07, .11), q.uniform(.045, .07), P.LIME if i % 3 else P.GREEN, up=.3, droop=1.0, shape=P.HEART)
    v.emit()


def fridge():
    s = Shape("Fridge_Body", 50); c = (.80, .79, .70, 1); x0, x1, yf, yb = 1.64, 2.38, 6.40, 7.06
    ring = lambda a, z, r=.05: [(x, y, z) for x, y in _rr(x0 + a, x1 - a, yf + a, yb, r)]
    s.loft([ring(.02, .05), ring(0, .08), ring(0, 1.60), ring(.006, 1.68), ring(.03, 1.735), ring(.08, 1.755)], c); [s.lathe([(0, 0), (.024, 0), (.018, .06), (0, .06)], IRON, 10, 'z', (x, y, 0)) for x in (x0 + .08, x1 - .08) for y in (yf + .08, yb - .08)]
    dr = lambda z0, z1: s.loft([[(x, y, z) for x, y in _rr(x0 + .004 + a, x1 - .004 - a, yf - .065 + b, yf - .004, .032)] for z, a, b in ((z0, .012, .012), (z0 + .012, 0, 0), (z1 - .012, 0, 0), (z1, .012, .012))], shade(c, 1.04)); dr(.17, 1.16); dr(1.18, 1.72)
    s.box(((x0 + x1) / 2, yf - .03, .115), (.66, .03, .08), IRON, ch=0)
    for za, zb in ((.78, 1.08), (1.22, 1.42)): s.tube([(x0 + .07, yf - .066, za), (x0 + .07, yf - .105, za + .02), (x0 + .07, yf - .105, zb - .02), (x0 + .07, yf - .066, zb)], .011, R.STEEL, 9)
    g = random.Random(8)
    for i in range(42): R.flake(s, g.choice((x0 + .04, x1 - .05, g.uniform(x0 + .05, x1 - .05))), g.choice((.19, .22, 1.14, 1.20, .30, g.uniform(.2, 1.7))), g.uniform(.004, .013), g.uniform(.004, .015), shade(RUST, g.uniform(.7, 1.2)), yf - .0655, i)
    for i in range(26): z, y = g.choice((.10, .16, .30, g.uniform(.1, 1.6))), g.uniform(yf + .05, yb - .1); n = 8; s.add([(x1 + .0008, y + .014 * g.uniform(.4, 1) * math.cos(6.28 * k / n), z + .014 * g.uniform(.4, 1) * math.sin(6.28 * k / n)) for k in range(n)], [list(range(n))], shade(RUST, g.uniform(.7, 1.2)), closed=False)
    s.emit(); m = Shape("Fridge_Papers", 40); y = yf - .067
    for i, (x, z, w, h, t, c, pic) in enumerate(((1.86, 1.50, .11, .16, -4, PAPER, 0), (2.03, 1.56, .10, .12, 5, (.90, .88, .82, 1), 1), (2.20, 1.50, .13, .10, -3, (.90, .88, .82, 1), 1), (2.05, .98, .15, .20, 3, (.86, .82, .68, 1), 0), (2.25, .92, .09, .11, -7, (.90, .88, .82, 1), 1), (1.88, .95, .10, .13, 6, (.74, .80, .80, 1), 0))):
        with m.at((x, y, z), 0, pitch=t):
            m.cloth(lambda a, b, w=w, h=h: ((a - .5) * w, -.002 - .010 * (1 - b) ** 3, (b - .5) * h), 3, 6, .001, c)
            if pic: m.box((0, -.0065, .006), (w - .018, .0012, h - .034), (.46, .52, .48, 1), ch=0); m.lump((.0, -.0075, .0), .015, (.62, .46, .36, 1), noise=0, n=7, m=4, k=1.3) if i % 2 else m.prism([(-w * .4, -.02), (-.01, .02), (.02, .0), (w * .4, .018), (w * .4, -.02)], .001, (.34, .42, .30, 1), 'y', (0, -.0078, 0))
            else: [m.box((-.01 * (j % 2), -.0045 - .0005 * j, h * .32 - .019 * j), (w * (.7 - .12 * (j % 3)), .0008, .003), (.40, .42, .48, 1), ch=0) for j in range(int(h / .024))]
            m.lathe([(0, -.012), (.013, -.011), (.014, -.004), (0, -.003)], ((.66, .20, .16, 1), (.22, .44, .56, 1), (.80, .62, .18, 1), (.30, .52, .32, 1))[i % 4], 12, 'y', (0, 0, h * .42))
    m.emit()
    t = Shape("Fridge_Top", 40); z = 1.757                # a basket, jars, a trailing plant on the old fridge
    for i in range(6): a = .012 * i; t.tube([(1.86 + (.13 + .004 * i) * math.cos(q), 6.78 + (.15 + .004 * i) * math.sin(q), z + .012 + .024 * i) for q in [6.2832 * j / 22 for j in range(22)]], .0125, shade((.58, .44, .28, 1), 1.1 if i % 2 else .9), 6, loop=True)
    t.box((1.86, 6.78, z + .006), (.24, .28, .012), (.50, .38, .24, 1), ch=0); [t.lump((1.82 + .05 * (i % 3), 6.72 + .05 * (i % 4), z + .09 + .02 * (i % 2)), .05, ((.72, .46, .22, 1), (.66, .30, .18, 1), (.60, .44, .24, 1))[i % 3], noise=.05, seed=i, n=9, m=6) for i in range(7)]
    R.crock(t, 2.09, 6.88, z, r=.08, h=.20, lid=True); a = P.pot(t, 2.26, 6.72, z, r=.075, h=.13, col=(.30, .42, .44, 1)); t.emit(); v = Shape("Fridge_Plant", 60); P.pothos(v, 2.26, 6.72, a, r=.07, seed=9, vines=6, fall=.95, toward=-.2, wide=1.4, size=.085); v.emit()


def pantry():
    """planks on iron pins from the fridge to the corner: everything she puts up in summer"""
    s = Shape("Pantry_Shelves", 40); g = random.Random(17); x0, x1 = 2.56, 4.50; zs = (.12, .60, 1.02, 1.42, 1.80, 2.16)
    for x in (x0, (x0 + x1) / 2, x1): s.box((x, 6.93, 1.16), (.045, .28, 2.32), shade(WOOD, .9), ch=.005)
    for z in zs: s.box(((x0 + x1) / 2, 6.93, z), (x1 - x0 + .06, .30, .032), shade(WOOD, g.uniform(.95, 1.15)), ch=.006)
    C = ((.68, .24, .16, 1), (.80, .58, .22, 1), (.40, .42, .20, 1), (.56, .16, .22, 1), (.84, .74, .46, 1), (.52, .30, .16, 1), (.34, .20, .30, 1)); xm = (x0 + x1) / 2
    for z, rows in ((1.036, 2), (1.436, 2), (1.816, 1)):
        for a, b in ((x0 + .08, xm - .07), (xm + .08, x1 - .07)):
            x = a; cc = g.choice(C)
            while x < b:
                if g.random() < .22: cc = g.choice(C)
                big = g.random() < .35; [R.jar(s, x + g.uniform(-.006, .006), 6.86 + .11 * r, z, r=.045 if big else .038, h=.20 if big else .145, fill=cc, full=g.uniform(.82, .98)) for r in range(rows)]; x += .102 if big else .088
    for i, (x, h) in enumerate(((2.72, .30), (2.96, .24), (3.22, .34))): R.crock(s, x, 6.93, .616, r=.10 + .01 * (i % 2), h=h, lid=i != 1)
    with s.at((3.44 + .34, 6.92, .616)): s.box((0, 0, .11), (.42, .25, .20), (.72, .66, .52, 1), ch=.03); s.prism([(-.125, .0), (.125, .0), (.09, .07), (.03, .10), (-.05, .09)], .42, (.50, .58, .58, 1), 'x', (0, 0, .20)); s.lump((0, -.128, .22), .014, IRON, noise=0, n=8, m=5)
    D.bottle(s, 4.12, 6.88, .616, h=.30, r=.045, col=(.40, .30, .12, 1)); D.bottle(s, 4.26, 6.93, .616, h=.27, r=.05, col=(.30, .40, .24, 1)); D.bottle(s, 4.38, 6.86, .616, h=.24, r=.04, col=(.66, .58, .34, 1))
    for i, (x, w) in enumerate(((2.84, .46), (3.32, .36))): [s.tube([(x + (w / 2) * ca, 6.92 + .125 * sa, .15 + .030 * j) for ca, sa in [(max(-1, min(1, 1.25 * math.cos(q))), max(-1, min(1, 1.25 * math.sin(q)))) for q in [6.2832 * k / 20 for k in range(20)]]], .016, shade((.62, .47, .29, 1), .9 + .12 * (j % 2)), 6, loop=True) for j in range(8)]; s.box((x, 6.92, .145), (w - .03, .22, .02), (.4, .3, .2, 1), ch=0); [s.lump((x - w / 2 + .08 + .085 * k, 6.90 + .04 * (k % 2), .33), .055, ((.64, .46, .28, 1), (.72, .56, .34, 1)) [i], noise=.08, seed=k + i * 9, n=8, m=6) for k in range(int(w / .09))]
    for i in range(3): sack(s, 3.78 + .25 * i, 6.91, .136, .21, .17, .30 - .03 * (i % 2), (.78, .72, .58, 1), i)
    for i in range(5): s.box((2.72 + .30 * i, 6.93, 2.176 + .09), (.24, .24, .18), ((.66, .52, .34, 1), (.40, .48, .52, 1), (.72, .64, .48, 1))[i % 3], yaw=g.uniform(-5, 5), ch=.012) if i != 2 else kettle(s, 3.32, 6.93, 2.176, 30, (.56, .22, .16, 1))
    s.emit(); b = Shape("Hanging_Herbs", 60)
    for i, (x, y) in enumerate(((2.9, 6.1), (2.9, 5.75), (-2.75, 5.9), (-2.75, 5.55), (4.35, 6.35))):
        b.tube([(x, y, CEIL - .15), (x, y, CEIL - .24)], .003, (.60, .50, .34, 1), 5); q = random.Random(i)
        for j in range(20): a = q.uniform(0, 6.28); L = q.uniform(.20, .34); e = (x + .09 * math.cos(a) * q.random(), y + .09 * math.sin(a) * q.random(), CEIL - .24 - L); b.tube([(x, y, CEIL - .24), ((x + e[0]) / 2, (y + e[1]) / 2, CEIL - .24 - L * .5), e], .0025, (.44, .42, .26, 1), 4); [P.leaf(b, (lerp(x, e[0], t), lerp(y, e[1], t), CEIL - .24 - L * t), q.uniform(0, 6.28), .035, .014, ((.42, .46, .26, 1), (.50, .44, .52, 1), (.56, .50, .30, 1))[i % 3], up=-.5) for t in (.55, .8, 1.)]
    b.emit()


def sack(s, x, y, z, w, d, h, c, seed=0):
    """a cloth sack of flour standing on z: a slumped square body, its neck rolled down"""
    L = []
    for t, f in ((0, .90), (.04, 1.), (.30, 1.06), (.62, 1.0), (.82, .86), (.90, .80), (.94, .88), (1.0, .88), (1.0, .76), (.93, .70)):
        L.append([(x + f * (w / 2) * max(-1, min(1, 1.3 * math.cos(a))) * (1 + .05 * math.sin(3 * a + seed + 4 * t)), y + f * (d / 2) * max(-1, min(1, 1.3 * math.sin(a))) * (1 + .06 * math.sin(2 * a + seed * 2 + 5 * t)), z + h * t + (.012 * math.sin(2 * a + seed) if t > .6 else 0)) for a in [6.2832 * i / 24 for i in range(24)]])
    s.loft(L, c)


def island():
    """an old joiner's bench with a new top: turned legs, a slatted shelf, drawers on its west side"""
    s = Shape("Island", 40); x, y0, y1, h = .0, 2.85, 4.95, .96; g = random.Random(4); n = 9
    for i in range(n): s.box((x - .63 + 1.26 * (i + .5) / n, (y0 + y1) / 2, h - .035), (1.26 / n - .0015, y1 - y0, .07), shade(BUTCHER, g.uniform(.84, 1.12)), ch=.004)
    for yy in (y0 + .03, y1 - .03): s.box((x, yy, h - .035), (1.28, .07, .074), shade(BUTCHER, .8), ch=.006)
    for a in (-.52, .52):
        for yy in (y0 + .14, y1 - .14): s.box((a, yy, .79), (.11, .11, .20), WOOD, ch=.006); s.lathe([(.030, 0), (.045, .02), (.050, .05), (.032, .09), (.040, .16), (.054, .30), (.052, .48), (.036, .58), (.050, .62), (.036, .66), (.052, .69)], WOOD, 16, 'z', (a, yy, 0))
        s.box((a, (y0 + y1) / 2, .805), (.03, y1 - y0 - .38, .17), WOOD, ch=.004)
    for yy in (y0 + .14, y1 - .14): s.box((0, yy, .805), (.94, .03, .17), WOOD, ch=.004)
    with s.at((-.535, (y0 + y1) / 2, 0), -90): [R.drawers(s, a, a + .50, .735, .875, 0., shade(WOOD, 1.1), metal=R.BRASS) for a in (-.66, .16)]
    for a in (-.52, .52): s.box((a, (y0 + y1) / 2, .20), (.05, y1 - y0 - .2, .05), WOOD, ch=.004)
    for i in range(16): s.box((0, lerp(y0 + .17, y1 - .17, i / 15), .235), (1.10, .095, .022), shade(WOOD, g.uniform(.85, 1.15)), ch=.003)
    # on its shelf: pots, a preserving kettle, a basket of onions, flour
    z = .246; s.lathe([(0, 0), (.17, 0), (.185, .02), (.19, .24), (.20, .245), (.20, .255), (.18, .255), (.175, .02), (0, .015)], (.40, .46, .50, 1), 26, 'z', (.20, 3.30, z)); [s.tube([(.20 + k * .19, 3.30 - .05, z + .19), (.20 + k * .235, 3.30 - .04, z + .21), (.20 + k * .235, 3.30 + .04, z + .21), (.20 + k * .19, 3.30 + .05, z + .19)], .008, IRON, 7) for k in (-1, 1)]
    D.pan(s, -.24, 3.22, z, r=.14, h=.10, col=(.62, .38, .24, 1), yaw=40, lid=True); D.pan(s, -.20, 3.62, z, r=.12, h=.08, col=R.STEEL, yaw=-30); D.pan(s, .22, 3.74, z, r=.15, h=.07, col=IRON, yaw=200)
    for j in range(7): s.tube([(.06 + (.24 + .005 * j) * math.cos(q), 4.30 + (.18 + .005 * j) * math.sin(q), z + .014 + .027 * j) for q in [6.2832 * k / 24 for k in range(24)]], .014, shade((.60, .46, .28, 1), .9 + .14 * (j % 2)), 6, loop=True)
    s.box((.06, 4.30, z + .01), (.40, .28, .02), (.4, .3, .2, 1), ch=0); [s.lump((-.08 + .085 * (i % 4), 4.20 + .09 * (i // 4), z + .17), .052, ((.70, .48, .24, 1), (.56, .24, .30, 1))[i % 3 == 0], noise=.03, seed=i, n=10, m=7) for i in range(11)]
    sack(s, -.30, 4.66, z, .22, .15, .30, (.82, .78, .66, 1), 3); sack(s, .27, 4.66, z, .20, .15, .25, (.70, .60, .44, 1), 5); s.emit()
    c = Shape("Casserole_Dish", 40); x, y, z = .22, 4.55, h; BL = (.44, .54, .62, 1)
    E = lambda a, b, zz, r=.07: [(x + p, y + q, z + zz) for p, q in _rr(-a, a, -b, b, r)]
    c.loft([E(.165, .115, 0), E(.175, .125, .01), E(.190, .140, .070), E(.196, .146, .074), E(.196, .146, .080), E(.182, .132, .080), E(.170, .120, .02), E(.10, .07, .016)], BL)
    for k in (-1, 1): c.tube([(x + k * .188, y - .05, z + .062), (x + k * .225, y - .04, z + .066), (x + k * .225, y + .04, z + .066), (x + k * .188, y + .05, z + .062)], .010, BL, 8)
    c.emit(); f = Shape("Casserole_Foil", 20)              # pressed back over it: the dents of fingers all along one edge
    def foil(a, b):
        u, v = (2 * a - 1) * .222, (2 * b - 1) * .172; e = max(abs(u) - .192, abs(v) - .142, 0.) / .03; d = .0035 * (noise(u * 60, v * 60, 2) - .5) + .006 * (noise(u * 22, v * 22, 4) - .5)
        for k in range(5): d -= .012 * math.exp(-(((u + .10 - .052 * k) / .013) ** 2 + ((v + .118 - .008 * (k % 2)) / .016) ** 2))
        return (x + u * (1 - .12 * e), y + v * (1 - .14 * e), z + .088 + d - .036 * e)
    f.cloth(foil, 34, 26, .0016, (.74, .75, .75, 1), lambda a, b: shade((.74, .75, .75, 1), .80 + .4 * noise(a * 26, b * 20, 7))); f.emit()
    # the coffee maker, its glass pot half full; sugar, cream, spoons on a tin tray; yesterday's paper of seeds
    c = Shape("Coffee_Maker", 40); z = h
    with c.at((.27, 3.34, z), 96): c.box((0, .075, .17), (.19, .09, .34), (.15, .15, .155, 1), ch=.014); c.box((0, 0, .018), (.20, .24, .036), (.15, .15, .155, 1), ch=.012); c.box((0, -.005, .305), (.20, .24, .075), (.17, .17, .175, 1), ch=.016); c.lathe([(0, 0), (.066, 0), (.066, .006), (0, .006)], R.STEEL, 22, 'z', (0, -.035, .037)); c.box((.06, -.127, .30), (.03, .004, .016), (.70, .22, .14, 1), ch=0); c.box((-.085, .124, .17), (.02, .006, .22), (.55, .62, .64, 1), ch=0)
    c.emit(); c = Shape("Coffee_Pot", 40)
    with c.at((.27, 3.34, z), 96): c.lathe([(0, 0), (.055, 0), (.066, .012), (.070, .05), (.060, .095), (.046, .115), (.050, .125), (.046, .125), (.042, .112), (.056, .09), (.064, .05), (.060, .014), (0, .008)], (.74, .78, .76, .55), 24, 'z', (0, -.035, .046)); c.lathe([(0, .009), (.0585, .014), (.0625, .05), (.061, .066), (0, .066)], (.16, .09, .05, 1), 24, 'z', (0, -.035, .046)); c.lathe([(.048, .120), (.052, .120), (.052, .134), (.02, .142), (0, .142)], (.14, .14, .145, 1), 22, 'z', (0, -.035, .046)); c.tube([(0, -.098, .165), (0, -.145, .160), (0, -.150, .10), (0, -.105, .075)], [.009, .010, .010, .008], (.14, .14, .145, 1), 8)
    c.emit(); c = Shape("Island_Things", 40)
    with c.at((-.30, 3.62, z), 8):
        c.prism(_rr(-.19, .19, -.13, .13, .03), .008, (.52, .30, .22, 1), 'z', (0, 0, .004)); c.tube([(a, b, .012) for a, b in _rr(-.185, .185, -.125, .125, .03)], .005, (.46, .26, .19, 1), 6, loop=True); c.lathe([(0, 0), (.042, 0), (.048, .02), (.046, .07), (.050, .075), (.03, .088), (.008, .090), (.010, .102), (0, .106)], CERAMIC, 20, 'z', (-.10, .03, .008)); c.lathe([(0, 0), (.030, 0), (.038, .03), (.030, .08), (.034, .095), (.030, .095), (.026, .08), (.033, .03), (0, .01)], (.58, .66, .66, 1), 20, 'z', (.02, .04, .008)); c.lathe([(0, 0), (.032, 0), (.034, .09), (.031, .09), (.028, .01), (0, .008)], (.66, .50, .34, 1), 18, 'z', (.12, .03, .008)); [c.tube([(.12 + .008 * math.cos(i), .03 + .008 * math.sin(i), .02), (.12 + .028 * math.cos(i * 1.7), .03 + .028 * math.sin(i * 1.7), .15 + .01 * (i % 3))], .003, R.STEEL, 5) for i in range(5)]; [c.lump((.12 + .029 * math.cos(i * 1.7), .03 + .029 * math.sin(i * 1.7), .158 + .01 * (i % 3)), .011, R.STEEL, k=1.5, noise=0, n=7, m=4) for i in range(5)]
    for i in range(7): with_ = (-.18 + .05 * i, 4.18 + .018 * (i * 5 % 3)); c.box((with_[0], with_[1], z + .002 + .0013 * i), (.075, .105, .0018), ((.66, .30, .20, 1), (.44, .54, .30, 1), (.84, .76, .50, 1))[i % 3], yaw=-20 + 11 * i, ch=0); c.box((with_[0], with_[1], z + .0032 + .0013 * i), (.045, .05, .0008), PAPER, yaw=-20 + 11 * i, ch=0)
    c.lathe([(0, 0), (.09, 0), (.15, .065), (.155, .075), (.145, .075), (.085, .012), (0, .01)], (.44, .30, .18, 1), 28, 'z', (.10, 3.92, z)); [c.lump((.10 + .062 * math.cos(1.05 * i), 3.92 + .062 * math.sin(1.05 * i), z + .060), .036, ((.66, .22, .14, 1), (.78, .58, .18, 1), (.62, .28, .14, 1))[i % 3], noise=.03, seed=i, n=10, m=7) for i in range(6)]; c.lump((.10, 3.92, z + .085), .037, (.70, .26, .15, 1), noise=.03, n=10, m=7)
    c.emit()
    for i, (a, b) in enumerate(((-.98, 3.15), (.95, 4.25))):   # two stools that never matched
        s = Shape(f"Stool_{i}", 40); cc = (shade(WOOD, .9), (.44, .50, .46, 1))[i]
        with s.at((a, b, 0), 20 * i):
            s.lathe([(0, .655), (.15, .655), (.172, .664), (.176, .680), (.168, .694), (.10, .690), (0, .684)], cc, 24)
            for k in range(4): q = math.pi / 4 + k * math.pi / 2; s.tube([(.11 * math.cos(q), .11 * math.sin(q), .66), (.20 * math.cos(q), .20 * math.sin(q), 0)], [.016, .021], cc, 9)
            for zz, f in ((.22, .172), (.40, .150)): [s.rod((f * math.cos(math.pi / 4 + k * 1.5708), f * math.sin(math.pi / 4 + k * 1.5708), zz + .05 * (k % 2)), (f * math.cos(math.pi / 4 + (k + 1) * 1.5708), f * math.sin(math.pi / 4 + (k + 1) * 1.5708), zz + .05 * (k % 2)), .010, cc, 7) for k in range(4)]
        s.emit()


def kitchen_floor():
    """what is out because of the tap, and what always stands there"""
    s = Shape("Sink_Mat", 50); g = random.Random(6)
    from _props.deep_ramos import make_braided_rug
    make_braided_rug("Sink_Rug", -2.0, 5.78, .62, .36, yaw=.06, cols=((.48, .30, .24, 1), (.30, .36, .40, 1), (.66, .56, .40, 1), (.40, .44, .34, 1)))
    b = Shape("Bucket", 40); b.lathe([(0, 0), (.115, 0), (.120, .006), (.150, .27), (.158, .275), (.158, .285), (.146, .285), (.114, .012), (0, .010)], (.56, .57, .56, 1), 28, 'z', (-1.16, 5.90, 0)); b.lathe([(0, .19), (.136, .19), (.136, .194), (0, .194)], (.46, .52, .52, 1), 28, 'z', (-1.16, 5.90, 0)); b.tube([(-1.315, 5.90, .262), (-1.30, 5.80, .25), (-1.16, 5.735, .235), (-1.02, 5.80, .25), (-1.005, 5.90, .262)], .0045, IRON, 6); b.emit()
    t = Shape("Toolbox", 40); c = (.50, .16, .13, 1)
    with t.at((-2.86, 5.66, 0), 24):
        for k in (-1, 1): t.box((0, k * .10, .075), (.44, .008, .15), c, ch=.002); t.box((k * .218, 0, .085), (.008, .20, .17), c, ch=.002)
        t.box((0, 0, .006), (.44, .20, .010), c, ch=0); t.box((0, .165, .165), (.44, .15, .010), c, roll=58, ch=.002); t.box((0, .02, .115), (.42, .13, .006), (.62, .60, .54, 1), ch=0); [t.box((0, .02 + k * .062, .128), (.42, .006, .03), (.62, .60, .54, 1), ch=0) for k in (-1, 1)]
        for i in range(5): t.rod((-.17 + .03 * i, .0 + .014 * i, .124), (.02 + .03 * i, .012 * i - .02, .124), .0045, R.STEEL, 6); t.rod((.02 + .03 * i, .012 * i - .02, .125), (.11 + .03 * i, .012 * i - .025, .126), .011, ((.80, .60, .14, 1), (.16, .30, .48, 1), (.16, .16, .16, 1))[i % 3], 8)
        t.lathe([(.020, 0), (.032, 0), (.032, .018), (.020, .018)], (.88, .87, .82, 1), 18, 'z', (-.15, .05, .12), loop=True)
    with t.at((-2.33, 5.52, .024), -35): wrench(t, .8)
    with t.at((-2.43, 5.95, .03), 70): t.box((0, 0, 0), (.14, .05, .05), (.22, .22, .22, 1), ch=.012); t.lathe([(0, .07), (.030, .07), (.033, .10), (.029, .10), (.026, .075), (0, .074)], (.86, .86, .82, 1), 18, 'x')
    t.emit(); I.make_basket("Laundry", -5.02, 4.35, r=.24, h=.40, seed=5, name="Laundry_Basket")
    b = Shape("Broom", 40); b.tube([(-3.52, 7.02, .32), (-3.46, 7.055, 1.46)], .012, (.62, .48, .30, 1), 8); [b.tube([(-3.525 + .01 * (i - 6) * .4, 7.015, .34), (-3.53 + .016 * (i - 6), 6.99 + .02 * (i % 3), .01)], [.007, .009], shade((.74, .60, .32, 1), .85 + .05 * (i % 5)), 5) for i in range(13)]; b.box((-3.522, 7.016, .31), (.11, .035, .04), (.50, .20, .16, 1), ch=.006); b.emit()
    p = Shape("Corner_Plant", 60); a = P.pot(p, -5.02, 6.62, 0., r=.17, h=.30); P.monstera(p, -5.02, 6.62, a, h=.95, n=11, seed=3, size=.30, spread=.44); p.emit()
    # trash by the pantry, boots by the back door, her gardening things on pegs
    s.lathe([(0, 0), (.16, 0), (.165, .01), (.19, .58), (.20, .585), (.20, .60), (.185, .60), (.16, .02), (0, .015)], (.50, .54, .52, 1), 26, 'z', (4.98, 6.72, 0)); s.lathe([(0, .675), (.02, .672), (.12, .648), (.196, .615), (.204, .603), (.0, .603)][::-1], (.54, .58, .56, 1), 26, 'z', (4.98, 6.72, 0)); s.emit()
    from _props.deep_ramos import boot
    from _props.deep_in import Solid
    S = Solid(); [boot(S, x, y, 0., yw, (.24, .30, .24, 1), side=k, slump=.1) for x, y, yw, k in ((-3.62 - .0, 6.66, -1.5, -1), (-3.47, 6.70, -1.35, 1))]; S.emit("Garden_Boots")
    I.make_coat_hooks("Back", (XW + .018, 5.35, 1.72), '+X', w=.80, hooks=4, col=WOOD, hang=(('shirt', 0, 0), ('hoodie', 2, 2)), seed=4)
    h = Shape("Straw_Hat", 40)
    with h.at((XW + .075, 4.72, 1.80), 90):
        with h.at((0, 0, 0), 0, roll=90): h.lathe([(.0, .10), (.05, .10), (.088, .085), (.10, .03), (.105, .012), (.20, .0), (.21, -.004), (.20, -.008), (.10, .004), (.09, .07), (0, .09)], (.76, .64, .40, 1), 28); h.lathe([(.1005, .016), (.106, .016), (.102, .040), (.097, .040)], (.44, .26, .20, 1), 28, loop=True)
    h.emit(); m = B.Mass("Clock")
    with m.at(XW + .018, 4.05, 0, yaw=math.pi / 2): B.wall_clock(m, 0., 2.10, r=.17, hour=8.25, col=(.40, .27, .17, 1)); B.screw_plate(m, -.35, .30, kind='outlet'); B.screw_plate(m, 2.10, 1.20)
    m.done(); c = Shape("Calendar", 40)
    with W.on_wall(c, 'W', XW + .018):
        u = 6.10; c.box((u, -.005, 1.62), (.32, .010, .50), (.84, .80, .70, 1), ch=.002); c.box((u, -.011, 1.75), (.29, .003, .21), (.42, .54, .50, 1), ch=0); c.prism([(u - .145, 1.645), (u - .145, 1.70), (u - .05, 1.74), (u + .02, 1.69), (u + .145, 1.73), (u + .145, 1.645)], .003, (.36, .42, .26, 1), 'y', (0, -.0135, 0)); c.cloth(lambda a, b: (u + (a - .5) * .30, -.011 - .014 * (1 - b) ** 2, 1.385 + .24 * b), 4, 6, .001, PAPER); [c.box((u - .12 + .04 * i, -.0148 - .008 * ((j + .5) / 5) ** 2, 1.585 - .042 * j), (.030, .0015, .028), (.78, .74, .64, 1), ch=0) for i in range(7) for j in range(5)]; c.lathe([(0, -.014), (.006, -.012), (.004, 0)], R.BRASS, 8, 'y', (u, -.01, 1.86))
    c.emit()
    # a schoolroom globe of light over the sink side, a bare enamel shade over the island
    for nm, x, y, L in (("Ceiling_Lamp", -2.0, 5.55, .20), ("Island_Lamp", .10, 3.95, .62)):
        s = Shape(nm, 40); z = CEIL - (0 if x < -1 else .15); s.lathe([(0, 0), (.06, 0), (.055, -.02), (.012, -.035), (0, -.035)][::-1], (.30, .30, .29, 1), 20, 'z', (x, y, z)); s.rod((x, y, z - .02), (x, y, z - L), .006, IRON, 7)
        if x < -1: s.lathe([(.045, 0), (.05, -.02), (.11, -.06), (.135, -.12), (.11, -.18), (.04, -.215), (0, -.22)][::-1], (.92, .88, .76, 1), 24, 'z', (x, y, z - L))
        else: s.lathe([(.03, 0), (.05, -.03), (.16, -.10), (.215, -.15), (.220, -.15), (.168, -.092), (.056, -.02), (.034, .01)][::-1], (.30, .42, .36, 1), 26, 'z', (x, y, z - L), loop=True); s.lathe([(0, -.165), (.022, -.155), (.030, -.13), (.018, -.09), (.014, -.06), (.014, -.02), (.036, -.006), (.036, .012), (0, .03)], [(.96, .90, .70, 1)] * 4 + [IRON] * 5, 14, 'z', (x, y, z - L))
        s.emit()


def east_sill():
    z = .968; r = Shape("Sill_Radio", 40); c = (.48, .32, .20, 1)
    with r.at((5.285, 3.10, z), -90 - 8):                 # its face to the room
        r.prism(_rr(-.15, .15, 0, .17, .035), .11, c, 'y'); r.prism(_rr(-.138, .03, .018, .152, .02), .006, (.66, .56, .38, 1), 'y', (0, -.057, 0)); [r.box((-.124 + .0185 * i, -.0625, .085), (.006, .006, .118), shade(c, .8), ch=0) for i in range(8)]
        r.lathe([(0, -.008), (.040, -.007), (.043, 0), (0, 0)], (.88, .80, .58, 1), 24, 'y', (.088, -.055, .105)); r.box((.096, -.064, .114), (.003, .002, .036), (.60, .18, .12, 1), roll=0, pitch=35, ch=0); [r.lathe([(0, -.020), (.011, -.018), (.013, 0), (0, 0)], (.20, .15, .11, 1), 14, 'y', (x, -.055, .038)) for x in (.062, .114)]; r.tube([(.12, .03, .16), (.16, .04, .40)], .0025, R.STEEL, 5); r.tube([(-.05, .035, .172), (-.05, .035, .19), (.05, .035, .19), (.05, .035, .172)], .006, shade(c, .7), 7)
    r.emit(); from _props.deep_desert import root
    d = Shape("Sill_Driftwood", 50); DR = (.62, .56, .48, 1); root(d, [(5.24, 3.84, z + .035), (5.27, 3.95, z + .055), (5.25, 4.07, z + .045), (5.29, 4.22, z + .060)], .034, .014, DR, 3, n=10, fine=5); root(d, [(5.265, 4.0, z + .05), (5.31, 4.06, z + .09), (5.30, 4.12, z + .135)], .016, .006, shade(DR, 1.1), 5, n=8); root(d, [(5.21, 2.66, z + .018), (5.23, 2.76, z + .026), (5.22, 2.86, z + .018)], .017, .009, shade(DR, .9), 8, n=8); d.emit()
    v = Shape("Sill_Plants", 60); a = P.pot(v, 5.29, 3.52, z, r=.062, h=.11); P.bushy(v, 5.29, 3.52, a, h=.20, r=.12, n=40, seed=12, size=.055, col=(.28, .46, .16, 1)); a = P.pot(v, 5.30, 3.70, z, r=.05, h=.09, col=(.70, .66, .56, 1)); P.rosette(v, 5.30, 3.70, a, r=.06, seed=3); v.emit()
    c = Shape("E_Curtain_Rod", 40); c.rod((5.30, 2.38, 2.30), (5.30, 4.62, 2.30), .011, IRON, 9); [c.lump((5.30, y, 2.30), .022, IRON, noise=0, n=9, m=6) for y in (2.37, 4.63)]; [c.tube([(5.385, y, 2.28), (5.33, y, 2.28), (5.30, y, 2.29)], .007, IRON, 7) for y in (2.44, 3.5, 4.56)]; c.emit()
    curtains("Window_E_Curtain", 'E', 5.30, [(-4.60, -4.20, 1), (-2.80, -2.40, -1)], 2.285, .99, (.58, .66, .50, 1), seed=2)


def curtains(name, k, at, spans, zt, zb, col, seed=0, folds=5, deep=.030, t=.004, tie=None, stripe=None):
    """cloth on a rod at `at` (on a wall frame, hanging from it): spans (u0, u1, which side it is drawn to)"""
    s = Shape(name, 60)
    with W.on_wall(s, k, at):
        for i, (a, b, sd) in enumerate(spans):
            ph = seed * 1.7 + i * 2.1
            def fn(p, q, a=a, b=b, sd=sd):
                z = lerp(zb, zt, q); g_ = 1.
                if tie: g_ = 1 - .55 * math.exp(-((z - tie) / .22) ** 2)
                e = a if sd > 0 else b; u = lerp(a, b, p); u = e + (u - e) * g_ * (1 + .06 * (1 - q))
                return (u, deep * (.5 + .5 * g_) * (.55 + .45 * (1 - q)) * math.sin(6.2832 * folds * p + ph + .6 * math.sin(3 * q + ph)) + .006 * math.sin(4 * q + 9 * p), z)
            s.cloth(fn, folds * 8, 14, t, col, (lambda p, q: stripe if q < .06 or .09 < q < .11 else None) if stripe else None)
            for j in range(folds + 1): u = lerp(a, b, j / folds); s.tube([(u + .0, .013 * math.cos(q), zt + .012 + .013 * math.sin(q)) for q in [6.2832 * m / 10 for m in range(10)]], .0025, IRON, 5, loop=True)
    s.emit()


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
    I.make_framed("Foyer_Mirror", (PW[1] + .018, 1.0, 1.58), '+X', .46, .62, bar=.05, deep=.03, mat=.004, picture='boat', col=(.50, .36, .22, 1), seed=2, name="Foyer_Mirror_Frame", picture_name="Foyer_Mirror_Backing"); m = Shape("Foyer_Mirror_Glass", 40); m.box((PW[1] + .046, 1.0, 1.58), (.005, .38, .54), (.66, .72, .72, 1), ch=.002); m.emit()
    for i, (y, z_, w, h, pc) in enumerate(((1.56, 1.66, .20, .26, 'flower'), (1.56, 1.33, .16, .20, 'bayou'))): I.make_framed(f"Foyer_Photo_{i}", (PW[1] + .018, y, z_), '+X', w, h, bar=.022, deep=.018, mat=.02, picture=pc, col=WOODD, seed=i + 4)
    # bench, coats over it, what came in from the garden
    b = Shape("Foyer_Bench", 40); c = (.46, .34, .22, 1); x0, x1, y0, y1 = .86, 1.20, 1.02, 1.84
    for i in range(3): b.box((lerp(x0, x1, (i + .5) / 3), (y0 + y1) / 2, .435), (.110, y1 - y0, .028), shade(c, (1., .9, 1.1)[i]), ch=.005)
    for y in (y0 + .10, y1 - .10): b.prism([(-.15, 0), (-.07, 0), (-.03, .10), (.03, .10), (.07, 0), (.15, 0), (.13, .42), (-.13, .42)], .03, c, 'y', (1.03, y, 0))
    b.box((1.03, (y0 + y1) / 2, .22), (.03, y1 - y0 - .2, .09), c, ch=.004); b.emit()
    I.make_coat_hooks("Foyer", (PE[0] - .018, 1.43, 1.74), '-X', w=.78, hooks=4, col=WOOD, hang=(('coat', 0, 1), ('shirt', 1, 3), ('hoodie', 3, 5)), seed=2)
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
    with m.at(PE[0] - .018, 0, 0, yaw=-math.pi / 2): B.screw_plate(m, -.94, 1.20)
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
    s = Shape("Sofa", 50)
    with s.at((-4.25, .64, 0), 180): D.sofa(s, w=2.10, d=.90, seats=3, col=(.34, .40, .32, 1), seed=3)
    s.emit(); q = Shape("Sofa_Quilt", 50); cs = ((.56, .24, .18, 1), (.80, .72, .54, 1), (.34, .42, .50, 1), (.70, .50, .24, 1), (.44, .48, .34, 1))
    with q.at((-3.30, .62, 0), 90): D.drape(q, -.34, .34, [(-.215, .30), (-.205, .50), (-.18, .66), (-.10, .735), (.0, .745), (.09, .72), (.15, .60), (.17, .46)], cs[1], seed=4, folds=2, paint=T.patches(cs, 5, 8, 3), fringe=.03)
    with q.at((-4.95, .54, .46), 158, roll=0): D.cushion(q, (0, 0, .20), (.42, .16, .40), (.62, .40, .22, 1), seed=5, r=.07)
    with q.at((-4.58, .52, .46), 190): D.cushion(q, (0, 0, .18), (.38, .15, .36), (.72, .66, .52, 1), seed=6, r=.07)
    q.emit(); s = Shape("Floor_Lamp", 40); x, y = -2.92, .46; s.lathe([(0, 0), (.13, 0), (.135, .012), (.05, .03), (.014, .05), (.011, .06), (.011, 1.48), (.02, 1.50), (.008, 1.52), (0, 1.60)], R.BRASS, 20, 'z', (x, y, 0)); s.lathe([(.19, 1.44), (.195, 1.44), (.115, 1.72), (.110, 1.72)], (.84, .74, .52, 1), 28, 'z', (x, y, 0), loop=True); s.lathe([(0, 1.50), (.022, 1.52), (.030, 1.55), (.018, 1.60), (0, 1.61)], (.96, .90, .70, 1), 12, 'z', (x, y, 0)); [s.rod((x, y, 1.50), (x + .157 * math.cos(q), y + .157 * math.sin(q), 1.58), .005, R.BRASS, 6) for q in (.3, 2.4, 4.5)]; s.tube([(x + .11, y, 0.01), (x + .5, y - .22, .012), (x + 1.2, y - .30, .012)], .004, IRON, 5); s.emit()
    s = Shape("Coffee_Table", 40)
    with s.at((-4.15, 1.75, 0)): D.low_table(s, w=1.06, d=.56, h=.43, col=(.44, .30, .19, 1), boards=4)
    s.emit(); t = Shape("Coffee_Table_Things", 40); z = .432
    for i in range(3): t.box((-4.36 + .012 * i, 1.72, z + .014 + .026 * i), (.25 - .02 * i, .19, .024), ((.34, .42, .44, 1), (.62, .36, .22, 1), (.76, .68, .48, 1))[i], yaw=(8, -5, 14)[i], ch=.003)
    R.mug(t, -3.94, 1.88, z, (.62, .46, .32, 1), yaw=30); [t.tube([(-4.17 + k * .032 + .026 * math.cos(a), 1.90 + .020 * math.sin(a), z + .004) for a in [6.2832 * i / 14 for i in range(14)]], .0016, IRON, 5, loop=True) for k in (-1, 1)]; [t.tube([(-4.17 + k * .058, 1.90, z + .004), (-4.17 + k * .060, 1.99, z + .003)], .0015, IRON, 5) for k in (-1, 1)]
    R.jar(t, -3.95, 1.62, z, r=.038, h=.09, fill=(.82, .74, .56, 1), full=.6, lid=(.62, .58, .48, 1)); t.emit()
    c = Shape("Living_Rug", 50)
    with c.at((-4.02, 1.78, 0)): D.carpet(c, 2.55, 1.95, ((.44, .17, .15, 1), (.20, .23, .32, 1), (.68, .54, .34, 1)), seed=7)
    c.emit()
    I.make_real_bookcase("Living", XW + .018, 1.55, '+X', w=1.24, h=2.02, d=.30, shelves=5, col=(.40, .28, .18, 1), seed=4, fill=('boxes', 'books', 'mixed', 'books', 'things'), top_things=(('vase', -.35, .0), ('basket', .28, 0.)))
    # the set: a wood cabinet, a big tube in a brown case, the recorder on top with a tape half out
    s = Shape("TV_Cabinet", 40)
    with s.at((-1.66, 2.66, 0), -90): w = .78; [s.box((k * w / 2, 0, .24), (.028, .46, .46), (.38, .26, .17, 1), ch=.004) for k in (-1, 1)]; [s.box((0, 0, zz), (w, .46, .026), (.38, .26, .17, 1), ch=.004) for zz in (.03, .255, .468)]; s.box((0, .21, .24), (w, .014, .44), WOODD, ch=0); [s.box((-.33 + .034 * i, -.07, .135), (.028, .19, .185), ((.14, .14, .15, 1), (.20, .22, .26, 1), (.30, .16, .14, 1))[i % 3], ch=.002) for i in range(13)]; [s.box((-.33 + .034 * i, -.166, .15), (.022, .002, .10), (.82, .80, .72, 1), ch=0) for i in range(13)]; s.box((.22, -.02, .135), (.26, .26, .10), (.50, .42, .30, 1), ch=.006)
    s.emit(); s = Shape("TV_Case", 40); c = (.30, .24, .19, 1)
    with s.at((-1.66, 2.66, .482), -90):
        s.box((0, -.04, .25), (.68, .36, .50), c, ch=.016); s.loft([[(a * .30, .14, .25 + b * .22) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(a * .17, .26, .25 + b * .13) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], shade(c, .7)); R.frame(s, -.30, .19, .055, .445, -.236, -.216, .03, shade(c, .6))
        s.panel([(a, b) for a, b in _rr(-.272, .162, .083, .417, .05)], lambda u, v: (u, -.222 - .018 * (1 - ((u + .055) / .25) ** 2) * (1 - ((v - .25) / .19) ** 2), v), .004, (.20, .25, .25, 1), step=.05, out=(0, -1, 0)); [s.lathe([(0, -.026), (.024, -.024), (.028, 0), (0, 0)], (.62, .60, .54, 1), 18, 'y', (.265, -.222, zz)) for zz in (.38, .30)]; [s.box((.265, -.222, .21 - .016 * i), (.09, .006, .006), shade(c, .5), ch=0) for i in range(8)]
        s.box((0, -.05, .545), (.44, .30, .09), (.15, .15, .155, 1), ch=.006); s.box((-.06, -.201, .562), (.22, .004, .034), (.07, .07, .08, 1), ch=0); s.box((.14, -.202, .562), (.07, .004, .022), (.30, .52, .40, 1), ch=0); [s.box((.05 + .03 * i, -.203, .522), (.02, .006, .012), (.44, .44, .44, 1), ch=0) for i in range(5)]; [s.box((k * .19, -.05, .497), (.03, .24, .012), IRON, ch=0) for k in (-1, 1)]
        s.tube([(.06, .02, .59), (.02, .03, .62), (-.16, .06, .98)], .003, R.STEEL, 5); s.tube([(.06, .02, .59), (.10, .03, .62), (.30, .08, .92)], .003, R.STEEL, 5); s.lathe([(0, 0), (.04, 0), (.035, .02), (.012, .035), (0, .036)], IRON, 14, 'z', (.06, .02, .59))
    s.emit(); v = Shape("VCR_Tape", 40)
    with v.at((-1.66, 2.66, .482), -90): v.box((-.06, -.215, .562), (.188, .10, .025), (.12, .12, .13, 1), ch=.003); v.box((-.06, -.24, .5755), (.14, .04, .002), (.84, .82, .74, 1), ch=0)
    v.emit()
    for i, (y, z, w, h, pc) in enumerate(((2.30, 1.84, .30, .36, 'bayou'), (2.68, 1.94, .24, .30, 'flower'), (3.04, 1.80, .30, .24, 'landscape'), (1.40, 1.66, .46, .58, 'leaves'), (.88, 1.84, .26, .32, 'boat'))): I.make_framed(f"Gallery_{i}", (PW[0] - .018, y, z), '-X', w, h, bar=.028, deep=.022, mat=.03, picture=pc, col=(WOODD, (.60, .48, .28, 1), (.34, .24, .16, 1))[i % 3], seed=i + 20)
    a = Shape("Armchair", 50)
    with a.at((-2.92, 2.96, 0), -38): D.club(a, col=(.46, .22, .14, 1), w=.84, d=.80, seed=3)
    with a.at((-2.92, 2.96, 0), -38): D.drape(a, -.30, .22, [(.20, .44), (.26, .60), (.33, .76), (.40, .80), (.455, .66), (.46, .46)], (.62, .56, .42, 1), seed=8, folds=2, paint=D.plaid and (lambda p, q: D.plaid(p, q, (.62, .56, .42, 1), (.34, .38, .36, 1), (.56, .26, .20, 1))), fringe=.04)
    a.emit(); s = Shape("Side_Table", 40); x, y = -3.55, 3.13; [s.lathe([(0, .535), (.19, .535), (.205, .545), (.205, .555), (.195, .562), (0, .562)], (.44, .30, .19, 1), 26, 'z', (x, y, 0)), s.lathe([(.02, .10), (.035, .14), (.022, .20), (.030, .32), (.018, .44), (.05, .535)], (.44, .30, .19, 1), 14, 'z', (x, y, 0))]; [s.tube([(x, y, .16), (x + .11 * math.cos(q), y + .11 * math.sin(q), .11), (x + .20 * math.cos(q), y + .20 * math.sin(q), .02)], [.022, .018, .020], (.44, .30, .19, 1), 8) for q in (.5, 2.6, 4.7)]; s.emit()
    s = Shape("Side_Lamp", 40); D.lamp(s, x - .02, y + .02, .562, h=.42, body=(.38, .48, .46, 1), r=.14); D.open_book(s, x + .11, y - .10, .563, w=.11, h=.16, yaw=.5); s.emit()
    for nm, W_, at in (("Living", LIVW, -4.3),): curtains(f"{nm}_Curtains", 'S', YS + .09, [(-(W_[1] + .16), -(W_[1] - .22), 1), (-(W_[0] + .22), -(W_[0] - .16), -1)], W_[3] + .14, W_[2] - .12, (.76, .66, .48, 1), seed=5)
    r = Shape("S_Curtain_Rods", 40)
    for a, b, z in ((LIVW[0] - .20, LIVW[1] + .20, LIVW[3] + .155), (DINW[0] - .20, DINW[1] + .20, DINW[3] + .155)): r.rod((a, YS + .09, z), (b, YS + .09, z), .011, IRON, 9); [r.lump((x, YS + .09, z), .021, IRON, noise=0, n=9, m=6) for x in (a, b)]; [r.tube([(x, YS + .018, z - .01), (x, YS + .09, z - .004)], .007, IRON, 7) for x in (a + .06, b - .06)]
    r.emit(); s = Shape("Driftwood_Sculpture_0", 50); R.hangwood(s, -1.74, .62, 0., seed=3, k=1.12); s.emit(); s = Shape("Driftwood_Sculpture_1", 50); R.hangwood(s, -1.78, 1.72 - .0, 0., seed=9, k=.62); s.emit()
    loom()


def loom():
    """a four-post floor loom, its breast to the kitchen, a cloth growing on it; the bench she sits on"""
    s = Shape("Loom_Frame", 40); c = (.58, .42, .26, 1); x0, x1, yb, yf = -5.28, -4.14, 2.36, 3.30; xm = (x0 + x1) / 2; ym = 2.80
    for x in (x0, x1):
        for y, h in ((yb, .92), (yf, .92)): s.box((x, y, h / 2), (.055, .065, h), c, ch=.006)
        s.box((x, ym, .68), (.055, .08, 1.36), c, ch=.006)
        for z in (.16, .84): s.box((x, (yb + yf) / 2, z), (.045, yf - yb, .07), shade(c, .94), ch=.005)
        s.bar((x, yb + .03, .20), (x, ym - .03, .80), .035, .03, shade(c, .9))
    for y, z, h in ((yb, .18, .07), (yf, .18, .07), (ym, 1.33, .09), (ym, 1.20, .05)): s.box((xm, y, z), (x1 - x0, .045, h), c, ch=.005)
    L = x1 - x0 - .06
    for y, z, r in ((yf + .03, .90, .030), (yb - .03, .90, .030), (yf - .05, .46, .045), (yb + .06, .46, .065)): s.rod((x0 - .03, y, z), (x1 + .03, y, z), r, shade(c, 1.1), 14)
    for x in (x1 + .05,):                                # ratchet and handles
        for y in (yf - .05, yb + .06): s.lathe([(0, -.012), (.085, -.012), (.085, .012), (0, .012)], shade(c, .8), 16, 'x', (x, y, .46)); [s.rod((x + .0, y, .46), (x, y + .15 * math.cos(a), .46 + .15 * math.sin(a)), .010, c, 7) for a in (.4, 1.97, 3.54, 5.11)]
    # four shafts of heddles hung from the castle; the beater with its reed
    for i in range(4):
        y, dz = ym - .075 + .05 * i, (.03, -.03, .03, -.03)[i]
        for z in (1.12, .64): s.box((xm, y, z + dz), (L - .06, .012, .032), shade(c, 1.15), ch=.002)
        [s.box((lerp(x0 + .10, x1 - .10, j / 40), y, .88 + dz), (.003, .003, .47), (.80, .78, .72, 1), ch=0) for j in range(41)]; [s.rod((x, y, 1.13 + dz), (x, y, 1.31), .003, (.70, .62, .46, 1), 5) for x in (x0 + .25, x1 - .25)]
    yb_ = yf - .24
    for x in (x0 + .035, x1 - .035): s.bar((x, yb_ + .06, .20), (x, yb_, 1.10), .035, .045, c)
    for z in (.82, 1.04): s.box((xm, yb_ + .005, z), (L - .05, .045, .055), shade(c, 1.06), ch=.005)
    [s.box((lerp(x0 + .08, x1 - .08, j / 70), yb_ + .005, .93), (.003, .014, .17), R.STEEL, ch=0) for j in range(71)]
    for i in range(4): s.bar((xm - .24 + .16 * i, yb + .10, .10), (xm - .24 + .16 * i, yf - .08, .07), .055, .022, shade(c, .85)); s.rod((xm - .24 + .16 * i, ym - .05, .085), (xm - .24 + .16 * i, ym - .05, .30), .003, (.70, .62, .46, 1), 5)
    s.rod((x0, yb + .10, .105), (x1, yb + .10, .105), .014, c, 8); s.box((xm, ym - .05, .31), (L - .2, .02, .03), c, ch=.002); [s.rod((x, ym - .05, .31), (x, ym - .05, .60), .004, (.70, .62, .46, 1), 5) for x in (x0 + .2, x1 - .2)]; s.emit()
    w = Shape("Loom_Warp", 40); xa, xb = x0 + .16, x1 - .16; CW_ = ((.72, .62, .42, 1), (.40, .46, .52, 1), (.62, .30, .20, 1), (.80, .74, .60, 1))
    for j in range(64): x = lerp(xa, xb, j / 63); w.tube([(x, yb + .06, .525), (x, yb - .03, .931), (x, ym + .06, .90 + (.03 if j % 2 else -.02)), (x, yf - .26, .935)], .0022, CW_[(j // 8) % 4], 4)
    w.emit(); k = Shape("Loom_Cloth_Woven", 50)           # curling bands nobody has a name for
    def pic(a, b):
        u, v = a * 7.2, b * 7.; q = math.sin(u * 1.1 + 1.7 * math.sin(v * .9)) + math.cos(v * 1.3 + 1.4 * math.sin(u * .7)); return CW_[0] if q > .9 else CW_[2] if q > .2 else CW_[1] if q > -.6 else CW_[3]
    Pth = [(yf - .25, .937), (yf - .10, .936), (yf + .03, .933), (yf + .062, .90), (yf + .045, .80), (yf + .01, .66), (yf - .03, .51), (yf - .05, .508)]
    def fn(a, b): t = b * (len(Pth) - 1); i = min(len(Pth) - 2, int(t)); return (lerp(xa, xb, a), lerp(Pth[i][0], Pth[i + 1][0], t - i), lerp(Pth[i][1], Pth[i + 1][1], t - i))
    k.cloth(fn, 40, 30, .005, CW_[3], pic); k.emit()
    h = Shape("Loom_Shuttle", 40)
    with h.at((xm + .20, yf - .12, .955), 12): h.loft([[(x, r * .9 * math.cos(q), r * .55 * math.sin(q)) for q in [6.2832 * i / 10 for i in range(10)]] for x, r in ((-.17, .003), (-.13, .018), (-.05, .026), (.05, .026), (.13, .018), (.17, .003))], (.44, .28, .16, 1)); h.lathe([(0, -.05), (.014, -.05), (.016, 0), (.014, .05), (0, .05)], (.62, .30, .20, 1), 10, 'x', (0, 0, .012))
    h.emit(); b = Shape("Loom_Bench", 40); b.box((xm, 3.80, .525), (.92, .28, .035), c, ch=.008)
    for x in (xm - .40, xm + .40): b.box((x, 3.80, .255), (.035, .25, .51), c, ch=.005); b.box((x, 3.80, .03), (.05, .32, .05), c, ch=.006)
    b.box((xm, 3.80, .20), (.80, .03, .08), c, ch=.004); g = random.Random(4)
    for i in range(5): x = xm - .30 + .15 * i; q = CW_[i % 4]; b.lathe([(.006, 0), (.020, .004), (.012, .016), (.024, .05), (.022, .10), (.009, .135), (.005, .15)], [WOOD, WOOD, q, q, q, WOOD, WOOD], 14, 'z', (x, 3.84, .543)) if i % 2 else b.lump((x, 3.80, .543 + .045), .05, q, noise=.03, seed=i, n=12, m=8)
    b.emit(); y = Shape("Yarn_Basket", 50); cx, cy = -3.80, 4.10 
    for j in range(8): y.tube([(cx + (.17 + .006 * j) * math.cos(q), cy + (.17 + .006 * j) * math.sin(q), .016 + .030 * j) for q in [6.2832 * k_ / 24 for k_ in range(24)]], .016, shade((.60, .46, .28, 1), .9 + .14 * (j % 2)), 6, loop=True)
    y.lathe([(0, .0), (.17, .0), (.17, .02), (0, .02)], (.4, .3, .2, 1), 20, 'z', (cx, cy, .0)); [y.lump((cx + .09 * math.cos(1.2 * i) * (i < 5), cy + .09 * math.sin(1.2 * i) * (i < 5), .20 + .06 * (i >= 5)), .084, ((.72, .62, .42, 1), (.40, .46, .52, 1), (.62, .30, .20, 1), (.80, .74, .60, 1), (.44, .50, .34, 1), (.56, .36, .44, 1))[i], noise=.03, seed=i, n=12, m=8) for i in range(6)]; y.emit()


# ── dining room ────────────────────────────────────────────────────
def dining_room():
    s = Shape("Dining_Table", 40); x, y, w, d = 4.02, 1.95, 1.56, .92; c = (.46, .32, .20, 1); g = random.Random(5)
    for i in range(6): s.box((x, y - d / 2 + d * (i + .5) / 6, .735), (w, d / 6 - .002, .036), shade(c, g.uniform(.86, 1.14)), ch=.005)
    for k in (-1, 1): s.box((x + k * (w / 2 - .03), y, .735), (.07, d + .01, .038), shade(c, .9), ch=.006); [s.lathe([(.020, 0), (.036, .03), (.026, .07), (.034, .20), (.046, .40), (.030, .50), (.044, .54), (.032, .58), (.046, .61)], c, 16, 'z', (x + k * (w / 2 - .12), y + q * (d / 2 - .11), 0)) for q in (-1, 1)]; [s.box((x + k * (w / 2 - .12), y + q * (d / 2 - .11), .66), (.085, .085, .11), c, ch=.005) for q in (-1, 1)]; s.box((x + k * (w / 2 - .12), y, .665), (.024, d - .30, .09), c, ch=.003); s.box((x, y + k * (d / 2 - .11), .665), (w - .32, .024, .09), c, ch=.003)
    s.emit()
    for i, (cx, cy, yw, cc) in enumerate(((3.66, 1.30, .05, (.44, .30, .19, 1)), (4.42, 1.26, -.10, (.30, .36, .34, 1)), (3.62, 2.62, math.pi - .06, (.34, .24, .16, 1)), (4.48, 2.72, math.pi + .22, (.52, .38, .24, 1)))): I.make_real_chair(f"Chair_{i}", cx, cy, yw, col=cc, cushion=i % 2 == 0, seat_col=(.56, .44, .34, 1) if i % 2 == 0 else None, seed=i + 2, back_h=.90 + .05 * (i % 3), w=.43 + .02 * (i % 2))
    t = Shape("Dining_Table_Things", 40); z = .754
    for i in range(3): t.cloth(lambda a, b, i=i: (4.20 + (a - .5) * .34 + .01 * i, 1.84 + (b - .5) * (.28 - .01 * i), z + .003 + .004 * i + .012 * math.exp(-((b - .5) / .06) ** 2)), 4, 12, .0015, shade((.84, .80, .70, 1), 1 - .04 * i))
    [t.box((4.20 + (.06 if j % 3 else 0) - .01, 1.73 + .018 * j, z + .0145), (.24 if j % 3 else .30, .006, .0006), (.42, .42, .42, 1), ch=0) for j in range(5)]
    R.plate(t, 3.80, 2.05, z, r=.11, col=(.56, .64, .64, 1)); [t.prism([(-.045, -.045), (.045, -.045), (.05, .02), (.03, .05), (-.03, .05), (-.05, .02)], .012, (.68, .48, .28, 1), 'z', (3.79 + .03 * k, 2.06 - .01 * k, z + .020 + .011 * k)) for k in (0, 1)]; t.box((3.97, 2.03, z + .002), (.16, .014, .0025), R.STEEL, yaw=82, ch=0); R.jar(t, 3.94, 2.22, z, r=.036, h=.10, fill=(.52, .14, .18, 1), full=.7); R.mug(t, 3.66, 1.84, z, (.44, .52, .48, 1), yaw=200)
    R.jar(t, 4.02, 1.98, z, r=.045, h=.15, fill=(.62, .74, .70, 1), full=.6); q = random.Random(8)
    for i in range(12): a = q.uniform(0, 6.28); r = q.uniform(.02, .10); e = (4.02 + r * math.cos(a), 1.98 + r * math.sin(a), z + q.uniform(.24, .36)); t.tube([(4.02, 1.98, z + .10), ((4.02 + e[0]) / 2, (1.98 + e[1]) / 2, z + .20), e], .0025, (.36, .46, .24, 1), 5); [P.leaf(t, e, a + 1.05 * k, .035, .018, ((.84, .74, .30, 1), (.70, .36, .40, 1), (.86, .82, .74, 1))[i % 3], up=.5, droop=.5) for k in range(6)]; t.lump(e, .009, (.50, .34, .12, 1), noise=0, n=7, m=4)
    t.emit(); c = Shape("Dining_Rug", 50)
    with c.at((4.02, 1.95, 0)): D.carpet(c, 2.30, 1.95, ((.26, .32, .38, 1), (.52, .42, .28, 1), (.68, .60, .44, 1)), seed=12, medallion=False)
    c.emit(); p = Shape("Dining_Pendant", 40); x, y = 4.05, 1.95; p.lathe([(0, 0), (.06, 0), (.05, -.022), (.01, -.03), (0, -.03)][::-1], IRON, 18, 'z', (x, y, CEIL)); p.tube([(x, y, CEIL - .02), (x, y, 1.98)], .006, IRON, 7); p.lathe([(.035, 1.98), (.06, 1.95), (.19, 1.83), (.24, 1.755), (.245, 1.755), (.196, 1.838), (.065, 1.965), (.04, 1.99)][::-1], (.56, .36, .22, 1), 28, 'z', (x, y, 0), loop=True); p.lathe([(0, 1.74), (.024, 1.75), (.034, 1.78), (.020, 1.83), (.016, 1.90), (.016, 1.95), (.042, 1.97), (.042, 1.99), (0, 2.01)], [(.96, .90, .70, 1)] * 5 + [IRON] * 4, 14, 'z', (x, y, 0)); p.emit()
    hutch(); sideboard()
    I.make_real_bookcase("Cookbooks", PE[1] + .018, 1.0, '+X', w=1.0, h=1.30, d=.28, shelves=3, col=(.60, .56, .44, 1), seed=8, fill=('books', 'mixed', 'books'), top_things=(('plant', -.3, 0.), ('jar', .1, 0.), ('bowl', .34, 0.)))
    for i, (yy, z, w, h, pc) in enumerate(((.78, 1.78, .30, .24, 'boat'), (1.16, 1.84, .24, .32, 'flower'), (1.50, 1.74, .22, .28, 'bayou'))): I.make_framed(f"Dining_Photo_{i}", (PE[1] + .010, yy, z), '+X', w, h, bar=.024, deep=.02, mat=.025, picture=pc, col=(WOODD, (.60, .48, .28, 1))[i % 2], seed=i + 40)
    curtains("Dining_Curtains", 'S', YS + .09, [(-(DINW[1] + .16), -(DINW[1] - .24), 1), (-(DINW[0] + .24), -(DINW[0] - .16), -1)], DINW[3] + .14, .80, (.72, .62, .48, 1), seed=8)
    w = Shape("Weaving_On_Wall", 50)                      # one of hers between the window and the post
    with W.on_wall(w, 'E', XE - .012), w.at((-.62, -.02, 2.02)): T.hanging(w, .56, 1.0, (.70, .60, .42, 1), pieces=((T.rect(-.25, .25, -.16, -.04), (.40, .46, .52, 1)), (T.disc(.05, -.42, .17), (.62, .30, .20, 1)), (T.disc(.08, -.40, .11), (.80, .70, .48, 1)), (T.rect(-.26, .05, -.72, -.62), (.44, .50, .34, 1)), (T.rect(-.05, .26, -.86, -.77), (.62, .30, .20, 1))), seed=3)
    w.emit()


def hutch():
    s, g = Shape("Hutch", 40), Shape("Hutch_Glass", 40); c = (.50, .36, .23, 1)
    with s.at((XE - .02, 1.60, 0), -90):                   # its front to -y here; its back on y 0
        w = 1.24
        for k in (-1, 1): s.box((k * (w / 2 - .015), -.24, .45), (.03, .46, .88), c, ch=.004); s.box((k * (w / 2 - .035), -.17, 1.52), (.028, .30, 1.20), c, ch=.004)
        s.box((0, -.235, .05), (w - .04, .44, .08), shade(c, .8), ch=0); s.box((0, -.25, .905), (w + .05, .52, .034), shade(c, 1.1), ch=.009); s.box((0, -.012, 1.5), (w - .05, .016, 1.24), shade(c, .8), ch=0); s.box((0, -.012, .48), (w - .05, .016, .80), shade(c, .8), ch=0)
        R.drawers(s, -w / 2 + .03, 0, .70, .88, -.46, c, metal=R.BRASS); R.drawers(s, 0, w / 2 - .03, .70, .88, -.46, c, metal=R.BRASS); R.cupboard_door(s, -w / 2 + .03, 0, .09, .69, c, -.46, 1, R.BRASS, 3); R.cupboard_door(s, 0, w / 2 - .03, .09, .69, c, -.46, -1, R.BRASS, 4); s.box((0, -.455, .695), (w - .06, .02, .02), c, ch=0)
        for z in (1.30, 1.70): s.box((0, -.16, z), (w - .08, .27, .024), c, ch=.004); s.box((0, -.285, z + .045), (w - .08, .010, .018), c, ch=.002)
        s.box((0, -.18, 2.12), (w + .0, .34, .03), c, ch=.005); s.prism([(0, 2.13), (-.36, 2.13), (-.42, 2.20), (-.42, 2.22), (0, 2.22)], w + .10, c, 'x')
        for j, z in enumerate((1.312, 1.712)):
            for i in range(5): R.plate(s, -.46 + .23 * i, -.06, z, r=.105 + .008 * (i % 2), col=(CERAMIC, (.56, .66, .70, 1), (.76, .62, .42, 1))[(i + j) % 3], tilt=(0, 14))
        for i in range(4): R.mug(s, -.44 + .28 * i, -.20, 1.712, ((.62, .40, .28, 1), CERAMIC, (.40, .50, .50, 1), (.76, .68, .50, 1))[i], r=.036, h=.07, yaw=-30, full=.1, drink=(.3, .26, .22, 1))
        for i in range(6): R.jar(s, -.50 + .105 * i, -.14, .922, r=.040, h=.13, fill=((.66, .20, .16, 1), (.82, .62, .24, 1), (.50, .16, .26, 1))[i % 3], full=.95)
        s.lathe([(0, 0), (.06, 0), (.085, .03), (.09, .09), (.06, .14), (.035, .15), (.034, .16), (0, .165)], (.42, .52, .54, 1), 24, 'z', (.30, -.22, .922)); s.tube([(.385, -.22, .99), (.44, -.22, 1.02), (.47, -.22, 1.06)], [.014, .011, .009], (.42, .52, .54, 1), 8); s.tube([(.215, -.22, 1.03), (.165, -.22, 1.03), (.165, -.22, .97), (.212, -.22, .96)], .008, (.42, .52, .54, 1), 7); s.lathe([(0, 0), (.055, 0), (.11, .07), (.113, .075), (.105, .075), (.05, .012), (0, .01)], CERAMIC, 24, 'z', (.50, -.20, .922))
    s.emit()


def sideboard():
    s = Shape("Sideboard", 40); c = (.42, .28, .17, 1); x, w = 3.50, 1.40
    with s.at((x, YS + .03, 0), 180):
        s.box((0, -.22, .42), (w, .42, .56), c, ch=.006); s.box((0, -.225, .715), (w + .06, .47, .030), shade(c, 1.12), ch=.008); [s.tube([(a * (w / 2 - .05), -.22 + b * .16, .15), (a * (w / 2 - .02), -.22 + b * .18, 0)], [.020, .013], c, 9) for a in (-1, 1) for b in (-1, 1)]
        R.drawers(s, -w / 2 + .02, -w / 6, .54, .69, -.43, c, metal=R.BRASS); R.drawers(s, -w / 6, w / 6, .15, .69, -.43, c, 3, metal=R.BRASS); R.drawers(s, w / 6, w / 2 - .02, .54, .69, -.43, c, metal=R.BRASS); R.cupboard_door(s, -w / 2 + .02, -w / 6, .15, .53, c, -.43, 1, R.BRASS, 5); R.cupboard_door(s, w / 6, w / 2 - .02, .15, .53, c, -.43, -1, R.BRASS, 6)
    s.emit(); t = Shape("Sideboard_Things", 40); z = .732; y = .36
    t.lathe([(0, 0), (.08, 0), (.14, .05), (.145, .06), (.135, .06), (.075, .012), (0, .01)], (.62, .44, .28, 1), 26, 'z', (3.86, y, z)); [t.lump((3.86 + .06 * math.cos(1.6 * i), y + .06 * math.sin(1.6 * i), z + .055), .034, ((.80, .60, .18, 1), (.60, .68, .28, 1))[i % 2], noise=.03, seed=i, n=10, m=7) for i in range(4)]
    for i, (x, h) in enumerate(((3.06, .17), (3.20, .13))): R.candle(t, x, y + .02 * i, z + .022, r=.022, h=h, lit=False); t.lathe([(0, 0), (.045, 0), (.05, .01), (.03, .016), (.028, .024), (0, .024)], R.BRASS, 18, 'z', (x, y + .02 * i, z))
    for i, (x, w, h, a) in enumerate(((3.38, .13, .17, 196), (3.56, .17, .13, 176))):
        with t.at((x, y - .03, z + .003), a):
            with t.at((0, 0, 0), 0, roll=-12): R.frame(t, -w / 2, w / 2, 0, h, -.008, .008, .016, (WOODD, R.BRASS)[i]); t.box((0, .002, h / 2), (w - .02, .004, h - .02), (.78, .74, .64, 1), ch=0); t.lump((-.012, -.002, h * .52), .020, (.52, .38, .28, 1), k=1.2, noise=0, n=9, m=6); t.prism([(-.045, .018), (.022, .018), (.014, h * .40), (-.036, h * .40)], .003, (.32, .38, .42, 1), 'y', (0, -.002, 0))
            t.box((0, .05, h * .32), (.03, .004, h * .7), WOODD, roll=22, ch=0)
    t.emit()


# ── the back hall ──────────────────────────────────────────────────
def back_hall():
    """east of the kitchen: the tapestry, the stair to the room upstairs, a shut door, a window at the end"""
    x0, x1, y0, y1 = 5.60, 7.50, 4.90, 9.60; PL = (.76, .72, .60, 1); s = Shape("Back_Hall_Walls", 40); wn = (-7.05, -6.15, 1.10, 2.20)
    for k, at, a, b, hs in (('W', x0, y0, y1, [HALL]), ('E', x1, -y1, -y0, []), ('S', y0, -x1, -x0, []), ('N', y1, x0, x1, [(6.05, 6.75, 1.0, 2.1)])):
        with W.on_wall(s, k, at): e = .15 if k in 'NS' else 0.; W.holed(s, a - (0 if k == 'W' else e), b + (0 if k == 'W' else e), -.3, CEIL + .1 if k != 'E' else 5.2, .15 if k != 'W' else .012, shade(PL, .8), [quad(h) for h in hs])
    s.emit(); b = Shape("Back_Hall_Boards", 40)
    with W.on_wall(b, 'E', x1): R.boards(b, -y1, -y0, 0., CEIL, [], PL, h=.16, seed=41, upright=True)
    with W.on_wall(b, 'S', y0): R.boards(b, -x1, -x0, 0., CEIL, [], PL, h=.16, seed=42, upright=True)
    with W.on_wall(b, 'N', y1): R.boards(b, x0, x1, 0., CEIL, [(5.96, 6.84, .90, 2.21)], PL, h=.16, seed=43, upright=True)
    with W.on_wall(b, 'W', x0 + .012): R.boards(b, y0, y1, 0., CEIL, [(HALL[0] - .1, HALL[1] + .1, 0, HALL[3] + .12)], PL, h=.16, seed=44, upright=True)
    b.emit(); f = Shape("Back_Hall_Floor", 40); g = random.Random(7); n = 15
    for i in range(n): x = lerp(x0, x1, (i + .5) / n); ys = [y0, lerp(y0, y1, g.uniform(.3, .7)), y1]; [f.box((x, (p + q) / 2, -.017), ((x1 - x0) / n - .006, q - p - .004, .034), shade(PINE, g.uniform(.80, 1.05)), ch=.003) for p, q in zip(ys, ys[1:])]
    f.box(((x0 + x1) / 2, (y0 + y1) / 2, -.13), (x1 - x0 + .2, y1 - y0 + .2, .18), WOODD, ch=0); f.box((5.5, 5.60, -.006), (.24, .90, .034), shade(WOOD, 1.1), ch=.006); f.emit()
    c = Shape("Back_Hall_Ceiling", 40); sx = 6.62
    c.box(((x0 + sx) / 2, (y0 + y1) / 2, CEIL + .06), (sx - x0, y1 - y0, .12), (.72, .66, .54, 1), ch=0); c.box(((sx + x1) / 2, (y0 + 6.5) / 2, CEIL + .06), (x1 - sx, 6.5 - y0, .12), (.72, .66, .54, 1), ch=0)
    c.box(((sx + x1) / 2 + .0, 8.05, 5.1), (1.2, 3.4, .12), (.66, .60, .50, 1), ch=0); c.box((sx - .05, 8.05, 3.9), (.10, 3.4, 2.3), shade(PL, .9), ch=0); c.box(((sx + x1) / 2, 6.45, 3.9), (1.0, .10, 2.3), shade(PL, .85), ch=0); c.box(((sx + x1) / 2, 9.66, 3.9), (1.1, .12, 2.4), shade(PL, .8), ch=0); c.emit()
    st = Shape("Back_Hall_Stair", 40); n = 13; rise = (CEIL + .18) / n; ys, run = 6.25, 3.25 / n; cst = (.44, .31, .20, 1)
    for i in range(n): y = ys + run * i; st.box(((sx + x1) / 2, y + run / 2 - .01, rise * (i + 1) - .018), (x1 - sx, run + .03, .036), shade(cst, 1.05 + .03 * (i % 3)), ch=.007); st.box(((sx + x1) / 2, y + .012, rise * (i + .5) - .01), (x1 - sx - .02, .018, rise), (.78, .74, .62, 1), ch=0)
    st.prism([(ys, 0), (ys + run * n, rise * n), (ys + run * n, rise * n - .30), (ys + .34, 0)], .035, (.78, .74, .62, 1), 'x', (sx - .005, 0, .06)); st.prism([(ys + .02, 0), (ys + run * n, 0), (ys + run * n, rise * n - .2)], .03, shade(PL, .95), 'x', (sx + .02, 0, 0))
    st.box((sx, ys - .03, .55), (.085, .085, 1.10), cst, ch=.008); st.lump((sx, ys - .03, 1.14), .052, cst, noise=0, n=12, m=8); st.bar((sx, ys - .03, .98), (sx, ys + run * 11, .98 + rise * 11 - .05), .055, .05, shade(cst, 1.1))
    for i in range(11): y = ys + run * (i + .5); st.lathe([(.011, 0), (.016, .1), (.010, .2), (.017, .45), (.010, .7), (.014, .84)], (.80, .76, .66, 1), 8, 'z', (sx, y, rise * (i + 1)))
    st.emit()
    # the tapestry: bands that curl into one another and are nothing you could name
    t = Shape("Hall_Tapestry", 50); CC = ((.34, .26, .36, 1), (.60, .30, .22, 1), (.72, .60, .38, 1), (.30, .40, .44, 1), (.20, .18, .24, 1)); w, h = .98, 1.36
    def pic(a, b):
        u, v = a * 6.2, b * 8.6; q = math.sin(u + 1.9 * math.sin(v * .55 + .6)) + math.sin(v * .9 + 1.7 * math.cos(u * .8)) + .6 * math.sin(1.3 * (u - v)); return CC[4] if q > 1.5 else CC[1] if q > .7 else CC[2] if q > 0. else CC[3] if q > -.9 else CC[0]
    with W.on_wall(t, 'E', x1 - .02):
        u = -5.58; t.cloth(lambda a, b: (u + (a - .5) * w * (1 + .012 * math.sin(b * 6)), -.030 - .010 * math.sin(a * 9 + b * 2) * (1 - b) - .004 * (pic(a, b) in (CC[1], CC[2])), .72 + h * b), 46, 60, .010, CC[0], pic); t.rod((u - w / 2 - .07, -.030, .72 + h + .012), (u + w / 2 + .07, -.030, .72 + h + .012), .016, (.60, .54, .46, 1), 10); t.tube([(u - .45, -.03, 2.10), (u, -.012, 2.26), (u + .45, -.03, 2.10)], .004, (.60, .50, .34, 1), 5); [t.tube([(u - w / 2 + w * (i + .5) / 44, -.030, .725), (u - w / 2 + w * (i + .5) / 44 + .008 * math.sin(i * 2.), -.032, .725 - .07 - .02 * (i % 3))], [.004, .002], CC[i // 3 % 4], 5) for i in range(44)]
    t.emit()
    d = Shape("Back_Hall_Door", 40)                       # the room with nobody in it, shut; it is set in the south wall
    with W.on_wall(d, 'S', y0): R.casing(d, -6.95, -6.15, 0, 2.02, (.80, .77, .67, 1), y=-.018)
    with d.at((6.95, y0 + .02, .01), 180): R.panel_door(d, .80, 2.0, (.76, .72, .60, 1), t=.04, seed=12)
    d.emit(); w_, g_ = Shape("Back_Hall_Window", 40), Shape("Back_Hall_Window_Glass", 40)
    with W.on_wall(w_, 'N', y1), W.on_wall(g_, 'N', y1): R.sash(w_, g_, 6.05, 6.75, 1.0, 2.1, 0., .15, (.80, .77, .67, 1), (2, 2), (1, 1)); R.casing(w_, 6.05, 6.75, 1.0, 2.1, (.80, .77, .67, 1), y=-.018, sill=.06)
    w_.emit(); g_.emit(); r = Shape("Back_Hall_Runner", 50)
    with r.at((6.10, 6.9, 0), 90): D.carpet(r, 3.2, .70, ((.36, .18, .16, 1), (.24, .26, .32, 1), (.64, .50, .32, 1)), seed=17, medallion=False)
    r.emit(); l = Shape("Back_Hall_Lamp", 40); l.lathe([(0, -.15), (.05, -.145), (.085, -.10), (.09, -.06), (.06, -.03), (.06, 0), (0, 0)], [(.92, .86, .70, 1)] * 4 + [R.BRASS] * 3, 20, 'z', (6.1, 6.2, CEIL)); l.emit()
    c = Shape("Back_Hall_Chest", 40); c.box((5.83, 8.5, .24), (.40, .90, .42), (.44, .32, .22, 1), ch=.008); c.box((5.83, 8.5, .475), (.43, .94, .05), (.48, .35, .24, 1), ch=.012); [c.box((6.035, 8.5 + k * .28, .30), (.012, .05, .40), IRON, ch=.002) for k in (-1, 1)]; [c.cloth(lambda a, b, i=i: (5.66 + .32 * a, 8.28 + .44 * b, .505 + .05 * i + .035 + .01 * math.sin(a * 5 + i)), 8, 8, .04, ((.62, .30, .22, 1), (.72, .66, .50, 1), (.36, .44, .50, 1))[i]) for i in range(3)]; c.emit()


# ── outside ────────────────────────────────────────────────────────
GR = -.46                                                 # the lawn round the house
def house_outside():
    g = random.Random(9); col, tr = (.70, .70, .60, 1), (.82, .80, .72, 1); s = lambda fr, x, y: O.Shape(O._house_frame(x, y, GR, fr)); H = CEIL + .25 - GR; hz = lambda z: z - GR
    def holes(L): return [((a + b) / 2, hz(z0), b - a, z1 - z0) for a, b, z0, z1 in L]
    def trimmed(F, L):
        for a, b, z0, z1 in L: F.box(a - .09, a, 0, .03, hz(z0) - .02, hz(z1) + .10, tr, skip=('-v',)); F.box(b, b + .09, 0, .03, hz(z0) - .02, hz(z1) + .10, tr, skip=('-v',)); F.box(a - .11, b + .11, 0, .045, hz(z1), hz(z1) + .11, tr, skip=('-v',)); (F.box(a - .12, b + .12, -.0, .09, hz(z0) - .05, hz(z0), tr, skip=('-v',)) if z0 > .1 else None)
    S_ = [LIVW, DINW, (FRONT[0], FRONT[1], 0., 2.46)]; F = s('-Y', 0., YS - .2); O._wall(F, XW - .2, XE + .2, .34, H, holes(S_), 'siding', col, 2, g); trimmed(F, S_); F.box(XW - .2, XE + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_S")
    N_ = [(-BACK[1], -BACK[0], 0., BACK[3]), (-SINKW[1], -SINKW[0], SINKW[2], SINKW[3])]; F = s('+Y', 0., YN + .2); O._wall(F, -XE - .2, -XW + .2, .34, H, holes(N_), 'siding', col, 2, g); trimmed(F, N_); F.box(-XE - .2, -XW + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_N")
    F = s('-X', XW - .2, 0.); O._wall(F, -YN - .2, -YS + .2, .34, H, [], 'siding', col, 1, g); O._gable_wall(F.sub(lambda q: (q[0] - 3.6, q[1], q[2])), 3.7, H, .62, 'siding', col, 1); F.box(-YN - .2, -YS + .2, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_W")
    E_ = [EASTW]; F = s('+X', XE + .2, 0.); O._wall(F, YS - .2, 4.75, .34, H, holes(E_), 'siding', col, 2, g); O._wall(F, 4.75, YN + .2, hz(CEIL + .12), H, [], 'siding', col, 1, g); trimmed(F, E_); O._gable_wall(F.sub(lambda q: (q[0] + 3.6, q[1], q[2])), 3.7, H, .62, 'siding', col, 1); F.box(YS - .2, 4.75, -.05, .01, -.2, .36, (.46, .42, .38, 1), skip=('-v',)); F.emit("Out_Wall_E")
    F = O.Shape(lambda q: (q[1], 3.6 + q[0], GR + q[2])); O._roof_gable(F, 3.7, H, .62, XW - .2, XE + .2, (.36, .35, .34, 1), 2, e=.45, gut=True); F.emit("Out_Roof")
    # the wing with the hall and the stair
    wc = (.62, .58, .50, 1); W1 = 5.0 - GR; F = s('-Y', 0., 4.75); O._wall(F, 5.6, 7.65, .0, W1, [], 'siding', wc, 2, g); F.emit("Out_Wing_S"); F = s('+X', 7.65, 0.); O._wall(F, 4.75, 9.75, .0, W1, [(8.2, hz(3.6), .8, 1.0)], 'siding', wc, 1, g); F.emit("Out_Wing_E"); F = s('+Y', 0., 9.75); O._wall(F, -7.65, -5.45, 0., W1, [(-6.4, hz(1.0), .70, 1.10)], 'siding', wc, 2, g); F.emit("Out_Wing_N"); F = s('-X', 5.45, 0.); O._wall(F, -9.75, -7.3, 0., W1, [], 'siding', wc, 2, g); F.emit("Out_Wing_W")
    r = Shape("Out_Wing_Roof", 40); r.prism([(5.15, 5.05), (7.95, 5.50), (7.95, 5.62), (5.15, 5.17)], 5.7, (.36, .35, .34, 1), 'y', (0, 7.25, 0)); r.box((6.55, 7.25, 4.98), (2.2, 5.0, .06), (.5, .46, .4, 1), ch=0); r.emit()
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
    p = Shape("Back_Step", 40); PB = (.50, .43, .34, 1)
    for i in range(9): p.box((-4.30, 7.38 + .13 * i, -.05), (1.5, .122, .034), shade(PB, .85 + .04 * (i * 5 % 7)), ch=.003)
    p.box((-4.30, 7.95, -.15), (1.46, 1.2, .16), WOODD, ch=0); [p.box((-4.30 + a * .62, 7.95 + b * .45, GR / 2 - .1), (.12, .12, .42), WOODD, ch=0) for a in (-1, 1) for b in (-1, 1)]
    for i in range(2): p.box((-4.30, 8.68 + .28 * i, -.19 - .135 * i), (1.3, .30, .04), shade(PB, .9), ch=.005); p.box((-4.30, 8.56 + .28 * i, -.27 - .135 * i), (1.24, .02, .14), shade(PB, .7), ch=0)
    for k in (-1, 1): p.box((-4.30 + k * .70, 8.48, .38), (.07, .07, .84), PB, ch=.005); p.bar((-4.30 + k * .70, 7.34, .78), (-4.30 + k * .70, 8.52, .78), .06, .04, shade(PB, 1.1)); p.bar((-4.30 + k * .70, 7.34, .36), (-4.30 + k * .70, 8.52, .36), .05, .03, PB)
    p.emit(); R_ = Shape("Back_Step_Roof", 40); [R_.bar((x, 7.3, 2.62), (x, 8.45, 2.30), .05, .08, WOOD) for x in (-5.05, -4.3, -3.55)]; R_.prism([(7.28, 2.68), (8.56, 2.33), (8.56, 2.36), (7.28, 2.71)], 1.8, (.46, .40, .36, 1), 'x', (-4.30, 0, 0)); [R_.bar((x, 7.32, 1.9), (x, 8.2, 2.36), .05, .05, WOOD) for x in (-5.05, -3.55)]; R_.emit()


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
    K.shed("Philips_Shed", 6.3, 12.9, '-Y', w=3.4, d=2.8, col=(.50, .44, .36, 1), z0=GR, seed=3)
    c = Shape("Clothes_Line", 50)
    for x in (-7.6, -3.9): c.box((x, 12.6, GR + 1.05), (.09, .09, 2.1), (.48, .42, .34, 1), ch=.006); c.box((x, 12.6, GR + 1.98), (.08, .9, .07), (.48, .42, .34, 1), ch=.006)
    for y in (12.3, 12.9): c.tube([(-7.6, y, GR + 2.0), (-5.75, y, GR + 1.92), (-3.9, y, GR + 2.0)], .007, (.80, .78, .70, 1), 5)
    for i, (x, w, h, q) in enumerate(((-7.0, .9, .95, (.84, .80, .70, 1)), (-5.9, .55, .70, (.48, .56, .62, 1)), (-5.1, .5, .62, (.66, .36, .28, 1)))): c.cloth(lambda a, b, x=x, w=w, h=h: (x + w * a, 12.3 + .05 * math.sin(7 * a + 3 * b) * (1 - b), GR + 1.925 - h * (1 - b)), 14, 10, .006, q)
    c.emit(); w = Shape("Garden_Things", 50); w.lathe([(0, 0), (.27, 0), (.29, .02), (.31, .75), (.32, .80), (.30, .80), (.28, .05), (0, .04)], (.36, .42, .40, 1), 24, 'z', (3.35, 7.75, GR)); w.lathe([(0, .70), (.295, .70), (.295, .705), (0, .705)], (.30, .36, .36, 1), 24, 'z', (3.35, 7.75, GR)); w.tube([(3.35, 7.48, 2.7), (3.35, 7.42, 2.5), (3.35, 7.42, .8), (3.35, 7.62, .6)], .045, (.62, .62, .58, 1), 9)
    with w.at((-.15, 9.9, GR), 35): w.loft([[(-.34, -.20, .34), (.30, -.22, .30), (.30, .22, .30), (-.34, .20, .34)], [(-.42, -.28, .58), (.46, -.30, .52), (.46, .30, .52), (-.42, .28, .58)]], (.34, .44, .36, 1)); w.wheel((.52, 0, .19), .19, .07, n=18); [w.bar((-1.05, k * .28, .50), (.52, k * .05, .20), .04, .035, (.56, .44, .30, 1)) for k in (-1, 1)]; [w.bar((-.30, k * .22, .36), (-.34, k * .24, .0), .03, .03, IRON) for k in (-1, 1)]; w.lump((0, 0, .52), .26, (.30, .22, .15, 1), k=.5, noise=.2, seed=2, n=14, m=8)
    w.tube([(1.3 + .20 * math.cos(a), 7.62 + .16 * math.sin(a), GR + .03 + .006 * a) for a in [i * .45 for i in range(56)]], .013, (.26, .44, .30, 1), 6); w.emit()
    s = Shape("Garden_Path", 50)
    for i in range(16): s.lump((-.40 + .12 * math.sin(i * 1.9), 7.85 + .46 * i, GR - .005), .24, shade((.56, .53, .47, 1), g.uniform(.85, 1.12)), k=.16, noise=.16, seed=i, n=10, m=4)
    s.emit(); b = Shape("Garden_Bushes", 60)
    for i, (x, y, r, h) in enumerate(((-7.9, 8.7, .7, 1.2), (-7.9, 10.2, .6, 1.0), (4.6, 14.5, .8, 1.3), (2.6, 14.6, .7, 1.1), (-6.0, 14.4, .9, 1.5), (-3.0, 14.6, .7, 1.2), (8.6, 10.9, .8, 1.4), (-6.3, 7.8, .5, .7), (4.3, 7.7, .5, .8), (5.05, 7.75, .42, .7))): K.bush(b, x, y, GR, r, h, seed=i, flowers=(None, (.80, .76, .70, 1), (.70, .34, .40, 1))[i % 3])
    for i, (x, y) in enumerate(((-4.9, -.55), (-4.1, -.5), (-3.4, -.55), (3.4, -.5), (4.2, -.55), (5.0, -.5))): K.bush(b, x, y, GR, .42, .75, seed=i + 30, flowers=(None, (.72, .30, .28, 1))[i % 2])
    b.emit()


def street():
    """Graustark round them, and where it stops. Everything here is made with the road at 0 and then goes down to it"""
    had = set(bpy.data.objects); T_ = K.Town("Out_Town", -150., 58., -120., 110.); L = lambda **k: dict(k); KR = K.ROOFS; KN, KF = -9.1 , -16.6
    home = T_.block("Out_Home", -46., 50., KN, 62., detail=1, seed=3, cell=1.9, lots={'S': [L(at=-36.5, wall=K.WALLS[1], roof=KR[2], car='L', w=10.5, fence='picket', turned=True), L(at=-18.5, wall=K.WALLS[3], roof=KR[0], car='L', w=10.5, fence=None, detail=2, lit=()), L(at=0., house=None, car=None, width=30., dips=((1.9, 5.5),)), L(at=23.5, wall=K.WALLS[5], roof=KR[1], car='R', w=11., fence='hedge', detail=2, hip=True), L(at=38.5, wall=K.WALLS[6], roof=KR[3], car='L', w=10., fence=None)],
        'N': [L(at=a, wall=K.WALLS[(i * 2) % 7], roof=KR[i % 4], car='LR'[i % 2], w=10.5, detail=0) for i, a in enumerate((-36., -18., 0., 19., 37.))]})
    across = T_.block("Out_Across", -46., 50., -72., KF, detail=1, seed=5, cell=2.2, lots={'N': [L(at=-37., wall=K.WALLS[4], roof=KR[1], car='R', w=10.5), L(at=-19., wall=K.WALLS[0], roof=KR[3], car='L', w=11., fence='picket', detail=2), L(at=-.5, wall=K.WALLS[2], roof=KR[0], car='R', w=11.4, fence=None, detail=2, hip=True), L(at=18.5, wall=K.WALLS[6], roof=KR[2], car='L', w=10.5, fence='mesh', detail=2), L(at=37., wall=K.WALLS[3], roof=KR[1], car='R', w=10.5)], 'S': [L(at=a, wall=K.WALLS[(i * 3) % 7], roof=KR[i % 4], car=None, w=10.5, detail=0) for i, a in enumerate((-34., -14., 8., 30.))]})
    for j, (a, b) in enumerate(((KN, 62.), (-72., KF))): T_.block(f"Out_West_{j}", -120., -53.5, a, b, detail=0, seed=11 + j, cell=5., lots={('S' if j == 0 else 'N'): [L(at=c, wall=K.WALLS[(i + j) % 7], roof=KR[i % 4], car='L', w=10.5, detail=0) for i, c in enumerate((-64., -83., -102.))]})
    K.VOID[:] = [lambda x, y, z: -6.2 < x < 8.2 and -3.4 < y < 10.3 and z < 9.]
    T_.build(cracks=[(-4., -12., 15, 6), (6., -13.5, -8, 7), (16., -11.5, 30, 5), (30., -13., 80, 5), (44., -12.5, 60, 7), (50., -14., 100, 6)])
    import bmesh                                         # the house stands in its own ground, not on the grass
    for nm in ("Out_Town_Lawns",):
        me = bpy.data.objects[nm].data; bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (-5.3 < f.calc_center_median().x < 5.3 and .8 < f.calc_center_median().y < 6.5) or (5.9 < f.calc_center_median().x < 7.2 and 5.4 < f.calc_center_median().y < 9.)], context='FACES'); bm.to_mesh(me); bm.free()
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
    clear_scene(); street(); shell(); windows(); doors(); run(); sink(); stove(); counter_things(); fridge(); pantry(); island(); kitchen_floor(); east_sill(); front_hall(); living_room(); dining_room(); back_hall(); house_outside(); back_step(); garden()
    out("roberts_kitchen", gamma=.66)


if __name__ == "__main__": main()
