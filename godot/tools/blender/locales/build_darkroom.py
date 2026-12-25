"""Mr. Henderson's darkroom — vol6, the old half-bath off the garage.

THE TEXT (vol6_ch0_prelude): "At the Henderson house on Meadowlark Circle, in
the old half-bath off the garage — the 1974 avocado tile still on the walls —
Jesse's father is developing photographs." "He slides the paper into the
developer tray. Tongs. He watches." "The image comes up slow ... The NexCorp
van. Two men in navy polo shirts. And at the very edge of the frame, half cut
off by the border, a black pickup". "He pins it on the line and writes
something in his notebook. Then he stands there in the red light for a long
time ... and doesn't hear his son go down the hall past the door."

DRAFT 6 (2026-12-25): fitted to the eight pictures Andy painted over DRAFT 3.
The painting is the target, the set follows it. So everything draft 3 had is
back in its exact place and size (benches, trays, tongs, shelf, enlarger,
sink, safe, timer, stool, line, safelight), in the form the paintings give it,
and what draft 4 had added and no painting shows is gone (toilet, basin,
mirror cabinet, foil window, fan, curtain, apron, shirt, boards, second
shelf). From the paintings: tile on every wall but the east one, a wide door
with a frosted pane where the curtain hung, the print line under the chemical
shelf with four prints close to the wall, a shelf of bottles on the north
wall, a pair of prints under the timer, a red-lamped cable where the drying
line crossed, prints and a towel on the east wall.
The paintings carried what the first of them invented on to the bare walls of
draft 3, so those things lie flat: 10 cm of shelf, prints 3 cm off the tile.
Draft 6 went through paintings 1, 3, 5, 6 and 7 corner by corner: the east
wall's tile stops in mid-room and its top line climbs, a skirting, pipes in the
north corners, the cloth low on the north wall, the towel's outline, the arm at
the enlarger's lens, the lamps 1 cm higher, the pegs free of their prints so
that Andy's own photographs (tools/meshy_roster.json) hang under them.
Flat paint on purpose (no shape here): floor mats, tile joints, thin wires,
the prints' pictures, tongs in the second and third tray, the sink's
splashback, the pipe under the lamp box.
Paintings 2, 4 and 8 were measured against this set by the match test; 1, 3, 5,
6 and 7 only by corners read off them (their files could not be saved where
this draft was built). Where they contradict each other: tools/splat/fixes.
Draft 7 should: put those five through tools/splat's match test first; look at
the angles painted after this one, and give a shape to whatever they show on
the east wall and round the door; turn the door on its hinge with the hall
behind it if a scene ever opens it; give the coda its own state (night, "three
new photographs in the trays").

Coordinate frame: Blender Z-up, metres. Room faces x ±1.2, y 0.1 (door wall)
to 3.3, ceiling 2.4. glTF export maps (x, y, z) to Godot (x, z, -y).
"""
import math, os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, export_glb
from _props.deep_backrooms import Mass, PI, shade, rring

X0, X1, Y0, Y1, H = -1.2, 1.2, 0.1, 3.3, 2.4
E_TILE = 1.235                                              # the tile joints count from here
E_END = 1.57                                                # the east wall is tiled north of this, bare plaster from here to the door
def e_line(y): return 1.24 + .095 * max(0.0, min(1.0, (3.3 - y) / 1.7))      # and this high: the paintings let the line climb toward the room
AVO = (.27, .30, .15, 1); GROUT = (.50, .44, .33, 1); PLASTER = (.50, .42, .36, 1); CEIL = (.46, .38, .33, 1); FLOOR = (.36, .30, .19, 1)
PLY = (.30, .19, .12, 1); PLY_DK = (.20, .13, .09, 1); LEG = (.40, .34, .28, 1); STEEL = (.52, .52, .53, 1); DARK = (.13, .13, .14, 1); BLACK = (.06, .06, .07, 1)
PAPER = (.90, .89, .85, 1); CHINA = (.74, .70, .62, 1); TRAY = (.78, .75, .68, 1); PINE = (.62, .45, .27, 1); GLASS = (.20, .09, .05, 1); AMBER = (.42, .17, .08, 1); WOOD = (.34, .19, .12, 1)
SAFERED = (.90, .11, .09, 1); LAMP = (1.0, .30, .20, 1)


# ── what is on the photographs: grey by (u across, v down), blurry on purpose ──
def _step(v, a, w=.06): return max(0.0, min(1.0, (v - a) / w + .5))


def ph_van(u, v):                       # a pale van side on, two figures, the back of a pickup at the right edge
    g = .74 - .22 * v if v < .52 else .50 + .10 * (v - .5)
    if .10 < u < .56 and .34 < v < .70: g = .86 if not (.34 < u < .42 and .40 < v < .66) else .16
    if (.17 < u < .24 or .44 < u < .51) and .66 < v < .76: g = .10
    for c in (.36, .64):
        if abs(u - c) < .035 and .40 < v < .56: g = .12
        if abs(u - c) < .028 and .56 <= v < .78: g = .42
        if abs(u - c) < .018 and .35 < v < .40: g = .28
    if u > .80 and .50 < v < .82: g = .10
    return g


def ph_frame(u, v):                     # a building's bare frame behind a fence
    g = .78 - .15 * v if v < .66 else .42
    if .22 < u < .86 and .18 < v < .66 and (abs((u - .22) % .16) < .022 or abs((v - .18) % .16) < .022): g = .18
    if v > .56 and v < .72 and (int(u * 22) % 2 == 0): g -= .14
    return g


def ph_corner(u, v):                    # a street corner: a pole, a signal, low buildings, the road
    g = .80 - .2 * v if v < .5 else .36 + .2 * abs(u - .4)
    if u < .38 and .30 < v < .56: g = .52 if int(u * 18) % 3 else .20
    if u > .62 and .36 < v < .56: g = .30
    if abs(u - .56) < .018 and v < .74: g = .08
    if .40 < u < .56 and .10 < v < .13 or (.40 < u < .455 and .10 < v < .24): g = .08
    return g


def ph_gate(u, v):                      # a gate in a long fence, a truck far off
    g = .72 if v < .44 else .48
    if .30 < v < .74 and (abs((u + .02) % .11) < .018 or abs(v - .33) < .018 or abs(v - .70) < .018): g = .20
    if .55 < u < .72 and .42 < v < .54: g = .14
    return g


def ph_sign(u, v):                      # a big blank site board on two posts, sky behind
    g = .70 + .1 * (1 - v) if v < .72 else .34
    if .16 < u < .84 and .20 < v < .54: g = .92 if (.19 < u < .81 and .235 < v < .505) else .22
    if (abs(u - .28) < .02 or abs(u - .72) < .02) and .54 <= v < .80: g = .14
    return g


PHOTOS = (ph_frame, ph_corner, ph_sign, ph_van, ph_gate, ph_corner)


def grey(g): g = max(.05, min(.93, g)); return (g, g * .985, g * .96, 1)


def photo_cells(kind, rows, cols, b=.075):
    """the face of a print: a white border, the picture inside"""
    def f(i, j):
        u, v = (j + .5) / cols, (i + .5) / rows
        if u < b or u > 1 - b or v < b or v > 1 - b: return PAPER
        return grey(kind((u - b) / (1 - 2 * b), (v - b) / (1 - 2 * b)))
    return f


def hero_photo(u, v):
    """THE PICTURE: a white van with its door open, two men in dark polo shirts, and half cut off by the right border the
    back of a black pickup; a gravel lot, a fence line, poles, a heavy sky"""
    g = .62 - .10 * math.sin(6 * u + 5 * v) * .5 - .12 * v if v < .56 else .46 + .10 * math.sin(40 * u + 90 * v) * .3 + .10 * (v - .56)
    if .50 < v < .58: g = .34 + .05 * math.sin(60 * u)
    if .60 < u < .612 and .30 < v < .56 or (.74 < u < .75 and .36 < v < .56): g = .22
    van = .06 < u < .50 and (.26 if u > .14 else .26 + (.14 - u) * 2.2) < v < .70
    if van:
        g = .84 if v < .62 else .66
        if .285 < u < .375 and .30 < v < .655: g = .10                    # the side door slid open
        if .375 <= u < .385 or .275 < u <= .285: g = .40
        if .08 < u < .15 and .33 < v < .44: g = .16                        # the cab's window
    for c in (.14, .43):
        if (u - c) ** 2 / .0016 + (v - .70) ** 2 / .0030 < 1: g = .08 if (u - c) ** 2 / .0004 + (v - .70) ** 2 / .0008 > 1 else .55
    for c, top in ((.335, .36), (.585, .40)):                              # two men, their backs to us
        if (u - c) ** 2 / .00030 + (v - top - .025) ** 2 / .0009 < 1: g = .18
        if abs(u - c) < .036 + .012 * (v < top + .12) and top + .055 < v < top + .23: g = .11
        if .004 < abs(u - c) < .031 and top + .23 <= v < top + .44: g = .48
        if .002 < abs(u - c) < .034 and top + .44 <= v < top + .465: g = .10
    if u > .765 and v > .50:                                               # the pickup, cut off by the border
        if v < .72 and u > .775: g = .07
        elif v < .80: g = .36 if v < .75 else .10
        if u > .84 and v > .74 and (u - .90) ** 2 / .0034 + (v - .80) ** 2 / .0070 < 1: g = .05
        if .855 < u < .925 and .655 < v < .70: g = .70                     # its plate, too small to read
    if u > .90 and .40 < v < .50: g = .08
    return g



# ════════════════════════════════════════════════════════════════
def flat_tiles(m, frame, w, z0, z1, col, *, pitch=.285, seed=0, holes=()):
    """tile as colour alone, 1 mm proud of its joints: the paint brings the relief, the outline stays the wall's"""
    x, y, z, yaw = frame; nx = max(1, round(w / pitch)); p = w / nx; zs = [z0] + [q for q in (E_TILE + k * pitch for k in range(-5, 6)) if z0 + .03 < q < z1 - .03] + [z1]
    with m.at(x, y, z, yaw=yaw):
        for i in range(nx):
            for j in range(len(zs) - 1):
                a, b, c, d = i * p + .004, (i + 1) * p - .004, zs[j] + .004, zs[j + 1] - .004
                if any(a < h1 and b > h0 and c < h3 and d > h2 for h0, h1, h2, h3 in holes): continue
                m.open([(a, -.001, c), (b, -.001, c), (b, -.001, d), (a, -.001, d)], [(0, 1, 2, 3)], shade(col, .86 + .28 * ((i * 7 + j * 5 + seed) % 6) / 5), (0, -1, 0))


def build_shell():
    m = Mass("Floor"); m.bx(X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, -.12, 0, GROUT, 0); p = .3
    for i in range(8):
        for j in range(11):
            a, b, c, d = X0 + i * p + .004, X0 + (i + 1) * p - .004, Y0 + j * p + .004, min(Y1, Y0 + (j + 1) * p) - .004
            m.open([(a, c, .001), (b, c, .001), (b, d, .001), (a, d, .001)], [(0, 1, 2, 3)], shade(FLOOR, .88 + .22 * ((i * 5 + j * 3) % 5) / 4), (0, 0, 1))
    m.done()
    L, W = Y1 - Y0, X1 - X0
    m = Mass("Wall_W"); m.bx(X0 - .2, X0, Y0 - .2, Y1 + .2, -.1, H + .1, GROUT, 0); flat_tiles(m, (X0, Y0, 0, PI / 2), L, 0, H, AVO, seed=1); m.done()
    m = Mass("Wall_N"); m.bx(X0, X1, Y1, Y1 + .2, -.1, H + .1, GROUT, 0); flat_tiles(m, (X0, Y1, 0, 0), W, 0, H, AVO, seed=3); m.done()
    m = Mass("Wall_S"); m.bx(X0, X1, Y0 - .2, Y0, -.1, H + .1, GROUT, 0); flat_tiles(m, (X1, Y0, 0, PI), W, 0, H, AVO, seed=5); m.done()
    m = Mass("Wall_E"); m.bx(X1, X1 + .2, Y0 - .2, Y1 + .2, -.1, H + .1, PLASTER, 0); 
    m.convex([(x, y, z) for x in (X1 - .004, X1 + .01) for y, z in ((E_END, 0), (Y1, 0), (Y1, e_line(Y1)), (E_END, e_line(E_END)))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], GROUT)
    p = (Y1 - E_END) / 6; zs = [0] + [E_TILE - k * .285 for k in (4, 3, 2, 1)]
    for i in range(6):
        a, b = E_END + i * p + .004, E_END + (i + 1) * p - .004
        for j, z in enumerate(zs):
            t = (lambda y: zs[j + 1] - .004) if j < 4 else (lambda y: e_line(y) - .004)
            m.open([(X1 - .005, a, z + .004), (X1 - .005, b, z + .004), (X1 - .005, b, t(b)), (X1 - .005, a, t(a))], [(0, 1, 2, 3)], shade(AVO, .86 + .28 * ((i * 7 + j * 5 + 2) % 6) / 5), (-1, 0, 0))
    m.done()
    m = Mass("Skirting"); c = shade(AVO, .80); k = .012                                                        # a low course of tile proud of the wall, as paintings 1, 3, 4, 6 and 7 have it
    m.bx(X0, X1, Y1 - k, Y1 + .01, 0, .150, c, .003); m.bx(X1 - k, X1 + .01, E_END - .02, Y1, 0, .165, c, .003); m.bx(X1 - k, X1 + .01, Y0, E_END - .02, 0, .345, c, .003); m.bx(X0 - .01, X0 + k, Y0, Y1, 0, .110, c, .003)
    for a, b in ((X0, -.748), (.748, X1)): m.bx(a, b, Y0 - .01, Y0 + k, 0, .150, c, .003)
    m.done()
    m = Mass("Corner_Pipes"); y = Y1 - .020                                                                    # up both north corners and along under the ceiling
    for x in (X0 + .020, X1 - .020): m.cyl((x, y, .90), (x, y, 2.370), .017, DARK, 12)
    m.cyl((X0 + .020, y, 2.368), (X1 - .020, y, 2.368), .015, DARK, 12); m.done()
    m = Mass("Ceil"); m.bx(X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, H, H + .12, CEIL, 0); m.done()


def build_door():
    """where draft 3 hung its curtain: a door as wide as that, wood below, a frosted pane above; shut"""
    m = Mass("Door_Frame"); a, b, top, y0, y1 = -.745, .745, 1.885, Y0 - .02, Y0 + .060
    m.bx(a, a + .075, y0, y1, 0, top, WOOD, .010); m.bx(b - .075, b, y0, y1, 0, top, WOOD, .010); m.bx(a, b, y0, y1 + .006, top - .070, top, WOOD, .010); m.done()
    m = Mass("Door"); a, b, y1 = -.672, .672, Y0 + .034
    m.bx(a, b, y0, y1, .012, 1.212, WOOD, 0); m.bx(a, b, y0, y1 - .012, 1.212, 1.818, (.80, .36, .28, 1), 0); m.bx(a, b, y0, y1 + .010, 1.196, 1.222, WOOD, .004)      # leaf, pane, the bar under it
    m.cyl((.62, y1, 1.08), (.62, y1 + .055, 1.08), .014, STEEL, 12); m.lathe((.62, y1 + .055, 1.08), [(.016, -.012), (.030, -.004), (.034, .012), (.028, .026), (0, .030)], STEEL, 16, axis='Y'); m.done()


# ════════════════════════════════════════════════════════════════
def tray(m, x, y, z, w, d, h, col, liquid, r=.030):
    """a developing tray: straight outside, rounded corners, a rolled lip, the bath a third down"""
    R = lambda k, q: [(x + u, y + v, z + q) for u, v in rring(w + 2 * k, d + 2 * k, r + k, 4)]
    m.loft([R(-.018, 0), R(-.010, .010), R(-.006, h - .014), R(-.002, h - .010), R(0, h - .003), R(-.004, h), R(-.012, h - .001), R(-.018, h - .010), R(-.030, .010)], col)
    m.loft([R(-.0285, .012), R(-.0225, h * .62)], liquid)
    return z + h * .62


def build_wet_bench():
    a, b, x1, top = .55, 2.75, -.76, .885
    m = Mass("WetBench"); m.bx(X0, x1, a, b, .815, top, PLY, .006)
    for y in (.70, 2.60): m.bx(X0, x1 - .030, y - .025, y + .025, 0, .815, LEG, .004)
    m.done()
    for name, x, y, liq in (("Dev", -1.000, .970, (.26, .18, .14, 1)), ("Stop", -.990, 1.655, (.24, .20, .15, 1)), ("Fix", -.990, 2.325, (.10, .08, .08, 1))):      # draft 3 had x -1.02, its back rim inside the wall
        m = Mass("Tray_" + name); s = tray(m, x, y, top, .38, .52, .085, TRAY, liq); m.done()
        if name == "Dev": z = s
    m = Mass("Tray_Dev_Print"); W, D, n, k = .30, .22, 50, 40                                                  # the picture coming up in the developer
    with m.at(-1.02, .97, z + .0015, yaw=PI / 2):
        def cell(i, j):
            u, v = (j + .5) / n, (i + .5) / k
            return PAPER if u < .07 or u > .93 or v < .09 or v > .91 else grey(hero_photo((u - .07) / .86, (v - .09) / .82))
        m.sheet([[(-W / 2 + W * j / n, D / 2 - D * i / k, 0) for j in range(n + 1)] for i in range(k + 1)], .002, PAPER, face=cell)
    m.done()
    m = Mass("Tongs")                                                                                          # lying on the tray's south lip, tips in the bath
    for x in (-1.12, -1.07):
        m.cyl((x, .690, .983), (x, .800, .981), .012, (.50, .10, .08, 1), 10); m.cyl((x, .800, .981), (x, .960, .978), .0085, BLACK, 10); m.cyl((x, .950, .978), (x, .978, .978), .013, DARK, 12)
    m.done()
    build_chem_shelf(top)


def bottle(m, x, y, z, rx, h, col=GLASS, label=None, ry=None, cap=BLACK, neck=.42, turn=0.0):
    """a stoppered bottle, h to the top of its cap; ry squeezes it toward the wall"""
    ry = ry or rx; ring = lambda r, q, k=1.0: [(x + r * k * rx * math.cos(2 * PI * i / 18), y + r * k * ry * math.sin(2 * PI * i / 18), z + q * h) for i in range(18)]
    m.loft([ring(.94, 0), ring(1, .02), ring(1, .62), ring(.94, .69), ring(.70, .76), ring(neck, .80), ring(neck, .86)], col); m.loft([ring(neck + .10, .855), ring(neck + .12, .87), ring(neck + .12, .985), ring(neck + .06, 1)], cap)
    if label: m.loft([ring(1.02, .18), ring(1.03, .19), ring(1.03, .52), ring(1.02, .53)], label)


def build_chem_shelf(top):
    m = Mass("ChemShelf"); m.bx(X0, -1.04, .70, 2.60, 1.605, 1.635, PLY, .005)
    m.bx(X0, -1.06, .735, .765, 1.40, 1.605, STEEL, .004); m.bx(X0, -1.06, 2.525, 2.575, 1.395, 1.605, STEEL, .005); m.done()
    m = Mass("ChemShelf_Bottles"); z = 1.635; x = -1.135; lab = (.70, .60, .46, 1)
    for y, r, h, c, l in ((.76, .055, .26, AMBER, lab), (1.17, .058, .30, AMBER, lab), (1.52, .045, .12, GLASS, None), (1.655, .048, .19, GLASS, lab), (1.79, .062, .31, AMBER, PAPER), (1.925, .042, .29, AMBER, lab), (2.02, .038, .28, AMBER, None), (2.115, .045, .31, AMBER, lab), (2.225, .036, .12, GLASS, PAPER)): bottle(m, x, y, z, r, h, c, l)
    for y, r, h in ((1.300, .042, .19), (1.405, .055, .21)): m.lathe((x, y, z), [(r * .97, 0), (r, .004), (r, h - .03), (r * 1.03, h - .028), (r * 1.03, h), (r * .9, h + .003)], (.60, .50, .36, 1), 18)          # tins
    m.done()
    m = Mass("ChemShelf_Lamp")                                                                                 # the small box with a red window at the shelf's north end, its pipe to the ceiling
    m.rbox((-1.135, 2.485, 1.715), (.075, .080, .160), .010, STEEL, ch=.005); m.rbox((-1.130, 2.485, 1.865), (.095, .125, .160), .012, (.62, .56, .48, 1), ch=.006); m.bx(-1.088, -1.076, 2.445, 2.525, 1.815, 1.905, SAFERED, .003)
    m.cyl((-1.135, 2.485, 1.94), (-1.135, 2.485, 1.985), .030, DARK, 14); m.tube([(-1.182, 2.52, 1.93), (-1.182, 2.55, 2.02), (-1.182, 2.56, 2.16), (-1.182, 2.56, H)], .011, DARK, 8); m.done()
    m = Mass("PaperTowel"); c = (-1.132, .888, 1.298); m.lathe(c, [(.020, -.130), (.022, -.128), (.022, -.117), (.060, -.115), (.063, -.111), (.063, .111), (.060, .115), (.022, .117), (.022, .128), (.020, .130)], (.80, .70, .60, 1), 22, axis='Y')
    for s in (-1, 1): m.bx(X0, c[0] + .015, c[1] + s * .127 - .006, c[1] + s * .127 + .006, c[2] - .016, c[2] + .016, DARK, .003)
    m.done()
    m = Mass("TallBottle"); bottle(m, -1.135, 2.668, top, .055, .36, GLASS, None, cap=AMBER, neck=.60); m.done()
    m = Mass("Pinned_TestStrip"); m.bx(X0, X0 + .016, 2.835, 2.955, 1.375, 1.725, (.52, .44, .36, 1), .004)
    for k in range(5): m.bx(X0 + .012, X0 + .024, 2.850, 2.940, 1.415 + k * .062, 1.445 + k * .062, (.36, .30, .25, 1), .003)
    m.done()
    # the prints on their line under the shelf, close to the wall: each with the four corners of the painting that shows it best
    # (1 and 2: the view over the developer; 3: the trays; 4: the enlarger). The second hangs over the third's edge.
    C = []
    for i, (x, kind, c) in enumerate(((-1.150, hero_photo, ((.993, 1.612), (1.270, 1.606), (1.235, 1.373), (.940, 1.403))), (-1.144, ph_frame, ((1.450, 1.608), (1.765, 1.603), (1.750, 1.347), (1.422, 1.351))),
                                      (-1.170, ph_corner, ((1.655, 1.604), (2.015, 1.603), (2.028, 1.312), (1.654, 1.306))), (-1.164, ph_gate, ((2.336, 1.575), (2.504, 1.582), (2.502, 1.286), (2.334, 1.273))))):
        c = [(x, y, z) for y, z in c]; m = Mass("DryPrint_%d" % i); hang(m, c, kind, (1, 0), pegs=()); m.done(); C.append(c)
    # the pegs on their own, 2 cm out: the game lays Andy's own photographs 1.3 cm before these prints (meshy_roster.json), so the pegs still hold them
    m = Mass("DryLine_Pegs"); [clip(m, c, t, (1, 0), .020) for c in C for t in (.16, .84)]; m.done()


def hang(m, c, kind, out, curl=.006, pegs=(.16, .84)):
    """a print on two pegs, by its corners as one stands before it: top left, top right, bottom right, bottom left; `out` points from the wall into the room"""
    lerp = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3)); w, h = math.dist(c[0], c[1]), math.dist(c[0], c[3]); nr, nc = max(10, round(h / .010)), max(10, round(w / .010)); P = []
    for i in range(nr + 1):
        a, b, q = lerp(c[0], c[3], i / nr), lerp(c[1], c[2], i / nr), curl * (i / nr) ** 2; P.append([tuple(v + q * o for v, o in zip(lerp(a, b, j / nc), (*out, 0))) for j in range(nc + 1)])
    m.sheet(P, .009, PAPER, face=photo_cells(kind, nr, nc))
    for t in pegs: clip(m, c, t, out)


def clip(m, c, t, out, front=.013):
    """a wooden peg on the print's top edge, `t` of the way along"""
    p = [c[0][i] + (c[1][i] - c[0][i]) * t for i in range(3)]
    with m.at(*p, yaw=math.atan2(out[1], out[0]) + PI / 2): m.bx(-.008, .008, -front, .012, -.022, .024, PINE, .003)


# ════════════════════════════════════════════════════════════════
def build_dry_bench():
    a, b, y0, top = -1.15, 1.15, 2.83, .910
    m = Mass("DryBench"); m.bx(a, b, y0, Y1, .845, top, PLY, .006); m.bx(X0, a + .01, 2.86, Y1, .850, top - .004, PLY_DK, 0); m.bx(b - .01, X1, 2.86, Y1, .850, top - .004, PLY_DK, 0)
    for x in (-.85, .85): m.bx(x - .030, x + .030, 2.85, Y1, 0, .845, LEG, .005)
    m.done()
    m = Mass("PaperSafe"); x0, x1, ya, yb = -.77, -.33, 2.90, 3.285                                           # draft 3 had it 19 cm off the floor and the paintings keep it there: on four short feet
    m.bx(x0, x1, ya, yb, .180, .405, STEEL, .008); m.bx(x0 - .004, x1 + .004, ya - .006, yb, .410, .490, shade(STEEL, .9), .008)
    m.tube([(-.600, ya + .004, .345), (-.596, ya - .024, .340), (-.504, ya - .024, .340), (-.500, ya + .004, .345)], .008, (.66, .62, .56, 1), 8); m.bx(-.615, -.485, ya - .008, ya + .004, .318, .366, shade(STEEL, 1.15), .003)
    for x in (x0 + .09, x1 - .09):
        for y in (3.06, yb - .04): m.bx(x - .016, x + .016, y - .016, y + .016, 0, .184, DARK, 0)
    m.done()
    build_enlarger(); build_sink(top); build_wall_cloth()
    m = Mass("Timer"); c = (.072, Y1, 1.962)                                                                   # the round darkroom timer; the paintings hang it 10 cm higher than draft 3 did
    m.lathe(c, [(.112, .004), (.112, -.030), (.108, -.044), (.098, -.050), (.094, -.044), (0, -.042)], STEEL, 32, axis='Y', cols=[STEEL, STEEL, STEEL, STEEL, (.86, .80, .70, 1)])
    for ang, L, w in ((PI / 2 - .5, .060, .004), (PI / 2 - 2.7, .070, .003)):
        with m.at(c[0], c[1] - .044, c[2], pitch=-ang): m.bx(-.010, L, -.003, 0, -w, w, BLACK, 0)
    m.done()
    m = Mass("Dry_Notebook")
    with m.at(.300, 3.085, top, yaw=-.03):
        m.bx(-.085, .085, -.128, .128, 0, .016, PAPER, .002)
        for k in range(11): m.bx(-.060, .055, .098 - k * .019, .100 - k * .019, .016, .0166, (.34, .30, .30, 1), 0)
        for k in range(13): m.ring((-.072 + k * .012, -.128, .010), .009, .0018, STEEL, 8, 4, 'X')
    m.done()
    m = Mass("DryBench_Things")
    m.bx(.402, .462, 2.985, 3.270, top, top + .040, PLY_DK, .003)                                               # the little divided box between notebook and sink
    bottle(m, -.928, 3.222, top, .064, .220, GLASS, None, cap=AMBER, neck=.55); bottle(m, -.782, 3.240, top, .040, .130, AMBER, None, neck=.50)
    m.done()
    m = Mass("N_Wall_Shelf"); m.bx(X0, .480, Y1 - .105, Y1, 1.372, 1.396, PLY, .004)
    for x in (-.74, -.27, .20): m.bx(x - .010, x + .010, Y1 - .016, Y1, 1.225, 1.372, DARK, 0); m.bx(x - .010, x + .010, Y1 - .085, Y1, 1.352, 1.373, DARK, 0)
    for x, r, h, c, l in ((-1.100, .042, .155, GLASS, PAPER), (-.955, .072, .290, GLASS, None), (-.810, .057, .195, (.56, .20, .12, 1), (.66, .46, .36, 1)), (-.665, .043, .172, GLASS, None), (-.552, .042, .150, AMBER, PAPER), (.390, .040, .185, GLASS, None)): bottle(m, x, Y1 - .054, 1.396, r, h, c, l, ry=min(r, .046))
    m.done()
    m = Mass("N_Wall_Prints")                                                                                  # the pair under the timer, one over the other's edge
    hang(m, [(x, 3.286, z) for x, z in ((-.096, 1.783), (.136, 1.728), (.120, 1.503), (-.144, 1.539))], ph_gate, (0, -1), curl=.002); hang(m, [(x, 3.274, z) for x, z in ((.114, 1.728), (.262, 1.697), (.259, 1.468), (.098, 1.477))], ph_frame, (0, -1), curl=.002); m.done()


def build_wall_cloth():
    """a worn cloth on a bar low on the north wall, under the bench by the sink's pipe. Paintings 1, 2, 4 and 6 each show it at the
    bench's front edge at another place; carried on to the wall behind, all four put it at the same spot to 4 cm"""
    m = Mass("N_Wall_Cloth"); z0, y = .675, Y1 - .055; m.cyl((.365, y, z0), (.635, y, z0), .011, DARK, 10)
    for x in (.380, .620): m.cyl((x, y, z0), (x, Y1, z0), .009, DARK, 8)
    n, k = 26, 14; low = ((0, .335), (.22, .315), (.40, .250), (.58, .170), (.72, .230), (.86, .345), (1, .355)); P = []
    for i in range(k + 1):
        v, row = i / k, []
        for j in range(n + 1):
            u = j / n; a, b = [(p, q) for p, q in zip(low, low[1:]) if p[0] <= u <= q[0]][0]; end = a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])
            w = .195 + .055 * v; row.append((.490 + .030 * v + w * (u - .5), y - .016 - .011 * math.sin(2 * PI * 3 * u + 1.2 * v), z0 + .012 - (z0 + .012 - end) * v))
        P.append(row)
    m.sheet(P, .012, (.46, .38, .32, 1)); m.done()


def build_enlarger():
    """draft 3's enlarger, box by box, in the form the paintings give it"""
    ex, ey, hy, z = -.35, 3.12, 3.08, .910
    m = Mass("Enlarger"); m.bx(ex - .21, ex + .21, ey - .21, Y1 - .004, z, z + .050, PLY_DK, .006); z += .050
    m.bx(ex - .072, ex + .072, 3.205, Y1 - .006, z, z + .030, DARK, .005)
    m.bx(ex - .028, ex + .028, 3.250, Y1 - .002, z + .02, 2.180, STEEL, .004); m.bx(ex - .010, ex + .010, 3.243, 3.252, z + .03, 2.160, shade(STEEL, 1.2), 0)
    m.bx(ex - .050, ex + .050, 3.170, Y1 - .004, 1.790, 1.930, DARK, .008); m.cyl((ex + .045, 3.25, 1.76), (ex + .118, 3.25, 1.76), .032, (.66, .56, .44, 1), 14, ch=.004)
    m.loft([[(ex + u, hy + v, q) for u, v in rring(2 * k, 2 * k * .92, .020, 2)] for q, k in ((1.795, .112), (1.803, .120), (2.008, .120), (2.020, .112), (2.024, .098), (2.050, .094), (2.055, .086))], (.42, .40, .38, 1))      # the lamp house and its cap
    n = 6; R = []
    for i in range(2 * n + 1): q = .112 - .050 * i / (2 * n) - (.011 if i % 2 else 0); R.append([(ex + u, hy + v, 1.797 - .125 * i / (2 * n)) for u, v in rring(2 * q, 2 * q * .92, .010, 1)])
    m.loft(R, (.12, .10, .10, 1))
    m.bx(ex - .040, ex + .040, hy - .040, hy + .040, 1.600, 1.674, DARK, .006); m.bx(ex - .050, ex + .050, hy - .046, hy + .046, 1.586, 1.602, STEEL, .003)
    m.bx(ex - .008, ex + .008, hy + .03, 3.262, 1.622, 1.640, DARK, .003); m.bx(ex + .030, ex + .165, hy - .010, hy + .010, 1.592, 1.611, DARK, .004)
    m.done()
    m = Mass("Enlarger_Easel"); m.bx(ex - .135, ex + .135, 2.945, 3.185, z, z + .020, PLY_DK, .004); m.bx(ex - .105, ex + .105, 2.975, 3.155, z + .020, z + .030, (.44, .36, .30, 1), .003); m.done()


def build_sink(top):
    m = Mass("Sink_Basin"); x, y, w, d, h = .72, 3.083, .50, .426, .165
    R = lambda k, q: [(x + u, y + v, top - .004 + q) for u, v in rring(w - 2 * k, d - 2 * k, .035, 4)]
    m.loft([R(.012, 0), R(.002, .020), R(0, h - .012), R(.006, h), R(.030, h), R(.038, h - .012), R(.052, .040)], CHINA); m.done()
    m = Mass("Sink_Faucet"); m.cyl((.72, 3.292, 1.040), (.72, 3.292, 1.190), .020, STEEL, 14, ch=.004); m.tube([(.72, 3.292, 1.180), (.72, 3.250, 1.196), (.72, 3.200, 1.188), (.72, 3.178, 1.150), (.72, 3.176, 1.110)], .016, STEEL, 12); m.cyl((.72, 3.176, 1.120), (.72, 3.176, 1.095), .021, STEEL, 14)
    m.bx(.700, .740, 3.27, Y1, 1.03, 1.06, STEEL, .004); m.cyl((.69, 3.285, 1.168), (.655, 3.285, 1.180), .010, STEEL, 10); m.done()
    m = Mass("Sink_Trap"); m.tube([(.72, 3.10, .850), (.72, 3.10, .690), (.72, 3.12, .650), (.72, 3.18, .640), (.72, 3.30, .640)], .024, STEEL, 12); m.done()


# ════════════════════════════════════════════════════════════════
def build_line_and_lamps():
    """draft 3's drying line across the room is a cable with five small red lamps in the paintings"""
    m = Mass("DryLine"); y, z = 1.35, 1.980; m.cyl((X0, y, z), (X1, y, z), .010, DARK, 10); m.done()
    m = Mass("DryLine_Lamps")
    for x in (.72, .30, -.12, -.545, -.955): m.bx(x - .016, x + .016, y - .016, y + .016, z - .022, z + .014, DARK, .003); m.bx(x - .022, x + .022, y - .022, y + .022, z - .056, z - .010, LAMP, .004)
    m.done()


def build_safelight():
    """high on the east wall; the scene's own light sits at its dome"""
    y, z = 1.87, 2.02; m = Mass("Safelight_Housing"); m.bx(1.13, X1, y - .030, y + .030, z - .030, z + .030, DARK, .004); m.bx(1.03, 1.135, y - .085, y + .085, z - .085, z + .085, DARK, .010); m.done()
    m = Mass("Safelight_Dome"); m.lathe((1.03, y, z), [(.088, .004), (.090, -.008), (.084, -.034), (.060, -.052), (.030, -.060), (0, -.062)], SAFERED, 24, axis='X'); m.done()


def build_east_and_floor():
    m = Mass("E_Wall_Prints")                                                                                  # three by the door, where only the view to the door looks
    for kind, c in ((ph_van, ((1.514, 2.038), (.940, 2.032), (1.074, 1.410), (1.652, 1.500))), (ph_corner, ((.904, 2.016), (.629, 2.034), (.689, 1.444), (.986, 1.427))), (ph_sign, ((.534, 2.023), (.246, 1.986), (.298, 1.741), (.590, 1.758)))): hang(m, [(X1 - .016, y, z) for y, z in c], kind, (-1, 0), curl=.002)
    m.done()
    m = Mass("E_Wall_Towel"); m.bx(X1 - .040, X1 - .008, 1.150, 1.230, 1.225, 1.262, STEEL, .004); m.cyl((X1 - .035, 1.190, 1.240), (X1 - .075, 1.190, 1.250), .008, STEEL, 10)
    n = 24; P = []; low = ((0, .640), (.40, .490), (.62, .600), (.78, .745), (1, .790))
    for i in range(16):
        v, row = i / 15, []; w = .10 + .175 * min(1, v * 2.0)
        for j in range(n + 1):
            u = j / n; a, b = [(p, q) for p, q in zip(low, low[1:]) if p[0] <= u <= q[0]][0]; end = a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])
            row.append((X1 - .046 - .016 * math.sin(2 * PI * 3 * u + v) * (1 - .3 * v), 1.188 + w * (.5 - u), 1.232 - (1.232 - end) * v))
        P.append(row)
    m.sheet(P, .014, (.50, .12, .10, 1)); m.done()
    m = Mass("Stool"); x, y = .55, 1.0; m.bx(x - .155, x + .155, y - .135, y + .135, .425, .455, PLY_DK, .006)
    for sx in (-1, 1):
        for sy in (-1, 1): m.bx(x + sx * .12 - .016, x + sx * .12 + .016, y + sy * .10 - .016, y + sy * .10 + .016, 0, .427, PLY_DK, .003)
        m.bx(x + sx * .12 - .010, x + sx * .12 + .010, y - .10, y + .10, .16, .185, PLY_DK, 0)
    m.done()


def main():
    clear_scene()
    build_shell()
    build_door()
    build_wet_bench()
    build_dry_bench()
    build_line_and_lamps()
    build_safelight()
    build_east_and_floor()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/darkroom.glb"))
    print(f"\n[build_darkroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
