"""Mr. Henderson's darkroom — vol6, the old half-bath off the garage.

THE TEXT (vol6_ch0_prelude): "At the Henderson house on Meadowlark Circle, in
the old half-bath off the garage — the 1974 avocado tile still on the walls —
Jesse's father is developing photographs." "He slides the paper into the
developer tray. Tongs. He watches." "The image comes up slow ... The NexCorp
van. Two men in navy polo shirts. And at the very edge of the frame, half cut
off by the border, a black pickup". "He pins it on the line and writes
something in his notebook. Then he stands there in the red light for a long
time ... and doesn't hear his son go down the hall past the door."
vol6_ch2_coda: "Mr. Henderson has three new photographs in the trays."
vol6_ch11: "the darkroom off the garage, which, by the way, has been properly
vented since July" — so in June the fan in the ceiling is shut and taped over.
(vol6_ch7_henderson_kitchen says "down the basement stairs, into the darkroom":
the two do not agree; this set follows the prologue.)

DRAFT 4 (2026-12-25), rebuilt whole. Andy, of the painted sets: "they break too
easily". Draft 3 was black walls with no tile at all, three white slabs for
trays and a flat enlarger: the painter could not tell what it was looking at.
Now: glazed avocado tile in relief to 1.37 m with a cap course and a cove base
(one tile cracked, one fallen off), dark painted plaster and a 12-inch fibre
tile ceiling; the half-bath still there under the darkroom (the toilet with
boxes on its lid, the wall-hung basin with a hose on its spout and a print
washing in it, the mirror cabinet full of bottles, the pipes, the little window
under foil and tape, the exhaust fan taped over); the wet bench with three deep
lipped trays, a photograph in each, tongs, thermometer, graduates; the dry
bench with a real enlarger, easel, timer, open notebook, contact frame,
negatives, loupe, paper boxes; the line across the room with pegged prints that
curl; negatives hanging to dry; the panelled door shut, its apron, the towel
along its foot, a line of light at the threshold and the hall behind it.
Shapes come from `_props/deep_backrooms.py` (one mesh per piece of furniture).
Kept from draft 3: the room's size, the wet bench W and dry bench N, the trays'
order and places (the markers `insert photograph` and `insert tray` look at
them), the enlarger's place, the line's place, the names of the story parts.
Draft 5 should: read the painted angles and thicken what the painter lost;
turn the door on its hinge as a view of its own if a scene ever opens it (the
hall is there); give the coda its own state (night, the line full).

Coordinate frame: Blender Z-up, metres. Room faces x ±1.2, y 0.1 (door wall)
to 3.3, ceiling 2.4. glTF export maps (x, y, z) to Godot (x, z, -y).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, export_glb
from _props.deep_backrooms import (Mass, PI, shade, mix, rring, tiles, floor_tiles, bottle, jug, accordion, graduate, funnel, carton,
                                   paperbox, spines, pinned, drape, apron, shirt, towel_over, boards, camera_on_strap, trimmer, crumple, knob, screw_plate, panel_door, frame, mark)

X0, X1, Y0, Y1, H = -1.2, 1.2, 0.1, 3.3, 2.4
TILE_H = 9 * .152                       # 1.368, shoulder height
DX0, DX1, DH = -.41, .41, 2.04          # the door opening
AVO = (.47, .52, .25, 1); GROUT = (.74, .72, .62, 1); PLASTER = (.36, .345, .32, 1); OLDPAINT = (.66, .61, .50, 1); PLY = (.40, .28, .17, 1); PLY_DK = (.26, .18, .11, 1)
TRIM = (.62, .60, .54, 1); STEEL = (.66, .67, .69, 1); CHROME = (.78, .79, .81, 1); DARK = (.13, .13, .14, 1); BLACK = (.06, .06, .07, 1)
WHITE = (.88, .88, .85, 1); PAPER = (.90, .89, .85, 1); CHINA = (.84, .84, .78, 1); TAPE = (.10, .10, .11, 1); PINE = (.72, .56, .36, 1); RED = (.62, .10, .08, 1)
TRAY = (.80, .80, .78, 1); RUBBER = (.10, .10, .11, 1)
SAFERED = (.90, .11, .09, 1)
W_TOP, D_TOP = .885, .910               # the benches' surfaces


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


# ════════════════════════════════════════════════════════════════
def build_shell():
    m = Mass("Floor")
    m.bx(X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, -.12, -.006, (.60, .57, .48, 1), 0); floor_tiles(m, X0, X1, Y0, Y1, 0, (.50, .45, .33, 1), pitch=.2, seed=4, odd=.09, crack=((6, 2),)); m.done()
    m = Mass("Wall_W"); m.bx(X0 - .2, X0, Y0 - .2, Y1 + .2, -.1, H + .1, OLDPAINT, 0); m.done()
    m = Mass("Wall_E"); m.bx(X1, X1 + .2, Y0 - .2, Y1 + .2, -.1, H + .1, OLDPAINT, 0); m.done()
    m = Mass("Wall_N"); m.bx(X0, X1, Y1, Y1 + .2, -.1, H + .1, OLDPAINT, 0); m.done()
    m = Mass("Wall_S"); m.bx(X0, DX0, Y0 - .2, Y0, -.1, H + .1, OLDPAINT, 0); m.bx(DX1, X1, Y0 - .2, Y0, -.1, H + .1, OLDPAINT, 0); m.bx(DX0, DX1, Y0 - .2, Y0, DH, H + .1, OLDPAINT, 0); m.done()
    # the avocado tile, shoulder high, its bed showing in the joints, a cap course, a cove base
    m = Mass("Wainscot")
    L, W = Y1 - Y0, X1 - X0
    for fr, w, holes, skip, crack, seed in (((X0, Y0, 0, PI / 2), L, (), ((20, 7),), ((2, 6),), 1), ((X1, Y1, 0, -PI / 2), L, (), (), ((9, 3),), 2), ((X0, Y1, 0, 0), W, (), (), (), 3),
                                            ((X1, Y0, 0, PI), W, ((X1 - DX1 - .085, X1 - DX0 + .085, 0, 9),), (), ((1, 5),), 5)):
        with m.at(*fr[:3], yaw=fr[3]):
            for a, b in (((0, w),) if not holes else ((0, holes[0][0]), (holes[0][1], w))): m.bx(a, b, -.0015, .01, 0, TILE_H, GROUT, 0)
        tiles(m, fr, w, TILE_H, AVO, holes=holes, skip=skip, crack=crack, seed=seed, up=.008, bevel=.008, grout=.009, bed=GROUT)
        with m.at(*fr[:3], yaw=fr[3]):
            for a, b in (((0, w),) if not holes else ((0, holes[0][0]), (holes[0][1], w))):
                n = max(1, round((b - a) / .152)); q = (b - a) / n
                for i in range(n):
                    c = shade(AVO, .80 + .10 * ((i * 7 + seed) % 3) / 2); u0, u1 = a + i * q + .003, a + (i + 1) * q - .003
                    m.prism([(-.003, TILE_H + .002), (-.022, TILE_H + .002), (-.022, TILE_H + .022), (-.014, TILE_H + .038), (.002, TILE_H + .042)], u0, u1, c, 'X')
                    m.prism([(0, 0), (-.034, 0), (-.030, .010), (-.019, .030), (-.016, .092), (0, .098)], u0, u1, c, 'X')
    m.done()
    # over the tile the old grooved panelling, gone over once in flat dark paint: the cream it was before shows in the grooves
    m = Mass("Panelling"); t = TILE_H + .036
    for fr, w, holes, seed in (((X0, Y0, 0, PI / 2), L, (), 1), ((X1, Y1, 0, -PI / 2), L, ((Y1 - .98, Y1 - .42, 1.60, 2.10),), 2), ((X0, Y1, 0, 0), W, (), 3), ((X1, Y0, 0, PI), W, ((X1 - DX1 - .085, X1 - DX0 + .085, 0, DH + .06),), 5)):
        boards(m, fr, w, t, H, PLASTER, holes=holes, seed=seed, gap=.014, up=.008, odd=.13)
        with m.at(*fr[:3], yaw=fr[3]): m.prism([(0, H), (0, H - .045), (-.012, H - .043), (-.034, H - .014), (-.036, H)], 0, w, shade(PLASTER, 1.25), 'X')
    m.done()
    build_ceiling()
    build_door()


def build_ceiling():
    m = Mass("Ceil"); col = (.70, .68, .61, 1)
    m.bx(X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, H, H + .12, shade(col, .72), 0)
    p = .30; nx, ny = 8, 11
    for i in range(nx):                                     # twelve-inch fibre tiles, stapled up in 1974, bevelled edges
        for j in range(ny):
            x0, x1, y0, y1 = X0 + i * p, min(X1, X0 + (i + 1) * p), Y0 + j * p, min(Y1, Y0 + (j + 1) * p)
            if y1 - y0 < .04: continue
            g, b = .003, .012; k = 1 + .05 * math.sin(i * 5.1 + j * 2.7); sag = .004 if (i, j) in ((5, 7), (5, 8)) else 0
            V = [(x0 + g, y0 + g, H), (x1 - g, y0 + g, H), (x1 - g, y1 - g, H), (x0 + g, y1 - g, H), (x0 + b, y0 + b, H - .010 - sag), (x1 - b, y0 + b, H - .010), (x1 - b, y1 - b, H - .010 - sag), (x0 + b, y1 - b, H - .010)]
            m.open(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], shade(col, k * (.86 if sag else 1)), (0, 0, -1))
    m.done()
    # the exhaust fan, shut: a card taped over its grille
    m = Mass("Ceil_Fan"); cx, cy = -.45, .78
    m.rbox((cx, cy, H - .025), (.34, .34, .034), .02, (.74, .72, .64, 1), ch=.008)
    for k in range(6): m.bx(cx - .135, cx + .135, cy - .150 + k * .060, cy - .124 + k * .060, H - .052, H - .040, (.70, .68, .60, 1), .003)
    with m.at(cx + .01, cy + .005, H - .058, yaw=.06): m.bx(-.125, .125, -.135, .135, -.006, .006, (.56, .43, .27, 1), .002)
    for s, a in ((-1, .06), (1, .06)):
        with m.at(cx + .01, cy + .005 + s * .132, H - .066, yaw=a): m.bx(-.165, .165, -.024, .024, -.003, .012, TAPE, 0)
        with m.at(cx + .01 + s * .122, cy + .005, H - .068, yaw=a): m.bx(-.024, .024, -.165, .165, -.003, .012, TAPE, 0)
    m.done()
    # the old ceiling light: its glass gone, the bulb out of its socket
    m = Mass("Ceil_Light"); cx, cy = .30, 1.05
    m.lathe((cx, cy, H), [(.0, -.010), (.125, -.010), (.130, -.018), (.120, -.034), (.060, -.044), (.030, -.048), (.030, -.086), (.024, -.088), (.021, -.070), (0, -.070)][::-1], CHROME, 20)
    m.done()


def build_door():
    # the frame and casing on both faces
    m = Mass("Door_Frame")
    for s in (-1, 1):
        x = DX0 if s < 0 else DX1
        m.bx(x - (.018 if s > 0 else 0), x + (.018 if s < 0 else 0), Y0 - .2, Y0, 0, DH, TRIM, 0)
        for y, d in ((Y0, 1), (Y0 - .2, -1)): m.prism([(0, 0), (.080, 0), (.080, d * .024), (.062, d * .030), (.020, d * .022), (0, d * .016)][::(1 if d > 0 else 1)], 0, DH + .012, TRIM, 'Z', c=(x, y, 0)) if s > 0 else m.prism([(0, 0), (-.080, 0), (-.080, d * .024), (-.062, d * .030), (-.020, d * .022), (0, d * .016)], 0, DH + .012, TRIM, 'Z', c=(x, y, 0))
    m.bx(DX0, DX1, Y0 - .2, Y0, DH - .018, DH, TRIM, 0)
    for y, d in ((Y0, 1), (Y0 - .2, -1)): m.bx(DX0 - .092, DX1 + .092, y, y + d * .034, DH + .012, DH + .100, TRIM, .008)
    m.bx(DX0 + .018, DX1 - .018, Y0 - .2, Y0 + .012, -.006, .013, (.50, .38, .24, 1), .004)      # the threshold board
    m.done()
    m = Mass("Door")
    with m.at(0, Y0 - .062, .032): panel_door(m, DX1 - DX0 - .044, DH - .054, .040, (.54, .52, .46, 1), rows=((.09, .37), (.46, .74), (.80, .94)))
    knob(m, DX1 - .085, Y0 - .042, .96, (0, 1)); knob(m, DX1 - .085, Y0 - .082, .96, (0, -1))
    # his bolt, and black tape down the lock side and across the head where light came in
    m.bx(DX1 - .150, DX1 - .030, Y0 - .044, Y0 - .032, 1.355, 1.400, STEEL, .002); m.cyl((DX1 - .150, Y0 - .024, 1.378), (DX1 + .012, Y0 - .024, 1.378), .009, CHROME, 10)
    m.bx(DX1 - .006, DX1 + .040, Y0 + .018, Y0 + .040, 1.350, 1.405, STEEL, .003); m.cyl((DX1 - .110, Y0 - .024, 1.378), (DX1 - .110, Y0 + .010, 1.378), .008, CHROME, 8)
    m.bx(DX0 + .012, DX1 - .012, Y0 - .048, Y0 - .026, DH - .052, DH - .014, TAPE, .003); m.bx(DX1 - .048, DX1 - .012, Y0 - .048, Y0 - .028, 1.42, DH - .030, TAPE, .003); m.bx(DX1 - .048, DX1 - .012, Y0 - .048, Y0 - .028, .06, .90, TAPE, .003)
    for z in (.28, 1.02, 1.80): m.cyl((DX0 + .020, Y0 - .036, z - .05), (DX0 + .020, Y0 - .036, z + .05), .009, STEEL, 8)
    m.done()
    m = Mass("Threshold_Light"); m.bx(DX0 + .02, DX1 - .02, Y0 - .100, Y0 - .070, .013, .030, (1.0, .86, .56, 1), 0); m.done()
    # the towel along the foot of the door, kicked short of the lock side
    m = Mass("Door_Towel"); rnd = random.Random(5); R = []
    for i in range(15):
        t = i / 14; x = DX0 + .015 + .56 * t; r = .046 * (1 + .10 * math.sin(i * 1.9)) * (.80 if i in (0, 14) else 1); y = Y0 + .048 + .050 * max(0, t - .55) ** 1.4 * 3
        R.append([(x, y + r * 1.15 * math.cos(2 * PI * k / 14) * (1 + .13 * math.sin(3 * 2 * PI * k / 14 + i * .8)), .040 * .95 + r * .84 * math.sin(2 * PI * k / 14) * (1 + .10 * math.sin(5 * 2 * PI * k / 14 + i))) for k in range(14)])
    m.loft(R, (.56, .52, .44, 1)); m.done()
    # the blackout curtain, drawn aside for now: a rod on brackets, black folds
    m = Mass("Curtain_Rod"); m.cyl((-.98, Y0 + .085, 2.215), (.62, Y0 + .085, 2.215), .015, STEEL, 12)
    for x in (-.98, .62): m.lathe((x, Y0 + .085, 2.215), [(.0, -.030), (.022, -.022), (.026, 0), (.022, .022), (0, .030)], STEEL, 12, axis='X')
    for x in (-.90, .54): m.bx(x - .010, x + .010, Y0, Y0 + .085, 2.200, 2.214, STEEL, 0); m.bx(x - .018, x + .018, Y0, Y0 + .008, 2.150, 2.250, STEEL, 0)
    m.done()
    m = Mass("Curtain"); P = []
    for i in range(12):
        v = i / 11; w = .34 * (.90 + .20 * v); row = []
        for j in range(33):
            u = j / 32; row.append((-.92 + w * u + .02 * v * math.sin(v * 5), Y0 + .088 + (.040 + .012 * v) * math.sin(2 * PI * 5 * u + .5 * math.sin(v * 3)) + .010 * v * math.sin(9 * u), 2.196 - 2.09 * v))
        P.append(row)
    m.sheet(P, .010, (.09, .085, .10, 1))
    for k in range(6): m.ring((-.90 + k * .060, Y0 + .085, 2.213), .024, .0045, STEEL, 12, 5, 'X')
    m.done()
    # the rubber apron on its hook on the door
    m = Mass("Apron")
    with m.at(-.03, Y0 - .042, 0, yaw=PI):
        m.bx(-.030, .030, -.008, 0, 1.660, 1.740, STEEL, .002); m.tube([(0, -.006, 1.715), (0, -.040, 1.700), (0, -.050, 1.720), (0, -.046, 1.745)], .007, STEEL, 8)
        apron(m, 0, 1.712, y=-.016)
    m.done()


# ════════════════════════════════════════════════════════════════
def build_hall():
    """behind the shut door: the hall his son goes down. Lit; only its light gets in, under the door."""
    m = Mass("Hall"); y1, y0 = Y0 - .2, Y0 - 1.45; wall = (.78, .73, .62, 1); a, b = -3.2, 3.4
    m.bx(a, b, y0, y1, -.12, -.004, (.46, .33, .21, 1), 0)
    for k in range(9): m.bx(a, b, y0 + .003 + k * .139, y0 + .136 + k * .139, -.004, .001, shade((.50, .36, .23, 1), .92 + .16 * ((k * 5) % 3) / 2), .001)
    m.bx(a, b, y0 - .1, y0, -.1, H + .1, wall, 0); m.bx(a, X0 - .2, y1, y1 + .1, -.1, H + .1, wall, 0); m.bx(X1 + .2, b, y1, y1 + .1, -.1, H + .1, wall, 0); m.bx(a, b, y0, y1, H, H + .1, (.86, .85, .80, 1), 0)
    m.bx(a - .1, a, y0, y1, -.1, H + .1, wall, 0); m.bx(b, b + .1, y0, y1, -.1, H + .1, wall, 0)
    for y, d in ((y0, 1), (y1, -1)):
        for s, e in (((a, b),) if d > 0 else ((a, DX0 - .092), (DX1 + .092, b))): m.bx(s, e, y, y + d * .016, 0, .11, WHITE, .004)
    with m.at(1.55, y0, 0, yaw=PI):
        for i, (x, z, w, h) in enumerate(((0, 1.55, .34, .42), (.52, 1.62, .28, .22), (.52, 1.32, .28, .22), (1.0, 1.52, .30, .38))): frame(m, x, z, w, h, inside=(.42, .40, .36, 1))
    with m.at(b, (y0 + y1) / 2, 0, yaw=-PI / 2): panel_door(m, .80, 2.02, .06, (.66, .64, .58, 1)); knob(m, .30, -.03, .96)
    m.lathe((.2, (y0 + y1) / 2, H), [(0, -.115), (.07, -.105), (.115, -.070), (.125, -.030), (.135, -.028), (.135, 0), (0, 0)], (1.0, .94, .78, 1), 18)
    m.bx(-2.6, -1.75, y0, y0 + .28, .40, .44, PINE, .006)                                  # a bench with shoes under it, coats over it
    for x in (-2.55, -1.80): m.bx(x - .02, x + .02, y0 + .02, y0 + .26, 0, .40, PINE, .004)
    with m.at(-2.17, y0, 0, yaw=PI):
        m.bx(-.40, .40, -.022, 0, 1.62, 1.72, PINE, .004)
        for i, x in enumerate((-.26, .02, .28)): m.cyl((x, -.01, 1.67), (x, -.085, 1.69), .010, STEEL, 8); drape(m, x, 1.67, .30, (.86, .74, .80)[i], ((.24, .30, .42, 1), (.42, .32, .22, 1), (.30, .34, .28, 1))[i], y=-.02, folds=3, deep=.05, seed=i + 2, gather=.35)
    m.done()


# ════════════════════════════════════════════════════════════════
def tray(m, x, y, z, w, d, h, col, liquid, r=.045, seed=0):
    """a deep developing tray: rounded corners, ribs in its floor, a rolled lip that runs out into a pouring spout at two corners"""
    def ring(k, q, spout=0.0):
        out = []
        for i, (u, v) in enumerate(rring(w + 2 * k, d + 2 * k, r + k, 4)):
            if spout and i in (2, 12): L = math.hypot(u, v); u += u / L * spout; v += v / L * spout       # two opposite corners
            out.append((x + u, y + v, z + q))
        return out
    m.loft([ring(-.020, 0), ring(-.012, .006), ring(0, h - .010), ring(.014, h - .008, .014), ring(.020, h - .001, .020), ring(.016, h + .006, .020), ring(.004, h + .006, .012), ring(-.007, h - .004, .004), ring(-.024, .012), ring(-.032, .008)], col)
    lo = h * .60; R = [[(x + u, y + v, z + q) for u, v in rring(w - 2 * k, d - 2 * k, r - .008, 4)] for k, q in ((.030, .009), (.012, lo - .010), (.0135, lo - .008))]
    m.loft(R, liquid)
    # the surface, moving a little where he rocks the tray: long low waves crossing, steeper toward the lip
    n, k = 30, 38; ww, dd = w - .030, d - .030; P = []
    for i in range(k + 1):
        row = []
        for j in range(n + 1):
            u, v = -ww / 2 + ww * j / n, -dd / 2 + dd * i / k; e = min(ww / 2 - abs(u), dd / 2 - abs(v)); q = math.hypot(max(0, abs(u) - ww / 2 + r), max(0, abs(v) - dd / 2 + r))
            if q > r - .012: t = (r - .012) / q; u, v = math.copysign(ww / 2 - r + max(0, abs(u) - ww / 2 + r) * t, u) if abs(u) > ww / 2 - r else u, math.copysign(dd / 2 - r + max(0, abs(v) - dd / 2 + r) * t, v) if abs(v) > dd / 2 - r else v
            a = .0014 * max(0, 1 - e / .16) + .0003; row.append((x + u, y + v, z + lo + a * (math.sin(95 * (u + .35 * v) + seed) + .7 * math.sin(120 * (v - .3 * u) + 1.7 * seed))))
        P.append(row)
    m.sheet([list(r_) for r_ in P], .002, liquid, face=(lambda i, j: shade(liquid, 1.0 + .5 * max(0, math.sin(i * .9 + j * .55 + seed)) ** 6 * (1 if min(i, k - i, j, n - j) < 6 else 0))))
    return z + lo + .0006


def build_wet_bench():
    a, b, x0, x1 = .55, 2.74, X0 + .012, -.655
    m = Mass("WetBench")
    for k in range(4): m.bx(x0 + (x1 - x0) * k / 4 + .0015, x0 + (x1 - x0) * (k + 1) / 4 - .0015, a, b, W_TOP - .042, W_TOP, shade(PLY, (1, .90, 1.08, .95)[k]), .006)
    m.bx(x1 - .018, x1 + .006, a - .006, b, W_TOP - .075, W_TOP + .034, PLY_DK, .005); m.bx(x0, x1, a - .006, a + .014, W_TOP - .075, W_TOP + .034, PLY_DK, .005)
    m.bx(x0, x0 + .018, a, b, W_TOP, W_TOP + .060, PLY_DK, .004)
    for y in (a + .04, (a + b) / 2, b - .05):
        for x in (x0 + .045, x1 - .050): m.bx(x - .034, x + .034, y - .034, y + .034, 0, W_TOP - .042, PLY_DK, .005)
        m.bx(x0 + .04, x1 - .04, y - .016, y + .016, W_TOP - .150, W_TOP - .045, PLY_DK, .004)
    m.bx(x1 - .050, x1 - .026, a + .04, b - .05, W_TOP - .150, W_TOP - .045, PLY_DK, .004)
    for k in range(5): m.bx(x0 + .030 + k * .098, x0 + .112 + k * .098, a + .05, b - .06, .262, .284, PLY, .004)      # the slatted shelf under it
    for y in (a + .04, (a + b) / 2, b - .05): m.bx(x0 + .02, x1 - .04, y - .022, y + .022, .214, .262, PLY_DK, .004)
    m.done()
    cx = -.925; names = ("Dev", "Stop", "Fix"); liq = ((.20, .13, .10, 1), (.30, .27, .16, 1), (.20, .22, .24, 1))
    for i, y in enumerate((.97, 1.65, 2.33)):
        m = Mass("Tray_" + names[i]); s = tray(m, cx, y, W_TOP, .43, .54, .088, (TRAY, (.74, .66, .50, 1), (.62, .65, .66, 1))[i], liq[i], seed=i + 1); m.done()
        if i == 0: hero_print(cx, y, s)
        else: wet_print("Tray_%s_Print" % names[i], cx + (.0, .015, -.02)[i], y + (0, .02, -.01)[i], s, (0, .10, -.14)[i], PHOTOS[i], i)
    build_wet_things(cx)


def hero_print(cx, y, s):
    """the picture coming up in the developer: an 8 x 10 on its side, a corner lifting out of the bath"""
    m = Mass("Tray_Dev_Print"); W, D, n, k = .272, .218, 50, 40
    with m.at(cx, y, s, yaw=PI / 2 - .10):                                                # its foot toward the aisle, where he stands
        def S(u, v): return (u * W, -v * D, .0028 + .016 * max(0, abs(u) + abs(v) - .82) ** 1.3 * 2.2 * (1 if u * v < 0 else .55))
        P = [[S(-.5 + j / n, -.5 + i / k) for j in range(n + 1)] for i in range(k + 1)]
        def cell(i, j):
            u, v = (j + .5) / n, (i + .5) / k
            if u < .055 or u > .945 or v < .068 or v > .932: return PAPER
            u, v = (u - .055) / .89, (v - .068) / .864
            return grey(hero_photo(u, v))
        m.sheet(P, .003, PAPER, face=cell)
    m.done()
    # bamboo tongs, their tips on the print's edge, their handles over the lip toward him
    m = Mass("Tongs"); L = .225
    for sgn in (-1, 1):
        with m.at(cx + .085, y - .115 + sgn * .004, s + .014, yaw=-.16 + sgn * .050, pitch=-.315):
            m.bx(-.012, L, -.0065, .0065, -.004, .004, PINE, .002); m.bx(-.030, .006, -.0085, .0085, -.007, .004, RUBBER, .003)
    with m.at(cx + .085, y - .115, s + .014, yaw=-.16, pitch=-.315): m.bx(L - .034, L + .004, -.019, .019, -.005, .005, shade(PINE, .8), .003)
    m.done()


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


def wet_print(name, x, y, s, yaw, kind, i):
    m = Mass(name); W, D = .252, .202
    with m.at(x, y, s, yaw=PI / 2 + yaw):
        P = [[(-W / 2 + W * j / 24, D / 2 - D * q / 20, .0026 + .014 * max(0, abs(j / 24 - .5) + abs(q / 20 - .5) - .78) ** 1.2 * 2) for j in range(25)] for q in range(21)]
        m.sheet(P, .003, PAPER, face=photo_cells(kind, 20, 24))
    m.done()
    m = Mass(name.replace("Print", "Tongs"))                                               # each bath keeps its own pair: resting across the tray's corner
    for sgn in (-1, 1):
        with m.at(-.925 + .065, y + .215 + sgn * .002, s + .046, yaw=-.12 + sgn * .055, pitch=.02): m.bx(-.06, .20, -.0065, .0065, -.004, .004, (PINE, STEEL, PINE)[i], .002); m.bx(-.080, -.055, -.009, .009, -.007, .004, RUBBER, .003)
    with m.at(-.925 + .065, y + .215, s + .046, yaw=-.12, pitch=.02): m.bx(.165, .205, -.018, .018, -.005, .005, shade((PINE, STEEL, PINE)[i], .8), .003)
    m.done()


def build_wet_things(cx):
    m = Mass("WetBench_Things"); z = W_TOP
    # south end: the dark storage tank and the jug by the developer (the concept picture), the towel over the bench's edge
    m.lathe((-1.085, .635, z), [(.058, 0), (.062, .004), (.062, .158), (.066, .160), (.066, .182), (.060, .188), (.030, .190), (.030, .206), (.024, .210)], DARK, 18)
    jug(m, -.905, .628, z, .82, (.40, .22, .10, 1), yaw=.4, cap=BLACK)
    # between the trays: thermometer in its clip, a graduate, a stirring rod across it, a beaker
    m.cyl((cx - .19, 1.335, z + .010), (cx + .10, 1.300, z + .010), .009, WHITE, 10); m.lathe((cx + .10, 1.300, z + .010), [(.010, 0), (.013, .008), (.013, .030), (.006, .036)], RED, 10, axis='X')
    graduate(m, -1.120, 1.310, z, .032, .20, turn=-.6)
    graduate(m, -1.115, 1.990, z, .040, .165, turn=-.3, liquid=(.55, .50, .34, 1)); m.cyl((-1.128, 1.985, z + .060), (-1.070, 2.030, z + .245), .0065, CHROME, 8)
    m.lathe((-.935, 1.990, z), [(.040, 0), (.044, .004), (.044, .076), (.048, .082), (.043, .082), (.039, .076), (.039, .040), (0, .040)], (.70, .72, .70, 1), 16)
    m.rbox((-.79, 1.985, z + .013), (.085, .060, .026), .012, (.78, .70, .34, 1), ch=.006)                     # a sponge
    for i, (x, y, r, h) in enumerate(((-1.105, 2.675, .040, .20), (-1.000, 2.682, .036, .17))): bottle(m, x, y, z, r, h, turn=-.7)
    funnel(m, -.865, 2.672, z, .058, up=True)
    m.done()
    # the towel hung over the bench's front edge
    m = Mass("Bench_Towel")
    with m.at(-.650, 0, 0, yaw=PI / 2): towel_over(m, .57, .78, 0, W_TOP + .036, .34, .13, (.60, .57, .50, 1), seed=2, stripe=(.34, .38, .26, 1))
    m.done()
    # on the slats under the bench: gallon jugs, spare trays on their edge, a crate, a bucket on the floor beside
    m = Mass("WetBench_Under"); z = .284
    for i, (x, y, c, yaw) in enumerate(((-1.03, .74, (.86, .85, .80, 1), .1), (-.83, .72, (.40, .22, .10, 1), -.2), (-1.02, .95, (.40, .22, .10, 1), .3), (-.82, .94, (.86, .85, .80, 1), 0))): jug(m, x, y, z, 1.0 + .06 * (i % 2), c, ((.60, .14, .10, 1), BLACK, (.16, .30, .56, 1), (.60, .14, .10, 1))[i], yaw)
    for k, c in enumerate((TRAY, (.52, .16, .12, 1), (.66, .68, .66, 1))): stacked_tray(m, -.92, 1.42, z + k * .034, .40 - .03 * k, .50 - .05 * k, c)
    carton(m, -.94, 1.98, z, .40, .36, .27, yaw=.05, label=PAPER)
    m.done()
    m = Mass("Bucket"); x, y = -.92, 2.42
    m.lathe((x, y, 0), [(.105, 0), (.110, .004), (.138, .250), (.146, .252), (.148, .262), (.138, .264), (.132, .255), (.104, .012), (0, .012)], (.40, .44, .46, 1), 20)
    m.ring((x, y, .255), .150, .0055, STEEL, 16, 6, 'X', a0=PI * 1.02, a1=PI * 1.98); m.done()
    # the rubber mat where he stands
    m = Mass("Floor_Mat"); x0, x1, y0, y1 = -.565, .02, .82, 2.52
    m.loft([[(x, y, z) for x, y in ((x0 + k, y0 + k), (x1 - k, y0 + k), (x1 - k, y1 - k), (x0 + k, y1 - k))] for z, k in ((.001, 0), (.006, 0), (.018, .030), (.0185, .034))], (.17, .16, .16, 1))
    for i in range(18): m.bx(x0 + .05, x1 - .05, y0 + .055 + i * .0895, y0 + .100 + i * .0895, .017, .026, (.20, .19, .19, 1), .003)
    m.done()
    # ── over the bench ──
    m = Mass("ChemShelf"); a, b, x0 = .62, 2.66, X0
    m.bx(x0, x0 + .225, a, b, 1.605, 1.630, PLY, .004); m.bx(x0, x0 + .185, 1.30, b, 2.005, 2.028, PLY, .004)
    for y in (a + .16, (a + b) / 2, b - .14): m.prism([(x0, 1.605), (x0 + .19, 1.605), (x0 + .19, 1.580), (x0 + .030, 1.430), (x0, 1.430)], y - .013, y + .013, PLY_DK, 'Y')
    for y in (1.42, b - .10): m.prism([(x0, 2.005), (x0 + .15, 2.005), (x0 + .15, 1.985), (x0 + .025, 1.880), (x0, 1.880)], y - .012, y + .012, PLY_DK, 'Y')
    m.bx(x0 + .205, x0 + .217, a + .01, b - .01, 1.630, 1.662, PLY_DK, .003)                       # a lip so that nothing walks off
    z = 1.630; x = x0 + .098
    row = [('b', .048, .235), ('b', .048, .220), ('a', .056, .215), ('b', .040, .185), ('j', .80, 0), ('b', .052, .245), ('b', .044, .200), ('b', .044, .205), ('a', .052, .19), ('f', .066, 0), ('b', .050, .240), ('b', .036, .165), ('b', .036, .160), ('j', .78, 0), ('b', .046, .225), ('g', .036, .19)]
    y = a + .075
    for i, (kind, r, h) in enumerate(row):
        w = {'b': r, 'a': r, 'g': r * 1.45, 'f': r, 'j': .066}[kind]; y += w
        if y + w > b - .03: break
        lab = (PAPER, (.82, .74, .50, 1), PAPER, (.70, .30, .22, 1))[i % 4]
        if kind == 'b': bottle(m, x + .012 * ((i * 3) % 3 - 1), y, z, r, h, ((.34, .17, .07, 1), (.28, .14, .07, 1), (.38, .20, .08, 1))[i % 3], label=lab, cap=(BLACK, WHITE)[i % 5 == 3], turn=.12 * (i % 3 - 1))
        elif kind == 'a': accordion(m, x, y, z, r, h)
        elif kind == 'j': jug(m, x, y, z, r, (.86, .85, .80, 1), yaw=PI / 2)
        elif kind == 'f': funnel(m, x, y, z, r, up=True); m.lathe((x, y, z + r * 2), [(.014, -.02), (.014, .01), (.0, .012)], RED, 8)
        else: graduate(m, x, y, z, r, h, turn=0)
        y += w + .012
    z = 2.028; x = x0 + .088
    paperbox(m, x, 1.42, z, .15, .20, .05, (.76, .60, .18, 1)); paperbox(m, x, 1.425, z + .050, .15, .19, .04, (.62, .16, .12, 1), yaw=.05); carton(m, x, 1.68, z, .165, .24, .16, label=None, hand=False, yaw=.03)
    jug(m, x, 1.93, z, .82, (.40, .22, .10, 1), yaw=PI / 2, cap=BLACK); jug(m, x, 2.10, z, .82, (.86, .85, .80, 1), yaw=PI / 2)
    paperbox(m, x, 2.32, z, .15, .22, .06, (.20, .30, .46, 1)); m.lathe((x, 2.54, z), [(.055, 0), (.058, .004), (.058, .12), (.062, .124), (.062, .150), (.056, .154)], STEEL, 18)
    m.done()
    # hanging under the shelf: paper towels on their spindle, tongs and a wiper on nails, a drip rag
    m = Mass("PaperTowel"); m.lathe((X0 + .100, .92, 1.505), [(.018, -.150), (.020, -.148), (.020, -.118), (.062, -.116), (.064, -.112), (.064, .112), (.062, .116), (.020, .118), (.020, .148), (.018, .150)], WHITE, 20, axis='Y')
    for s in (-1, 1): m.bx(X0 + .070, X0 + .130, .92 + s * .140 - .006, .92 + s * .140 + .006, 1.480, 1.606, PLY_DK, .003)
    m.sheet([[(X0 + .100 + .066 * math.cos(-.2 - t) if t < 1.3 else X0 + .118 + .004 * math.sin(j), .92 - .110 + .22 * j / 6, 1.505 + .066 * math.sin(-.2 - t) if t < 1.3 else 1.455 - (t - 1.3) * .10) for j in range(7)] for t in (0, .4, .8, 1.2, 1.5, 2.0, 2.5)], .004, WHITE); m.done()
    m = Mass("ChemShelf_Hooks")
    with m.at(X0 + .012, 0, 0, yaw=PI / 2):
        m.bx(1.42, 2.42, -.020, 0, 1.455, 1.505, PLY_DK, .004)
        for i, u in enumerate((1.50, 1.68, 1.90, 2.12, 2.32)):
            m.cyl((u, -.010, 1.480), (u, -.056, 1.488), .006, STEEL, 8)
            if i in (0, 3):                                                                 # tongs hung by their bow
                for s in (-1, 1):
                    with m.at(u + s * .005, -.036, 1.490, pitch=s * .045): m.bx(-.007, .007, -.005, .005, -.225, 0, STEEL if i else PINE, .002); m.bx(-.009, .009, -.007, .007, -.245, -.215, RUBBER, .002)
                m.bx(u - .016, u + .016, -.042, -.030, 1.468, 1.498, STEEL if i else PINE, .003)
            elif i == 1:                                                                    # the print wiper: a T of wood and rubber
                m.bx(u - .012, u + .012, -.048, -.030, 1.30, 1.50, PINE, .003); m.bx(u - .080, u + .080, -.054, -.026, 1.262, 1.302, PINE, .005); m.bx(u - .078, u + .078, -.044, -.036, 1.236, 1.264, RUBBER, 0)
            elif i == 2: drape(m, u, 1.488, .16, .20, (.58, .55, .47, 1), y=-.022, folds=2, deep=.03, seed=5, rows=5)
            else: m.ring((u, -.040, 1.418), .068, .011, (.20, .34, .24, 1), 20, 7, 'Y'); m.ring((u, -.026, 1.414), .060, .011, (.20, .34, .24, 1), 20, 7, 'Y')       # a coil of hose
    m.done()


def stacked_tray(m, x, y, z, w, d, col, h=.075):
    R = [[(x + u, y + v, z + q) for u, v in rring(w + 2 * k, d + 2 * k, .035 + max(k, -.02), 3)] for k, q in ((-.022, 0), (0, h - .008), (.014, h - .007), (.017, h), (.012, h + .004), (-.006, h - .002), (-.028, .008))]
    m.loft(R, col)


# ════════════════════════════════════════════════════════════════
def build_dry_bench():
    y0, y1, a, b = 2.76, Y1 - .012, X0 + .012, X1 - .012
    m = Mass("DryBench")
    for k in range(4): m.bx(a, b, y0 + (y1 - y0) * k / 4 + .0015, y0 + (y1 - y0) * (k + 1) / 4 - .0015, D_TOP - .042, D_TOP, shade(PLY, (.94, 1.06, .90, 1)[k]), .006)
    m.bx(a, b, y0 - .004, y0 + .018, D_TOP - .120, D_TOP - .040, PLY_DK, .005); m.bx(a, b, y1 - .018, y1, D_TOP, D_TOP + .060, PLY_DK, .004)
    for x in (a + .035, .28, b - .035):
        for y in (y0 + .05, y1 - .05): m.bx(x - .034, x + .034, y - .034, y + .034, 0, D_TOP - .042, PLY_DK, .005)
        m.bx(x - .016, x + .016, y0 + .05, y1 - .05, .16, .22, PLY_DK, .004)
    m.done()
    build_enlarger()
    build_timer()
    build_dry_things()


def build_enlarger():
    """the enlarger: baseboard, column with its rack and spring drum, the arm, lamp house, condenser box, negative
    carrier, bellows, lens and its swing-in red filter; under the lens the four-bladed easel with a sheet in it"""
    ex, ey = -.35, 2.985; z = D_TOP
    m = Mass("Enlarger")
    m.rbox((ex, ey, z + .016), (.46, .50, .032), .018, PLY_DK, ch=.007); z += .032
    cy = ey + .185
    m.rbox((ex, cy, z + .022), (.150, .110, .044), .020, DARK, ch=.008)
    m.bx(ex - .034, ex + .034, cy - .026, cy + .026, z + .04, 2.13, CHROME, .008); m.bx(ex - .008, ex + .008, cy - .034, cy - .022, z + .08, 2.10, STEEL, .002)      # the column, the rack down its face
    for k in range(44): m.bx(ex - .007, ex + .007, cy - .038, cy - .032, z + .10 + k * .025, z + .110 + k * .025, STEEL, 0)
    m.rbox((ex, cy, 2.145), (.088, .072, .034), .014, DARK, ch=.008)
    hy = ey - .035; hz = 1.70                                          # the carriage, with its crank; the arm; the head hung out over the board
    m.rbox((ex, cy, hz), (.118, .098, .180), .018, DARK, ch=.008)
    m.cyl((ex + .055, cy, hz + .02), (ex + .112, cy, hz + .02), .014, STEEL, 12); m.lathe((ex + .112, cy, hz + .02), [(.040, 0), (.044, .004), (.044, .016), (.038, .020)], DARK, 20, axis='X')
    m.cyl((ex + .124, cy, hz + .02), (ex + .124, cy - .075, hz - .035), .008, STEEL, 8); m.cyl((ex + .118, cy - .075, hz - .035), (ex + .168, cy - .075, hz - .035), .013, BLACK, 10, ch=.003)
    m.cyl((ex - .055, cy, hz - .03), (ex - .095, cy, hz - .03), .022, STEEL, 14, ch=.004)
    m.bx(ex - .036, ex + .036, hy + .04, cy, hz - .042, hz + .042, DARK, .012)
    # the head, top to bottom
    m.lathe((ex, hy, hz), [(.0, .305), (.030, .303), (.034, .292), (.060, .286), (.080, .268), (.090, .240), (.092, .110), (.100, .104), (.100, .060)][::-1], (.34, .37, .40, 1), 22)
    for k in range(3): m.ring((ex, hy, hz + .150 + k * .032), .0905, .005, DARK, 22, 5, 'Z')
    m.cyl((ex, hy, hz + .300), (ex, hy, hz + .325), .011, BLACK, 10)
    m.rbox((ex, hy, hz + .026), (.215, .200, .078), .022, (.30, .33, .36, 1), ch=.010); m.bx(ex - .010, ex + .010, hy - .108, hy - .098, hz + .000, hz + .052, CHROME, .003)
    m.rbox((ex, hy, hz - .026), (.200, .185, .018), .010, STEEL, ch=.004)
    m.rbox((ex + .010, hy, hz - .041), (.300, .110, .012), .008, BLACK, ch=.003); m.bx(ex + .130, ex + .185, hy - .028, hy + .028, hz - .046, hz - .036, BLACK, .003)             # the negative carrier, its handle out
    m.rbox((ex, hy, hz - .056), (.200, .185, .018), .010, STEEL, ch=.004)
    R = []; n = 7                                                                  # the bellows
    for k in range(2 * n + 1): q = .078 - .030 * k / (2 * n) - (.013 if k % 2 else 0); R.append([(ex + u, hy + v, hz - .064 - .112 * k / (2 * n)) for u, v in rring(2 * q, 2 * q, .008, 1)])
    m.loft(R, (.14, .12, .12, 1))
    for s in (-1, 1): m.cyl((ex + s * .098, hy, hz - .060), (ex + s * .098, hy, hz - .190), .007, CHROME, 8)
    m.rbox((ex, hy, hz - .184), (.226, .110, .016), .010, STEEL, ch=.004); m.lathe((ex + .112, hy, hz - .184), [(.020, 0), (.022, .004), (.022, .018), (.018, .022)], BLACK, 14, axis='X')
    m.lathe((ex, hy, hz - .192), [(.0, -.046), (.018, -.046), (.021, -.052), (.026, -.052), (.029, -.047), (.029, -.036), (.033, -.034), (.033, -.016), (.036, -.014), (.036, 0)], BLACK, 20)
    m.done()
    m = Mass("Enlarger_RedFilter"); m.cyl((ex + .070, hy, hz - .186), (ex + .070, hy, hz - .262), .006, STEEL, 8); m.bx(ex + .030, ex + .074, hy - .006, hy + .006, hz - .266, hz - .256, STEEL, 0)
    m.lathe((ex, hy, hz - .261), [(.034, -.005), (.038, -.004), (.038, .004), (.034, .005)], SAFERED, 20); m.done()
    # the easel
    m = Mass("Enlarger_Easel"); q = ey - .055
    with m.at(ex - .005, q, z, yaw=.03):
        m.rbox((0, 0, .011), (.350, .300, .022), .010, (.70, .62, .24, 1), ch=.005); m.bx(-.122, .122, -.092, .092, .022, .0245, PAPER, 0)
        for x in (-.128, .116): m.bx(x - .013, x + .013, -.140, .146, .024, .030, STEEL, .002)
        for y in (-.098, .092): m.bx(-.172, .172, y - .013, y + .013, .029, .035, STEEL, .002)
        m.bx(-.176, .176, .118, .146, .021, .040, DARK, .005); m.bx(-.176, -.146, -.146, .146, .021, .038, DARK, .005)
        for x, y in ((-.161, -.098), (-.161, .092), (-.128, .132), (.116, .132)): m.lathe((x, y, .038), [(.012, 0), (.013, .002), (.013, .010), (.010, .013)], BLACK, 12)
        for k in range(12): m.bx(-.150 + k * .025, -.148 + k * .025, .124, .134 if k % 2 else .140, .0400, .0408, WHITE, 0)
    m.done()
    m = Mass("Grain_Focuser")                                                     # the little microscope he sets on the paper to see the grain
    with m.at(ex + .165, ey - .175, z - .032 + .032, yaw=.5): m.rbox((0, 0, .006), (.062, .078, .012), .010, DARK, ch=.004); m.bx(-.006, .006, .010, .026, .010, .090, STEEL, .002); m.cyl((0, .030, .066), (0, -.030, .126), .013, BLACK, 14, ch=.003); m.cyl((0, -.026, .122), (0, -.036, .132), .017, DARK, 14); m.bx(-.022, .022, -.004, .030, .014, .018, CHROME, 0)
    m.done()
    m = Mass("Enlarger_Cord"); m.tube([(ex, hy, hz + .32), (ex - .02, hy + .06, hz + .40), (ex - .10, Y1 - .05, hz + .30), (ex - .13, Y1 - .020, 1.42), (ex - .13, Y1 - .024, 1.22), (ex - .11, Y1 - .034, 1.16)], .0065, BLACK, 7)
    with m.at(ex - .10, Y1 - .010, 0): screw_plate(m, 0, 1.17, kind='outlet')
    m.bx(ex - .124, ex - .086, Y1 - .062, Y1 - .020, 1.135, 1.168, BLACK, .005); m.done()


def build_timer():
    """the darkroom timer: a square metal case, a big dial with two hands, knobs under it"""
    m = Mass("Timer"); x, y, z = .085, 3.150, D_TOP
    with m.at(x, y, z, yaw=.10):
        m.rbox((0, 0, .125), (.225, .085, .235), .022, (.36, .38, .40, 1), axis='Y', ch=.008); m.bx(-.085, .085, -.038, .038, 0, .012, BLACK, .003)
        m.lathe((0, 0, .140), [(.088, -.040), (.100, -.041), (.100, -.052), (.094, -.054), (.090, -.050), (.088, -.047), (0, -.047)][::-1], WHITE, 32, axis='Y', cols=[WHITE, WHITE, CHROME, CHROME, CHROME, CHROME])
        for k in range(12):
            a = PI / 2 - 2 * PI * k / 12; L = .017 if k % 3 == 0 else .010
            with m.at(.072 * math.cos(a), -.0475, .140 + .072 * math.sin(a), pitch=-a): m.bx(-L / 2, L / 2, -.0022, 0, -.003, .003, BLACK, 0)
        for a, L, c, w in ((PI / 2 - .9, .064, RED, .003), (PI / 2 + .5, .042, BLACK, .004)):
            with m.at(0, -.050, .140, pitch=-a): m.bx(-.012, L, -.003, 0, -w, w, c, 0)
        m.lathe((0, 0, .140), [(.008, -.046), (.008, -.056), (.004, -.058)], CHROME, 12, axis='Y')
        for dx in (-.070, .070): m.lathe((dx, 0, .024), [(.016, -.040), (.018, -.044), (.018, -.056), (.013, -.060)], BLACK, 14, axis='Y')
        m.bx(-.014, .014, -.050, -.040, .012, .036, CHROME, .003)
        m.tube([(.06, .042, .03), (.12, .060, .012), (.10, .12, .10), (.06, .135, .24)], .006, BLACK, 7)
    with m.at(x + .03, Y1 - .010, 0): screw_plate(m, 0, 1.17, kind='outlet')
    m.done()


def build_dry_things():
    z = D_TOP
    # THE NOTEBOOK, open, his pen on it
    m = Mass("Dry_Notebook")
    with m.at(.335, 2.900, z, yaw=.14):
        m.bx(-.150, .150, -.106, .106, 0, .004, (.22, .17, .13, 1), 0)
        for s in (-1, 1):
            P = [[(s * (.002 + .142 * j / 8), .100 - .200 * i, .0085 + .011 * math.sin(min(1, j / 8 * 1.5) * PI * .62) - .004 * (j / 8) ** 3) for j in range(9)] for i in range(2)]
            m.sheet(P if s > 0 else [list(reversed(r)) for r in P], .008, PAPER)
            for k in range(12 if s < 0 else 7):
                yy = .082 - k * .0135; e = .115 + .015 * math.sin(k * 2.1); V = [(s * .002 + (s * .142 if s < 0 else 0) + dx, yy + w, .0205 + (.0030 if dx > .02 and dx < .125 else 0)) for w in (-.0011, .0011) for dx in (.014, .055, e)]
                m.open(V, [(0, 1, 4, 3), (1, 2, 5, 4)], (.20, .22, .30, 1), (0, 0, 1))
        with m.at(.055, -.045, .026, yaw=.62): m.cyl((-.062, 0, 0), (.055, 0, 0), .0052, (.10, .14, .30, 1), 10); m.cyl((-.062, 0, 0), (-.074, 0, 0), .0045, CHROME, 10, r1=.001); m.cyl((.050, 0, 0), (.068, 0, 0), .0060, CHROME, 10); m.bx(.020, .064, -.0015, .0015, .005, .0085, CHROME, 0)
    m.done()
    m = Mass("DryBench_Things")
    # the contact printing frame: a wooden frame, its glass lid lifted, a sheet of strips in it
    with m.at(.690, 2.930, z, yaw=-.08):
        m.bx(-.135, .135, -.155, .155, 0, .012, PLY_DK, .003)
        for s in (-1, 1): m.bx(s * .118, s * .146, -.166, .166, 0, .026, PINE, .005); m.bx(-.118, .118, s * .138, s * .166, 0, .026, PINE, .005)
        for k in range(5):
            m.bx(-.112, .112, -.128 + k * .052, -.086 + k * .052, .012, .0145, (.20, .19, .18, 1), 0)
            for q in range(5): mark(m, [(-.104 + q * .043, -.121 + k * .052), (-.066 + q * .043, -.121 + k * .052), (-.066 + q * .043, -.093 + k * .052), (-.104 + q * .043, -.093 + k * .052)], .0152, grey(.42 + .18 * math.sin(k * 2.3 + q * 1.7)))
    m.lathe((.735, 2.965, z + .0145), [(.022, 0), (.026, .003), (.024, .020), (.029, .024), (.030, .040), (.026, .043), (.022, .040), (0, .039)], BLACK, 18)                       # the loupe
    # sleeves of negatives, fanned; boxes of paper; film cans; the blower brush, scissors in a jar
    for k in range(4):
        with m.at(.965 + .012 * k, 2.885 + .010 * k, z + k * .004, yaw=.16 - .11 * k):
            m.bx(-.100, .100, -.075, .075, 0, .0035, (.78, .78, .74, 1), 0)
            if k == 3:
                for q in range(4): m.bx(-.092, .092, -.066 + q * .036, -.040 + q * .036, .0035, .0050, (.30, .24, .20, 1), 0)
    for k, (w, d, h, c, yw) in enumerate(((.30, .25, .050, (.78, .60, .16, 1), .02), (.29, .24, .042, (.62, .16, .12, 1), -.03), (.26, .21, .040, (.78, .60, .16, 1), .06), (.22, .17, .035, (.20, .30, .46, 1), -.09))): paperbox(m, .985, 3.135, z + sum((.050, .042, .040, .035)[:k]), w, d, h, c, yaw=yw)
    for i, (x, y) in enumerate(((.255, 3.185), (.300, 3.200), (.345, 3.180), (.322, 3.150))): m.lathe((x, y, z), [(.0155, 0), (.016, .002), (.016, .044), (.0185, .045), (.0185, .056), (.016, .058)], (BLACK, (.50, .52, .54, 1), BLACK, (.78, .64, .22, 1))[i], 14)
    m.lathe((.455, 3.170, z), [(.036, 0), (.040, .004), (.040, .090), (.042, .094), (.037, .094), (.036, .086), (0, .010)], (.70, .72, .70, 1), 16)
    for dx, dy, L, c in ((.012, .010, .20, RED), (-.014, .008, .185, (.80, .66, .20, 1)), (.002, -.016, .21, BLACK)): m.cyl((.455 - dx * .8, 3.170 - dy * .8, z + .012), (.455 + dx * 1.6, 3.170 + dy * 1.6, z + L), .0055, c, 8)
    for s in (-1, 1): m.ring((.455 + s * .017, 3.185, z + .185), .017, .0045, BLACK, 12, 6, 'Y')
    m.bx(.450, .460, 3.181, 3.189, z + .06, z + .17, STEEL, 0)
    m.soft((.560, 3.155, z + .022), (.050, .062, .044), (.20, .20, .22, 1), .7); m.cyl((.560, 3.130, z + .022), (.560, 3.070, z + .016), .009, STEEL, 10); m.cyl((.560, 3.072, z + .016), (.560, 3.028, z + .012), .012, (.72, .62, .46, 1), 10, r1=.007)
    # left of the enlarger: a stack of printed eight-by-tens face down but one, a paper cutter's board, the dodging wands
    for k in range(6):
        with m.at(-.925 + .008 * (k % 3), 2.965 + .006 * ((k * 2) % 3), z + .0035 * k, yaw=.10 + .05 * math.sin(k * 2)): m.bx(-.127, .127, -.102, .102, 0, .0032, PAPER, 0) if k < 5 else m.sheet([[(-.127 + .254 * j / 16, .102 - .204 * i / 13, .002 + .010 * (j / 16) ** 4) for j in range(17)] for i in range(14)], .003, PAPER, face=photo_cells(ph_gate, 13, 16))
    for k, (x, y, r) in enumerate(((-1.06, 3.20, .030), (-.90, 3.215, .024))): m.cyl((x, y, z + .004), (x + .16, y - .01, z + .008), .005, STEEL, 6); m.lathe((x, y, z), [(r, .001), (r, .009), (r * .9, .010)], BLACK, 14)
    m.done()
    # ── on the north wall ──
    m = Mass("Film_Drying")                                                       # negatives hung to dry, clips at both ends
    with m.at(0, Y1, 0):
        m.bx(-1.10, -.62, -.030, 0, 2.235, 2.290, PINE, .005)
        for i, (x, L) in enumerate(((-1.035, .78), (-.930, .86), (-.825, .74), (-.715, .83))):
            for zz in (2.232, 2.232 - L): m.bx(x - .024, x + .024, -.052, -.030, zz - .022, zz + .020, PINE if zz > 2.2 else STEEL, .004)
            tw = (.16, -.12, .10, -.2)[i]; n = 22
            P = [[(x + .0195 * q * math.cos(tw * r / n * 2), -.041 - .016 * math.sin(PI * r / n) - .0195 * q * math.sin(tw * r / n * 2), 2.215 - L * .955 * r / n) for q in (-1, -.62, .62, 1)] for r in range(n + 1)]
            m.sheet(P, .0035, (.24, .19, .17, 1), face=(lambda r, c, i=i: grey(.30 + .30 * abs(math.sin(r * 2.1 + i))) if c == 1 and r % 5 not in (4,) else (.20, .16, .15, 1)))
    m.done()
    m = Mass("Paper_Trimmer")
    with m.at(0, Y1, 0): m.cyl((.0, 0, 2.275), (.0, -.045, 2.283), .007, STEEL, 8); trimmer(m, 0, 2.08, y=-.006, s=.33)
    m.done()
    m = Mass("N_Wall_Shelf"); a, b = .22, 1.14                                     # negative binders and what will not fit elsewhere
    m.bx(a, b, Y1 - .205, Y1, 1.840, 1.864, PLY, .004)
    for x in (a + .10, b - .10): m.prism([(Y1, 1.840), (Y1 - .17, 1.840), (Y1 - .17, 1.818), (Y1 - .028, 1.690), (Y1, 1.690)], x - .012, x + .012, PLY_DK, 'X')
    spines(m, a + .015, a + .50, Y1 - .195, .185, 1.864, .29, seed=9, kinds=('binder', 'binder', 'book'))
    carton(m, .905, Y1 - .100, 1.864, .30, .18, .17, label=PAPER, hand=False, yaw=.02); paperbox(m, .90, Y1 - .102, 2.036, .24, .17, .045, (.78, .60, .16, 1), yaw=-.06)
    m.done()
    m = Mass("Pinned_Board")                                                      # test strips and working notes over the bench
    with m.at(0, Y1 - .010, 0):
        m.bx(.30, 1.08, -.018, .010, 1.235, 1.655, (.60, .45, .29, 1), 0)
        for p in ((.30, 1.08, 1.215, 1.243), (.30, 1.08, 1.647, 1.675)): m.bx(p[0] - .012, p[1] + .012, -.028, 0, p[2], p[3], PLY_DK, .005)
        for x in (.288, 1.064): m.bx(x, x + .028, -.028, 0, 1.243, 1.647, PLY_DK, .005)
        def strip(x, zt, tilt, seed):
            pinned(m, x, zt, .060, .235, PAPER, tilt, .030, -.018, seed=seed)
            for k in range(6):
                g = .84 - .13 * k; ca, sa = math.cos(tilt), math.sin(tilt); V = []
                for q in (0, 1):
                    for u in (-.026, .026): v = .034 + (k + q) * .032; V.append((x + u * ca + v * sa, -.018 - .0085 - .030 * (v / .235) ** 2.2, zt + u * sa - v * ca))
                m.open(V, [(0, 1, 3, 2)], grey(g), (0, -1, 0))
        strip(.375, 1.630, .05, 1); strip(.465, 1.615, -.07, 2)
        pinned(m, .610, 1.632, .150, .200, (.86, .80, .56, 1), .03, .026, -.018, lines=8, seed=3); pinned(m, .800, 1.622, .170, .215, PAPER, -.04, .030, -.018, lines=10, pins=2, seed=4, band=(.30, .34, .40, 1))
        pinned(m, .960, 1.628, .120, .150, PAPER, .08, .022, -.018, pic=(.36, .36, .35, 1), seed=5); pinned(m, .975, 1.440, .130, .100, (.74, .80, .84, 1), -.10, .018, -.018, lines=4, seed=6); pinned(m, .560, 1.400, .180, .120, PAPER, -.05, .018, -.018, lines=5, seed=7)
    m.done()
    # ── under the bench ──
    m = Mass("PaperSafe"); x, y = -.62, 3.02
    m.bx(x - .235, x + .235, y - .235, y + .235, .035, .64, (.30, .32, .34, 1), .008)
    for k, (za, zb) in enumerate(((.045, .235), (.245, .435), (.445, .630))):
        o = .030 if k == 2 else 0; m.bx(x - .222, x + .222, y - .252 - o, y - .232, za, zb, (.36, .38, .40, 1), .006)
        m.bx(x - .045, x + .045, y - .262 - o, y - .250 - o, zb - .070, zb - .036, CHROME, .002); m.bx(x - .040, x + .040, y - .264 - o, y - .259 - o, zb - .066, zb - .040, PAPER, 0)
        m.tube([(x - .050, y - .250 - o, za + .062), (x - .046, y - .276 - o, za + .056), (x + .046, y - .276 - o, za + .056), (x + .050, y - .250 - o, za + .062)], .0075, CHROME, 8)
    for sx in (-1, 1):
        for sy in (-1, 1): m.bx(x + sx * .20 - .018, x + sx * .20 + .018, y + sy * .20 - .018, y + sy * .20 + .018, 0, .036, BLACK, 0)
    m.done()
    m = Mass("DryBench_Under")
    def rolls(q, w, d, h):
        for k, (u, v, r, L, t) in enumerate(((-.12, -.06, .034, .56, .10), (-.03, .05, .030, .62, -.06), (.07, -.05, .036, .52, .04), (.13, .06, .026, .60, .16))):
            q.cyl((u, v, .014), (u + t * .5, v + .02, L), r, (PAPER, (.80, .74, .60, 1), PAPER, (.60, .58, .54, 1))[k], 14); q.lathe((u + t * .5, v + .02, L), [(r * .72, .0005), (r * .70, .0015)], DARK, 14)
    carton(m, .60, 3.03, 0, .38, .32, .30, open_=True, stuff=rolls, yaw=.06); carton(m, .985, 3.04, 0, .32, .36, .26, label=PAPER, yaw=-.04); carton(m, .980, 3.05, .26, .30, .30, .20, (.62, .60, .56, 1), yaw=.07, tape=TAPE)
    stacked_tray(m, -1.02, 3.04, 0, .30, .40, (.52, .16, .12, 1), .09); jug(m, -1.05, 3.08, .012, 1.0, (.86, .85, .80, 1)); m.done()
    # ── his stool ──
    m = Mass("Stool"); x, y = .335, 2.515; ztop = .615
    m.lathe((x, y, ztop), [(.150, -.034), (.162, -.028), (.166, -.014), (.160, 0), (.140, .002), (.0, -.006)], PINE, 24)
    L = [((x + sx * .095, y + sy * .095, ztop - .03), (x + sx * .165, y + sy * .165, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p, q in L: m.cyl(p, q, .0165, shade(PINE, .85), 10, r1=.014)
    for i in range(4):
        t = .62 if i % 2 else .46; g = lambda k: tuple(L[k][0][c] + (L[k][1][c] - L[k][0][c]) * t for c in range(3)); m.cyl(g(i), g((i + 1) % 4), .011, shade(PINE, .8), 8)
    m.done()


# ════════════════════════════════════════════════════════════════
def build_halfbath():
    """what is left of the half-bath: the toilet, the basin, the mirror cabinet, the window, the pipes"""
    # ── the toilet, its lid a shelf now ──
    m = Mass("Toilet"); cy = .70; T = lambda x, y, z: (x, cy + y, z)
    def ov(cx, a, b, z, n=20, sq=1.0):                         # an egg: rounder at the back
        return [T(cx - a * math.cos(2 * PI * k / n) * (1 if math.cos(2 * PI * k / n) > 0 else sq), b * math.sin(2 * PI * k / n), z) for k in range(n)]
    m.loft([ov(.86, .235, .115, 0), ov(.86, .230, .112, .03), ov(.86, .195, .092, .10), ov(.85, .190, .092, .18), ov(.82, .230, .130, .27), ov(.79, .270, .172, .34), ov(.785, .282, .184, .375), ov(.785, .282, .184, .390), ov(.785, .270, .174, .394)], CHINA)
    m.loft([ov(.790, .284, .186, .395), ov(.790, .290, .191, .400), ov(.790, .290, .191, .412), ov(.790, .284, .186, .416)], (.66, .64, .56, 1)); m.loft([ov(.795, .280, .184, .418), ov(.795, .288, .190, .423), ov(.795, .288, .190, .436), ov(.795, .262, .168, .446)], (.70, .68, .60, 1))
    for s in (-1, 1): m.cyl(T(1.000, s * .075 - .022, .425), T(1.000, s * .075 + .022, .425), .014, (.70, .68, .60, 1), 10)
    m.bx(.955, 1.115, cy - .11, cy + .11, .10, .395, CHINA, .03)
    m.rbox(T(1.098, 0, .560), (.176, .430, .330), .035, CHINA, ch=.012); m.rbox(T(1.093, 0, .740), (.200, .455, .036), .030, CHINA, ch=.010)
    m.bx(1.000, 1.012, cy + .120, cy + .176, .650, .680, CHROME, .004); m.cyl(T(1.004, .148, .665), T(.975, .148, .665), .008, CHROME, 8); m.cyl(T(.980, .155, .665), T(.978, .075, .652), .0085, CHROME, 8)
    m.tube([T(1.18, .235, .17), T(1.12, .235, .17), T(1.10, .225, .22), T(1.10, .180, .40)], .009, CHROME, 8); m.lathe(T(1.12, .235, .17), [(.016, -.010), (.020, -.006), (.020, .022), (.014, .030)], CHROME, 10); m.done()
    m = Mass("Toilet_Things")
    for k, (w, d, h, c, yw) in enumerate(((.32, .27, .055, (.78, .60, .16, 1), .06), (.31, .26, .050, (.62, .16, .12, 1), -.05), (.29, .24, .042, (.20, .30, .46, 1), .10))): paperbox(m, .745, cy, .447 + (0, .055, .105)[k], w, d, h, c, yaw=yw)
    # the developing tanks and an empty reel on the cistern
    z = .758
    for i, (y, r, h) in enumerate(((-.150, .048, .13), (-.030, .052, .155))): m.lathe(T(1.090, y, z), [(r * .95, 0), (r, .004), (r, h * .78), (r * 1.06, h * .79), (r * 1.06, h * .94), (r * .52, h * .95), (r * .52, h * 1.10), (r * .46, h * 1.12)], (STEEL, DARK)[i], 20)
    for q in range(2): m.lathe(T(1.090, .110, z + .001 + q * .050), [(.046, 0), (.050, .002), (.050, .007), (.046, .009)], WHITE, 20)
    for q in range(3): m.ring(T(1.090, .110, z + .012 + q * .013), .030, .004, WHITE, 16, 5)
    m.lathe(T(1.090, .110, z), [(.013, .004), (.013, .072), (.010, .074)], WHITE, 12)
    m.done()
    # ── the basin on the wall ──
    m = Mass("Basin"); y = 1.64; x = X1 - .010
    R = lambda cx, w, d, z, r, n=4: [(cx + u, y + v, z) for u, v in rring(w, d, r, n)]
    m.loft([R(x - .150, .16, .18, .640, .07), R(x - .170, .24, .28, .670, .09), R(x - .205, .36, .44, .745, .09), R(x - .218, .432, .535, .800, .07), R(x - .220, .440, .545, .812, .07), R(x - .220, .440, .545, .838, .07), R(x - .220, .428, .533, .846, .065),
            R(x - .245, .310, .420, .842, .13), R(x - .247, .285, .395, .826, .13), R(x - .250, .235, .330, .740, .11), R(x - .250, .130, .180, .712, .06)], CHINA)
    m.bx(x - .034, x, y - .270, y + .270, .838, .930, CHINA, .010)
    m.loft([[(x - .249 + u, y + v, q) for u, v in rring(w, d, r, 4)] for w, d, r, q in ((.140, .190, .06, .716), (.262, .366, .12, .786), (.260, .364, .12, .789))], (.30, .33, .34, 1))
    for s in (-1, 1):                                           # the taps
        m.lathe((x - .075, y + s * .115, .846), [(.024, 0), (.025, .004), (.017, .012), (.013, .030), (.016, .034), (.016, .050), (.010, .054)], CHROME, 14)
        for a in range(4):
            q = a * PI / 2 + .5 * s; m.cyl((x - .075, y + s * .115, .890), (x - .075 + .032 * math.cos(q), y + s * .115 + .032 * math.sin(q), .892), .0065, CHROME, 8)
            m.blob((x - .075 + .034 * math.cos(q), y + s * .115 + .034 * math.sin(q), .892), .009, CHROME, 0, 0, 4, 8)
    m.lathe((x - .075, y, .846), [(.026, 0), (.027, .004), (.018, .014), (.014, .020)], CHROME, 14); m.tube([(x - .075, y, .86), (x - .075, y, .945), (x - .090, y, .975), (x - .125, y, .985), (x - .165, y, .975), (x - .180, y, .945)], .0115, CHROME, 10)
    m.done()
    m = Mass("Basin_Hose"); m.tube([(x - .180, y, .955), (x - .181, y, .915), (x - .196, y + .03, .875), (x - .250, y + .07, .845), (x - .330, y + .07, .812), (x - .350, y + .00, .798), (x - .320, y - .09, .796)], .0125, (.62, .30, .18, 1), 9); m.ring((x - .180, y, .938), .0145, .0035, STEEL, 14, 5); m.done()
    for k, (dx, dy, yw, kind) in enumerate(((-.235, -.045, .5, ph_sign), (-.262, .060, -.35, ph_frame))):
        m = Mass("Basin_Print_%d" % k)
        with m.at(x + dx, y + dy, .794 + .007 * k, yaw=yw, pitch=.03 * (1 - 2 * k)): m.sheet([[(-.080 + .16 * j / 14, .062 - .124 * i / 11, .010 * (2 * abs(j / 14 - .5)) ** 3) for j in range(15)] for i in range(12)], .003, PAPER, face=photo_cells(kind, 11, 14))
        m.done()
    m = Mass("Basin_Pipes")                                      # the waste with its trap, two supplies with their stops
    m.lathe((x - .250, y, .640), [(.030, .010), (.032, 0), (.026, -.010), (.020, -.014)][::-1], CHROME, 14); m.tube([(x - .250, y, .650), (x - .250, y, .500), (x - .242, y, .455), (x - .210, y, .435), (x - .175, y, .455), (x - .168, y, .500), (x - .155, y, .530), (x - .125, y, .540), (x, y, .540)], .0195, CHROME, 12)
    for zz in (.555, .500): m.lathe((x - .250, y, zz), [(.024, -.012), (.027, -.008), (.027, .008), (.024, .012)], CHROME, 12)
    m.lathe((x, y, .540), [(.022, -.024), (.042, -.014), (.044, -.002), (.044, 0)], CHROME, 16, axis='X')
    for s in (-1, 1):
        yy = y + s * .135; m.cyl((x, yy, .48), (x - .060, yy, .48), .011, CHROME, 10); m.lathe((x, yy, .48), [(.014, -.014), (.028, -.008), (.030, 0)], CHROME, 14, axis='X'); m.lathe((x - .070, yy, .48), [(.013, -.020), (.017, -.016), (.017, .022), (.012, .028)], CHROME, 10)
        m.rbox((x - .100, yy, .48), (.018, .044, .026), .008, CHROME, ch=.004); m.tube([(x - .070, yy, .505), (x - .068, yy, .600), (x - .072, y + s * .115, .700), (x - .075, y + s * .115, .800)], .0085, CHROME, 8)
    m.done()
    # ── the mirror cabinet: one sliding mirror gone behind the other, his bottles in it and on it ──
    m = Mass("Mirror_Cabinet"); a, b, za, zb = 1.36, 1.92, 1.455, 1.945; xb = X1; xf = X1 - .135; c = (.72, .73, .72, 1)
    m.bx(xb - .012, xb, a, b, za, zb, c, 0)
    for q in ((a, a + .014, za, zb), (b - .014, b, za, zb), (a, b, za, za + .014), (a, b, zb - .014, zb)): m.bx(xf, xb, *q, c, .003)
    for zz in (1.620, 1.785): m.bx(xf + .035, xb, a + .012, b - .012, zz - .005, zz + .005, (.74, .78, .78, 1), 0)
    for q in ((a - .010, b + .010, za - .012, za + .018), (a - .010, b + .010, zb - .018, zb + .012), (a - .010, a + .016, za, zb), (b - .016, b + .010, za, zb)): m.bx(xf - .010, xf + .020, *q, CHROME, .004)
    m.bx(xf + .004, xf + .012, a + .014, a + .290, za + .016, zb - .016, (.80, .84, .86, 1), 0); m.bx(xf - .002, xf + .006, a + .278, a + .292, za + .016, zb - .016, CHROME, .002); m.lathe((xf, a + .262, 1.690), [(.013, -.006), (.015, -.003), (.015, .004)], CHROME, 12, axis='X')
    with m.at(xf + .004, 0, 0, yaw=-PI / 2):                    # what he has taped on the mirror
        pinned(m, -(a + .110), 1.895, .125, .165, (.86, .80, .56, 1), .05, .016, 0, lines=7, pins=0); m.bx(-(a + .145), -(a + .075), -.010, 0, 1.880, 1.902, TAPE, 0)
        pinned(m, -(a + .160), 1.665, .110, .140, PAPER, -.06, .014, 0, lines=5, pins=0, band=(.30, .34, .40, 1)); m.bx(-(a + .190), -(a + .130), -.010, 0, 1.650, 1.674, TAPE, 0)
        pinned(m, -(a + .215), 1.905, .070, .190, PAPER, .03, .014, 0, pins=0, band=(.24, .24, .25, 1)); m.bx(-(a + .245), -(a + .185), -.010, 0, 1.892, 1.914, TAPE, 0)
    for zz, items in ((1.469, ((.330, .028, .12), (.400, .034, .13), (.475, .030, .115), (.532, .020, .10))), (1.625, ((.325, .024, .11), (.385, .030, .135), (.455, .034, .12), (.525, .026, .135))), (1.790, ((.330, .030, .10), (.405, .032, .115), (.478, .028, .12)))):
        for i, (yy, r, h) in enumerate(items): bottle(m, xb - .062, a + yy, zz, r, h, ((.34, .17, .07, 1), (.66, .68, .62, 1), (.28, .14, .07, 1), (.20, .30, .40, 1))[(i + int(zz * 9)) % 4], label=PAPER, turn=PI, cap=(BLACK, WHITE)[i % 2], seg=12)
    for i, (yy, r, h) in enumerate(((.07, .044, .19), (.18, .040, .17), (.29, .046, .20), (.49, .036, .15))): bottle(m, xb - .070, a + yy, zb + .012, r, h, turn=PI + .1 * i, label=(PAPER, (.82, .74, .50, 1))[i % 2])
    funnel(m, xb - .070, a + .395, zb + .012, .050, up=True); m.done()
    # ── the little window over the toilet, foil and tape over it ──
    m = Mass("Window_Foil"); ya, yb, za, zb = .42, .98, 1.60, 2.10; xw = X1
    for q in ((ya - .075, ya, za - .02, zb + .075), (yb, yb + .075, za - .02, zb + .075), (ya - .075, yb + .075, zb, zb + .080)): m.bx(xw - .026, xw, *q, TRIM, .006)
    m.bx(xw - .070, xw, ya - .100, yb + .100, za - .046, za - .014, TRIM, .007); m.bx(xw - .020, xw, ya - .080, yb + .080, za - .110, za - .046, TRIM, .005)
    # kitchen foil, crumpled and smoothed out again, two widths overlapping, held by black tape round the edge and down the join
    rnd = random.Random(8); foil = (.62, .63, .65, 1)
    for f0, f1, off in ((ya - .012, (ya + yb) / 2 + .045, 0), ((ya + yb) / 2 - .045, yb + .012, .012)):
        n, k = 9, 15; P = []
        for i in range(k + 1): P.append([(xw - .020 - off - (.026 * rnd.random() ** 1.5 if 0 < i < k and 0 < j < n else 0), f1 - (f1 - f0) * j / n + (.012 * (rnd.random() - .5) if 0 < j < n else 0), zb + .010 - (zb - za + .016) * i / k + (.012 * (rnd.random() - .5) if 0 < i < k else 0)) for j in range(n + 1)])
        tone = [[rnd.uniform(.74, 1.16) for _ in range(n)] for _ in range(k)]; m.sheet(P, .005, foil, face=(lambda i, j, tone=tone: shade(foil, tone[i][j])))
    m.bx(xw - .066, xw - .030, (ya + yb) / 2 + .020, (ya + yb) / 2 + .060, za, zb, TAPE, .004)
    for z in (za + .012, zb - .004): m.bx(xw - .052, xw - .018, ya - .030, yb + .030, z - .020, z + .020, TAPE, .004)
    for y in (ya + .004, yb - .004): m.bx(xw - .054, xw - .018, y - .020, y + .020, za, zb + .012, TAPE, .004)
    m.done()
    m = Mass("Window_Sill_Things"); z = 1.586
    m.lathe((xw - .040, .52, z), [(.022, 0), (.024, .002), (.024, .058), (.026, .060), (.022, .062)], (.78, .64, .22, 1), 14); m.lathe((xw - .040, .59, z), [(.016, 0), (.016, .044), (.0185, .045), (.0185, .056), (.016, .058)], BLACK, 12); m.lathe((xw - .040, .64, z), [(.016, 0), (.016, .044), (.0185, .045), (.0185, .056), (.016, .058)], (.50, .52, .54, 1), 12); m.done()
    # ── between the basin and the dry bench: towels on a shelf, one on its rail, the bin ──
    m = Mass("Towel_Shelf"); a, b = 2.08, 2.66
    m.bx(X1 - .220, X1, a, b, 1.560, 1.584, PLY, .004)
    for y in (a + .08, b - .08): m.prism([(X1, 1.560), (X1 - .18, 1.560), (X1 - .18, 1.538), (X1 - .028, 1.410), (X1, 1.410)], y - .012, y + .012, PLY_DK, 'Y')
    for k in range(3): m.soft((X1 - .110, a + .165, 1.584 + .026 + k * .050), (.195, .285 - .015 * k, .054), ((.60, .57, .50, 1), (.34, .38, .26, 1), (.62, .48, .34, 1))[k], .30, seg=20)
    m.bx(X1 - .195, X1 - .025, b - .235, b - .040, 1.584, 1.700, (.20, .30, .46, 1), .010); m.bx(X1 - .150, X1 - .070, b - .170, b - .105, 1.698, 1.706, PAPER, 0)                       # a box of gloves, one coming out
    m.soft((X1 - .110, b - .138, 1.722), (.070, .055, .050), (.86, .84, .76, 1), .8); m.done()
    m = Mass("Towel_Rail"); xr = X1 - .085
    m.cyl((xr, a, 1.270), (xr, b, 1.270), .011, CHROME, 12)
    for y in (a + .012, b - .012): m.bx(xr - .012, X1 - .010, y - .012, y + .012, 1.258, 1.282, CHROME, .004); m.bx(X1 - .026, X1 - .008, y - .026, y + .026, 1.244, 1.296, CHROME, .005)
    P = []
    for i, (dx, z) in enumerate([(.030, 1.270 - .36 + .36 * k / 5) for k in range(5)] + [(.022, 1.278), (0, 1.292), (-.022, 1.278)] + [(-.030 - .004 * k, 1.270 - .54 * k / 7) for k in range(1, 8)]):
        P.append([(xr + dx + .009 * math.sin(j * 1.6 + 1) * (1 if i > 8 else .4), a + .12 + .32 * j / 9 + .006 * math.sin(i * .6), z) for j in range(10)])
    m.sheet(P, .011, (.62, .59, .52, 1), face=(lambda i, j: (.34, .38, .26, 1) if i in (12,) else (.62, .59, .52, 1))); m.done()
    m = Mass("Bin"); x, y = .985, 2.385
    m.lathe((x, y, 0), [(.105, 0), (.110, .004), (.142, .330), (.150, .333), (.150, .346), (.140, .348), (.134, .338), (.104, .014), (0, .014)], (.32, .34, .36, 1), 22)
    for i, (dx, dy, dz, r) in enumerate(((-.05, .02, .26, .060), (.05, -.03, .27, .055), (.00, .06, .285, .050), (.01, -.05, .30, .045), (.04, .05, .24, .060))): crumple(m, x + dx, y + dy, dz, r, (PAPER, (.72, .72, .70, 1))[i % 2], i)
    with m.at(x - .03, y + .01, .30, yaw=.6, pitch=-.9): m.sheet([[(.17 * i / 5, -.030 + .06 * j / 2, .02 * math.sin(i)) for j in range(3)] for i in range(6)], .004, PAPER, face=(lambda i, j: grey(.8 - .12 * i)))
    crumple(m, x - .22, y - .06, 0, .036, PAPER, 9); m.done()
    m = Mass("His_Camera")                                      # "He had his camera at the corner of Gallatin and Fifth": hung up by its strap
    with m.at(X1, 0, 0, yaw=-PI / 2): camera_on_strap(m, -2.45, 2.245, y=-.004)
    m.done()
    m = Mass("Tripod")                                          # and the tripod folded in the corner by the towels
    for a in (0, 2.1, 4.2):
        cx, cy = 1.128 + .020 * math.cos(a), 2.715 + .020 * math.sin(a); tx, ty = 1.095 + .034 * math.cos(a), 2.690 + .034 * math.sin(a)
        m.cyl((tx, ty, .016), (tx + (cx - tx) * .5, ty + (cy - ty) * .5, .42), .010, CHROME, 8); m.cyl((tx + (cx - tx) * .5, ty + (cy - ty) * .5, .40), (cx, cy, .80), .0135, BLACK, 8); m.lathe((tx, ty, 0), [(.010, 0), (.015, .004), (.013, .026)], BLACK, 10)
    m.rbox((1.128, 2.715, .82), (.070, .070, .050), .02, BLACK, ch=.006); m.cyl((1.128, 2.715, .84), (1.128, 2.715, .90), .014, CHROME, 10); m.rbox((1.128, 2.715, .915), (.075, .055, .022), .008, BLACK, ch=.005); m.cyl((1.110, 2.710, .88), (.990, 2.690, .82), .0075, CHROME, 8); m.cyl((1.010, 2.694, .83), (.955, 2.685, .803), .012, BLACK, 10)
    m.done()
    # ── pipes, conduit, switch; what hangs by the door ──
    m = Mass("Pipes"); x, y = 1.118, .182
    m.cyl((x, y, 0), (x, y, H), .050, (.40, .40, .40, 1), 16)
    for z in (.34, 1.50, 2.18): m.lathe((x, y, z), [(.052, -.050), (.062, -.044), (.062, .030), (.068, .034), (.068, .048), (.052, .052)], (.36, .36, .36, 1), 16)
    for i, xx in enumerate((.985, 1.030)): m.cyl((xx, Y0 + .040, 0), (xx, Y0 + .040, H), .013, (.60, .36, .22, 1), 10); [m.bx(xx - .020, xx + .020, Y0 + .008, Y0 + .050, z - .010, z + .010, STEEL, .002) for z in (.60, 1.85)]
    m.done()
    m = Mass("Conduit")                                         # from the switch by the door up and along the ceiling to the safelight's hook
    with m.at(0, Y0 + .010, 0, yaw=PI): screw_plate(m, -.575, 1.215, tape=TAPE)
    m.tube([(.575, Y0 + .024, 1.28), (.575, Y0 + .024, H - .060), (.590, Y0 + .040, H - .034), (.640, Y0 + .100, H - .026), (.800, 1.0, H - .026), (.800, 1.80, H - .026)], .011, STEEL, 8)
    for y, z in ((.55, 0), (1.25, 0)): m.bx(.640 + .16 * min(1, (y - .2) / .8) - .030, .640 + .16 * min(1, (y - .2) / .8) + .030, y - .010, y + .010, H - .040, H - .006, STEEL, .002)
    m.lathe((.800, 1.83, H), [(.0, -.056), (.048, -.052), (.054, -.044), (.054, -.008)], STEEL, 16); m.done()
    m = Mass("Door_Side")                                       # east of the door: his work shirt on a hook over a taped-up time and temperature card
    with m.at(0, Y0 + .0, 0, yaw=PI):
        m.bx(-.90, -.70, -.022, 0, 1.70, 1.765, PINE, .005)
        m.cyl((-.80, -.016, 1.735), (-.80, -.070, 1.752), .009, STEEL, 8)
        shirt(m, -.80, 1.738, y=-.020, col=(.30, .34, .42, 1))
        m.bx(.52, .56, -.020, 0, 1.44, 1.47, STEEL, 0)
    m.done()
    m = Mass("Drying_Screens")
    for k in range(3):
        with m.at(X0 + .095 + k * .040, .335, .10, pitch=-.09 - .012 * k):
            w, h = .40, .70 - .05 * k; c = (PINE, shade(PINE, .85), PINE)[k]
            for q in ((-w / 2, -w / 2 + .034, 0, h), (w / 2 - .034, w / 2, 0, h), (-w / 2, w / 2, 0, .034), (-w / 2, w / 2, h - .034, h), (-w / 2, w / 2, h * .5 - .014, h * .5 + .014)): m.bx(-.012, .012, *q, c, .003)
            m.bx(-.002, .002, -w / 2 + .03, w / 2 - .03, .03, h - .03, (.56, .56, .52, 1), 0)
    m.done()


# ════════════════════════════════════════════════════════════════
def build_safelight():
    """THE SAFELIGHT on its cord: socket, tin hood, ribbed ruby shade. The tscn's lamp hangs at Safelight_Dome."""
    x, y, z = .800, 1.83, 2.055
    m = Mass("Safelight_Housing"); m.cyl((x, y, H - .050), (x, y, z + .120), .008, BLACK, 8)
    m.lathe((x, y, z), [(.010, .160), (.022, .154), (.026, .120), (.026, .092), (.040, .084), (.086, .058), (.094, .050), (.094, .040), (.086, .040), (.030, .040)][::-1], (.42, .44, .44, 1), 24)
    m.bx(x + .024, x + .050, y - .006, y + .006, z + .104, z + .114, BLACK, .002); m.done()
    m = Mass("Safelight_Dome")                                  # a ruby globe, two shallow rings moulded in it
    m.lathe((x, y, z), [(.0, -.118), (.026, -.114), (.050, -.100), (.066, -.078), (.0735, -.056), (.078, -.052), (.078, -.044), (.0745, -.040), (.0760, -.010), (.0805, -.006), (.0805, .002), (.0755, .006), (.068, .034), (.058, .041), (.0, .041)], SAFERED, 24); m.done()


def build_drying_line():
    """the line across the room, a loop round a screw eye at each end, wooden pegs, the prints that curl as they dry;
    toward the wet bench a gap and two empty pegs, where the new one goes"""
    y, z = 1.42, 2.125; sag = .055; at = lambda x: z - sag * (1 - (x / 1.17) ** 2)
    m = Mass("DryLine"); m.tube([(-1.175 + 2.35 * k / 24, y, at(-1.175 + 2.35 * k / 24)) for k in range(25)], .0065, (.84, .82, .74, 1), 8)
    for s in (-1, 1):
        m.lathe((s * 1.2, y, z), [(.016, -.006 * s), (.018, -.003 * s), (.018, 0)][::1], STEEL, 10, axis='X'); m.ring((s * 1.172, y, z), .014, .0045, STEEL, 14, 6, 'Y'); m.blob((s * 1.140, y, z - .003), .014, (.84, .82, .74, 1), .2, 3, 5, 8)
        m.tube([(s * 1.140, y, z - .004), (s * 1.130, y - .010, z - .04), (s * 1.136, y - .006, z - .09)], .0055, (.84, .82, .74, 1), 6)
    def peg(x, yaw=0.0):
        with m.at(x, y, at(x), yaw=yaw):
            for s in (-1, 1): m.prism([(s * .0015, -.046), (s * .008, -.044), (s * .012, .004), (s * .009, .030), (s * .003, .008)], -.0065, .0065, PINE, 'X')
            m.cyl((-.0085, 0, .010), (.0085, 0, .010), .0055, STEEL, 8)
    prints = [(-1.02, .19, .25, .30, 1), (-.20, .25, .20, -.10, 0), (.13, .20, .25, .12, 2), (.42, .25, .20, -.06, 3), (.70, .20, .25, .16, 4), (.985, .20, .25, -.12, 5)]
    for x in (-.70, -.55): peg(x, .1)
    for i, (x, w, h, yaw, k) in enumerate(prints):
        for s in (-1, 1): peg(x + s * w * .34, yaw)
    m.done()
    for i, (x, w, h, yaw, k) in enumerate(prints):
        m = Mass("DryPrint_%d" % i); r, c = (22, 18) if h > w else (18, 22); curl = (.030, .044, .026, .050, .034, .040)[i]; tw = (.02, -.03, .03, .02, -.03, .02)[i]
        with m.at(x, y, at(x) - .030, yaw=yaw):
            P = [[(w * (j / c - .5) * (1 - .04 * (q / r) ** 2), -curl * ((q / r) ** 2.6) * 1.5 + .020 * (2 * abs(j / c - .5)) ** 2 * (.5 + q / r) * (-1 if i % 2 else 1) + tw * (j / c - .5) * q / r * 2, -h * q / r + .5 * curl * (q / r) ** 4) for j in range(c + 1)] for q in range(r + 1)]
            m.sheet(P, .0045, PAPER, face=photo_cells(PHOTOS[k], r, c))
        m.done()


def main():
    clear_scene()
    build_shell()
    build_hall()
    build_wet_bench()
    build_dry_bench()
    build_halfbath()
    build_drying_line()
    build_safelight()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/darkroom.glb"))
    print(f"\n[build_darkroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
