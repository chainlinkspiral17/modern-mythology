"""Vol 5 · Douglas's room over the laundromat, the Marigny, New Orleans. The deep build (2027-01-01), replacing the box-built room of 2026.

Used by vol5_ch8_strength (preset new_orleans_room, Saturday night) and vol5_ch20_judgement (new_orleans_room_day, three in the afternoon).
What the text says: "the room above the laundromat that Jimmy had rented for him, on a month-to-month"; "smelled, faintly, of dryer sheets"; "the
small desk under the window. He took out a piece of paper from the drawer. He took out a pen"; "the inside pocket of his jacket, which was
hanging on the back of the chair"; "the small mirror above the dresser"; "He went to the window. He looked down at the street"; "the same canvas
duffle his father had carried back from Korea"; "The chain rattled once"; and by day "The room was empty. ... Douglas's things were not there
either. The bed was made. The sink was clean. The desk was clear. On the desk, centered, was a sealed envelope"; "He climbed the back stair. He let
himself in with the key"; "The crow had perched on the windowsill".

So whatever is Douglas's carries __new_orleans_room (night) and is gone by day; the made bed and the sealed envelope carry __new_orleans_room_day.
It keeps the old plan: 3.8 x 4.8 m, x -1.9..1.9, y .1..4.9 (Blender metres, y north, z 0 the floor, the walk 3.6 m below), ceiling 2.8, door in the
middle of the south wall, window in the north wall over the desk, bed in the middle, dresser west. The washbasin, which used to stand in the desk,
hangs on the east wall. New: a landing and the back stair behind the door, and a whole street of the Marigny under the window.
The only lettering is the glass-tube LAUNDROMAT under the window, seen from behind. Plan: v5_new_orleans_room.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (_BT, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp
from _props import deep_backrooms as B, deep_den as D, deep_in as I, deep_marigny as M, deep_out as O, deep_saloon as S, deep_wreck as W, deep_old_rooms as R
from _props.deep_desert import noise, smooth
from build_new_orleans_office import skin, IRON, RUST

XW, XE, YS, YN, CEIL = -1.9, 1.9, .10, 4.90, 2.80
NIGHT, DAY = "__new_orleans_room", "__new_orleans_room_day"
PLAST, MORTAR, TRIM, WOOD, WOODD = (.72, .62, .40, 1), (.56, .50, .42, 1), (.40, .30, .20, 1), (.38, .25, .16, 1), (.24, .16, .11, 1)
BRASS, IRN, BLACK, STEEL, PAPER, CERAMIC = S.BRASS, S.IRON, S.BLACK, R.STEEL, R.PAPER, R.CERAMIC
WIN, DOOR = (.30, 1.50, .98, 2.24), (-.45, .45, 0., 2.10)
WALK = -3.60
neg = lambda h: (-h[1], -h[0], h[2], h[3])


def quad(h): a, b, c, d = h; c = c - .01 if c == 0 else c; return [(a, c), (b, c), (b, d), (a, d)]


def room():
    TR = (-.45, .45, 2.18, 2.50); wins = {'N': [WIN], 'S': [neg(DOOR), neg(TR)], 'W': [], 'E': []}
    bare = {'N': [(-1.50, 2.52, .52, .24), (1.78, .50, .18, .44)], 'S': [(1.62, 2.45, .34, .30)], 'W': [(.42, 2.50, .44, .28), (4.62, 1.30, .22, .40)], 'E': [(-3.02, .50, .40, .30), (-4.62, 2.35, .24, .40)]}
    for k, at, a, b in (('N', YN, XW, XE), ('S', YS, -XE, -XW), ('W', XW, YS, YN), ('E', XE, -YN, -YS)):
        s = Shape(f"Wall_{k}", 40); s.done = set()
        with W.on_wall(s, k, at):
            e = .2 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.3, CEIL + .1, .20, MORTAR, [quad(h) for h in wins[k]]); skin(s, a, b, 0., CEIL, wins[k], bare[k], col=PLAST, cell=.06, seed=ord(k) + 3)
            g = random.Random(ord(k))                      # old paper coming away in tongues beside the bare places
            for i, (u, z, p, q) in enumerate(bare[k]):
                for j in range(3):
                    u0, w, L = u + p * g.uniform(-.8, .7), g.uniform(.05, .13), g.uniform(.10, .26); z1 = min(CEIL - .05, z + q * g.uniform(.7, 1.15))
                    if any(h[0] - .12 < u0 < h[1] + .12 and h[2] - .1 < z1 < h[3] + .3 for h in wins[k]) or not a + .1 < u0 < b - .1: continue
                    s.cloth(lambda m, n, u0=u0, w=w, L=L, z1=z1: (u0 + (m - .5) * w * (1 - .35 * n), -.018 - .075 * n ** 2 * (1 + .3 * m), z1 - L * n + .10 * L * n ** 3), 3, 7, .0022, shade(PLAST, .92))
        s.emit()
    f = Shape("Floor_Boards", 40); g = random.Random(5); x = XW - .1
    while x < XE + .1:                                    # boards running to the window, paler where he walks
        w = g.uniform(.085, .12); y = YS - .1
        while y < YN + .1: e = min(YN + .1, y + g.uniform(1.2, 3.4)); cx, cy = x + w / 2, (y + e) / 2; worn = .30 * math.exp(-((cx - .75) / .38) ** 2) + .20 * math.exp(-(cx / .4) ** 2) * (cy < 2.6); f.box((cx, cy, -.017 + g.uniform(-.0015, .0015)), (w - .006, e - y - .004, .034), shade((.36, .24, .16, 1), g.uniform(.84, 1.1) + worn), ch=.003); y = e
        x += w
    f.box((0, 2.5, -.13), (4.2, 5.2, .18), WOODD, ch=0); f.emit()
    c = Shape("Ceil_Boards", 40); x = XW - .1
    while x < XE + .1: w = g.uniform(.075, .09); c.box((x + w / 2, 2.5, CEIL + .010), (w - .005, 5.1, .020), shade((.70, .64, .50, 1), g.uniform(.90, 1.06) * (.82 if .5 < x < 1.2 else 1.)), ch=.003); x += w
    c.box((0, 2.5, CEIL + .10), (4.2, 5.2, .16), (.50, .45, .36, 1), ch=0); c.emit(); s = Shape("Skirting", 40)
    for k, at, a, b, hs in (('N', YN, XW, XE, []), ('S', YS, -XE, -XW, [(-.56, .56)]), ('W', XW, YS, YN, []), ('E', XE, -YN, -YS, [])):
        with W.on_wall(s, k, at):
            for p, q in R.free(a, b, hs): s.box(((p + q) / 2, -.026, .085), (q - p, .020, .17), TRIM, ch=.005); s.box(((p + q) / 2, -.031, .175), (q - p, .028, .018), shade(TRIM, 1.1), ch=.005)
            s.prism([(0, CEIL), (-.07, CEIL), (-.07, CEIL - .02), (-.03, CEIL - .06), (-.03, CEIL - .10), (0, CEIL - .11)], b - a, TRIM, 'x', ((a + b) / 2, 0, 0))
            for p, q in R.free(a, b, [(h[0] - .14, h[1] + .14) for h in wins[k] if h[3] > 2.25]): s.box(((p + q) / 2, -.026, 2.33), (q - p, .020, .045), TRIM, ch=.006)
    s.emit(); w, gl = Shape("Window_N_Frame", 40), Shape("Window_N_Glass", 40); tc = (.34, .25, .17, 1)
    with W.on_wall(w, 'N', YN), W.on_wall(gl, 'N', YN): R.sash(w, gl, *WIN, 0., .20, tc, (2, 1), (2, 1), raised=.14); R.casing(w, *WIN, tc, w=.10, y=-.018, sill=.08, chips=4, seed=3); w.box((.90, .27, .955), (1.34, .22, .05), (.60, .56, .48, 1), ch=.008)
    with W.on_wall(w, 'S', YS), W.on_wall(gl, 'S', YS): R.frame(w, -.45, .45, 0., 2.50, 0., .20, .03, tc, foot=False); w.box((0, .10, 2.14), (.90, .20, .08), tc, ch=.005); R.casing(w, -.45, .45, 0., 2.50, tc, w=.10, y=-.018, head=.11, chips=4, seed=5); gl.box((0, .10, 2.33), (.85, .006, .31), R.GLASS, ch=0); w.box((0, .10, .008), (.90, .26, .026), (.46, .34, .22, 1), ch=.006)
    w.emit(); gl.emit(); d = Shape("Room_Door", 40)
    with d.at((.417, .035, .018), 180): R.panel_door(d, .834, 2.07, (.34, .28, .22, 1), t=.042, rows=((.06, .36), (.43, .93)), seed=6, chips=14)
    d.emit(); c = Shape("Door_Chain", 40)
    with W.on_wall(c, 'S', YS): c.box((-.50, -.030, 1.46), (.05, .012, .09), BRASS, ch=.003); c.box((-.33, .018, 1.46), (.13, .012, .034), BRASS, ch=.003); [c.tube([(lerp(-.49, -.35, i / 9) + .009 * math.cos(a), -.045 + .004 * math.sin(a) * (i % 2), 1.45 - .085 * 4 * (i / 9) * (1 - i / 9) + .006 * math.sin(a)) for a in [6.2832 * j / 8 for j in range(8)]], .0022, BRASS, 5, loop=True) for i in range(10)]; c.box((-.33, .016, .30), (.14, .012, .04), IRN, ch=.003); c.rod((-.40, .006, .30), (-.27, .006, .30), .007, IRN, 7)
    c.emit(); m = B.Mass("Wall_Plates")
    with m.at(0, YS + .018, 0, yaw=math.pi): B.screw_plate(m, -.72, 1.20)
    with m.at(XE - .018, 0, 0, yaw=-math.pi / 2): B.screw_plate(m, -3.62, .32, kind='outlet')
    with m.at(XW + .018, 0, 0, yaw=math.pi / 2): B.screw_plate(m, 1.86, .32, kind='outlet')
    with m.at(XW + .018, 0, 0, yaw=math.pi / 2): B.wall_clock(m, 1.55, 2.02, r=.15, hour=11.6, col=(.20, .17, .14, 1))
    m.done()
    s = Shape("Window_Shade", 40)                          # a roller blind, its cloth brown at the edge
    with W.on_wall(s, 'N', YN): s.rod((.34, -.06, 2.27), (1.46, -.06, 2.27), .020, (.62, .54, .38, 1), 12); [s.box((u, -.045, 2.27), (.012, .05, .06), IRN, ch=.002) for u in (.33, 1.47)]; s.cloth(lambda a, b: (.37 + 1.06 * a, -.082 - .006 * math.sin(a * 7 + b * 2), 1.86 + .41 * b), 10, 6, .0025, (.72, .62, .42, 1), lambda a, b: shade((.72, .62, .42, 1), .75) if a < .05 or a > .95 or b < .12 else None); s.box((.90, -.083, 1.855), (1.06, .016, .022), WOOD, ch=.004); s.tube([(.90, -.083, 1.85), (.905, -.083, 1.74), (.90, -.083, 1.68)], .003, (.80, .76, .64, 1), 5); s.tube([(.90 + .016 * math.cos(a), -.083, 1.665 + .016 * math.sin(a)) for a in [6.2832 * i / 12 for i in range(12)]], .0035, (.80, .76, .64, 1), 5, loop=True)
    s.emit()
    for i, (a, b) in enumerate(((.16, .44), (1.36, 1.64))):
        s = Shape(f"Window_Curtain_{i}", 60)
        with W.on_wall(s, 'N', YN): s.cloth(lambda p, q, a=a, b=b: (lerp(a, b, p), -.115 - .024 * math.sin(6.2832 * 4 * p + i) * (1.05 - .3 * q), lerp(.86, 2.40, q)), 32, 12, .003, (.66, .56, .44, 1), lambda p, q: (.52, .34, .26, 1) if .03 < q < .07 else None)
        s.emit()
    s = Shape("Curtain_Rod", 40)
    with W.on_wall(s, 'N', YN): s.tube([(.08, -.115, 2.415), (1.72, -.115, 2.415)], .010, BRASS, 8); [s.lump((u, -.115, 2.415), .020, BRASS, noise=0, n=9, m=6) for u in (.07, 1.73)]; [s.tube([(u, -.03, 2.40), (u, -.115, 2.41)], .008, BRASS, 7) for u in (.12, 1.68)]
    s.emit(); b = Shape("Bulb_Cord", 40); b.lathe([(0, 0), (.055, 0), (.05, -.025), (.012, -.035), (0, -.035)][::-1], CERAMIC, 16, 'z', (0, 2.5, CEIL)); b.tube([(0, 2.5, CEIL - .03), (.004, 2.5, 2.5), (0, 2.5, 2.22)], .0065, BLACK, 6); b.lathe([(.018, 2.12), (.022, 2.13), (.022, 2.20), (.012, 2.225), (0, 2.23)], BRASS, 12, 'z', (0, 2.5, 0)); b.tube([(.02, 2.5, 2.16), (.035, 2.5, 2.15), (.036, 2.5, 1.92)], .0028, (.80, .76, .64, 1), 5); b.lump((.036, 2.5, 1.91), .010, BRASS, noise=0, n=8, m=5); b.emit()
    b = Shape("Bulb_Glass", 40); b.lathe([(0, 1.995), (.030, 2.005), (.045, 2.04), (.038, 2.08), (.020, 2.115), (.016, 2.13), (0, 2.13)], (.99, .92, .70, 1), 18, 'z', (0, 2.5, 0)); b.emit()
    s = Shape("Smoke_Alarm", 40); s.lathe([(0, -.036), (.05, -.034), (.062, -.02), (.065, 0), (0, 0)], (.80, .78, .70, 1), 20, 'z', (1.0, 1.5, CEIL)); s.emit()
    s = Shape("Steam_Pipe", 40); x, y = XW + .10, YS + .12; s.rod((x, y, 0), (x, y, CEIL), .030, (.66, .58, .40, 1), 12); [s.lathe([(.030, -.012), (.055, -.010), (.055, .010), (.030, .012)], (.56, .48, .34, 1), 14, 'z', (x, y, z), loop=True) for z in (.02, 1.35, CEIL - .02)]; s.emit()


def bed():
    s = Shape("Bed_Frame", 40); x0, x1, y0, y1 = -.66, .44, 2.78, 4.74; c = (.16, .15, .15, 1); xm = (x0 + x1) / 2
    for y, h in ((y1, 1.12), (y0, .78)):
        for x in (x0, x1): s.rod((x, y, 0), (x, y, h - .06), .021, c, 12); s.lathe([(.021, 0), (.030, .01), (.018, .03), (.030, .055), (.022, .075), (0, .082)], BRASS, 12, 'z', (x, y, h - .07)); s.lathe([(0, 0), (.030, 0), (.030, .02), (.022, .03)], BLACK, 10, 'z', (x, y, 0))
        s.tube([(x0, y, h - .14), (x0 + .10, y, h - .05), (xm - .2, y, h + .0), (xm, y, h + .015), (xm + .2, y, h), (x1 - .10, y, h - .05), (x1, y, h - .14)], .016, c, 10); s.rod((x0, y, .36), (x1, y, .36), .014, c, 9)
        for i in range(1, 6): x = lerp(x0, x1, i / 6); s.rod((x, y, .36), (x, y, h - .02 - .05 * abs(i - 3) / 2), .009, c, 7); s.lathe([(.009, -.02), (.018, 0), (.009, .02)], BRASS, 9, 'z', (x, y, .62 if h > 1 else .54))
    for x in (x0, x1): s.box((x, (y0 + y1) / 2, .30), (.035, y1 - y0, .05), c, ch=.003)
    for i in range(12): y = lerp(y0 + .1, y1 - .1, i / 11); s.box((xm, y, .318), (x1 - x0, .03, .006), (.44, .43, .41, 1), ch=0)
    s.emit(); m = Shape("Bed_Mattress", 40); ring = lambda z, a: [(xm + p, (y0 + y1) / 2 + q, z) for p, q in S.rr(x1 - x0 - .03 - 2 * a, y1 - y0 - .06 - 2 * a, .07)]; m.loft([ring(.325, .03), ring(.335, .005), ring(.35, 0), ring(.48, 0), ring(.495, .006), ring(.505, .03)], (.72, .68, .58, 1)); g = random.Random(3)
    m.emit()
    # the night: sheet and blanket pushed down the bed, the pillow hit into shape; by day all of it square and tight
    SH_, BL = (.80, .76, .66, 1), (.38, .40, .34, 1); s = Shape("Bed_Bedding" + NIGHT, 60)
    def sheet(a, b):
        x, y = lerp(x0 - .03, x1 + .03, a), lerp(y0 + .06, y1 - .10, b); e = max(0, abs(2 * a - 1) - .90) / .10; return (x, y, .512 + .012 * noise(x * 7, y * 7, 3) + .008 * math.sin(x * 9 + y * 5) - .16 * e ** 1.5)
    s.cloth(sheet, 26, 30, .005, SH_); ly = lambda x, y: .53
    def blanket(a, b):
        x = lerp(x0 - .10, x1 + .16, a) + .05 * math.sin(b * 4); y = lerp(y0 + .03, 3.62 + .22 * math.sin(a * 2.6 + .4), b); e = max(0., x - (x1 - .03)) + max(0., (x0 + .01) - x); rid = .050 * (.5 + .5 * math.sin(b * 15 + a * 4 + 1.5 * math.sin(a * 5))) * smooth(.15, .9, b) + .05 * smooth(.75, 1., b); return (x if e <= 0 else (x1 - .03 + min(2. * e, .075) + .15 * e if x > 0 else x0 + .01 - min(2. * e, .075) - .15 * e), y, .535 + rid * max(0., 1 - 6 * e) + .010 * noise(x * 9, y * 9, 6) - 1.3 * e)
    s.cloth(blanket, 30, 36, .012, BL, lambda a, b: shade(BL, 1.5) if .06 < b < .09 or .11 < b < .125 else None); s.emit()
    p = Shape("Bed_Pillow" + NIGHT, 60)
    with p.at((-.13, 4.44, .515), 7): D.cushion(p, (0, 0, .07), (.66, .40, .15), SH_, seed=4, r=.06, crown=.03, welt=False, dent=.035)
    p.emit(); s = Shape("Bed_Made" + DAY, 60)
    s.cloth(lambda a, b: (lerp(x0 - .05, x1 + .05, a) if .04 < a < .96 else lerp(x0 - .035, x1 + .035, a), lerp(y0 + .035, y1 - .07, b), .530 + .003 * noise(a * 12, b * 20, 2) - .30 * (max(0, abs(2 * a - 1) - .90) / .10) - .22 * max(0., .02 - b) / .02), 30, 30, .010, BL, lambda a, b: SH_ if b > .74 else shade(BL, 1.5) if .05 < b < .07 or .09 < b < .10 else None)
    with s.at((-.11, 4.46, .535), 0): D.cushion(s, (0, 0, .075), (.72, .40, .15), SH_, seed=8, r=.05, crown=.03, welt=False)
    s.emit(); r = Shape("Bedside_Rug", 50)
    with r.at((.86, 2.52, 0), 90): D.carpet(r, 1.30, .62, ((.40, .20, .16, 1), (.24, .28, .32, 1), (.64, .52, .34, 1)), seed=6, medallion=False)
    r.emit()
    from _props.deep_ramos import boot
    from _props.deep_in import Solid
    S_ = Solid(); boot(S_, -.10, 2.56, 0., 1.25, (.30, .20, .13, 1), side=-1, slump=.15); boot(S_, .10, 2.50, 0., 1.65, (.30, .20, .13, 1), side=1, slump=.05); S_.emit("Work_Boots" + NIGHT)


def desk():
    s = Shape("Desk", 40); x0, x1, y0, y1 = .52, 1.62, 4.28, 4.80; c = (.40, .26, .16, 1); g = random.Random(2)
    for i in range(3): s.box(((x0 + x1) / 2, lerp(y0, y1, (i + .5) / 3), .745), (x1 - x0, (y1 - y0) / 3 - .0015, .030), shade(c, (1., 1.1, .9)[i]), ch=.005)
    for x in (x0 + .04, x1 - .04):
        for y in (y0 + .04, y1 - .04): s.prism([(-.022, .73), (.022, .73), (.014, 0), (-.014, 0)][::-1], .040, c, 'y', (x, y, 0))
    for x in (x0 + .04, x1 - .04): s.box((x, (y0 + y1) / 2, .665), (.022, y1 - y0 - .10, .13), c, ch=.003)
    s.box(((x0 + x1) / 2, y1 - .04, .665), (x1 - x0 - .10, .022, .13), c, ch=.003); [s.box((x, y0 + .035, .665), (w, .024, .13), c, ch=.003) for x, w in ((.68, .22), (1.46, .22))]; s.box((1.07, y0 + .035, .605), (.56, .024, .014), c, ch=0)
    for k in range(7): a = g.uniform(0, 6.28); s.box((lerp(x0 + .1, x1 - .1, g.random()), lerp(y0 + .06, y1 - .08, g.random()), .7605), (g.uniform(.02, .07), .0025, .0008), shade(c, .6), yaw=math.degrees(a), ch=0)
    s.emit(); d = Shape("Desk_Drawer", 40); o = .11; y = y0 + .03 - o   # left pulled out after the paper
    d.box((1.07, y, .670), (.54, .020, .110), shade(c, 1.08), ch=.005); [d.box((1.07 + k * .25, y + .17, .665), (.014, .34, .09), shade(c, .9), ch=0) for k in (-1, 1)]; d.box((1.07, y + .17, .625), (.50, .34, .008), shade(c, .8), ch=0); [d.lathe([(.008, 0), (.008, -.016), (.018, -.022), (.018, -.030), (0, -.034)][::-1], BRASS, 12, 'y', (1.07 + k * .14, y - .010, .670)) for k in (-1, 1)]; d.box((1.0, y + .12, .636), (.22, .15, .012), PAPER, yaw=3, ch=.001); d.box((1.24, y + .13, .634), (.10, .05, .010), (.60, .30, .20, 1), yaw=12, ch=.001); d.emit()
    z = .7615; p = Shape("Letter_Paper" + NIGHT, 40)
    with p.at((.80, 4.47, z), 8): p.cloth(lambda a, b: ((a - .5) * .185, (b - .5) * .245, .002 + .006 * math.exp(-((b - .36) / .03) ** 2) + .006 * math.exp(-((b - .68) / .03) ** 2)), 3, 16, .0008, PAPER); [p.box((-.01 - .008 * (i % 3), .085 - .0165 * i, .0042), (.150 - .02 * (i % 3), .0035, .0006), (.24, .26, .36, 1), ch=0) for i in range(11) if i not in (1, 6)]
    p.emit(); p = Shape("Letter_Pen" + NIGHT, 40)
    with p.at((.955, 4.43, z + .005), 64): p.lathe([(0, -.07), (.002, -.066), (.0042, -.05), (.0042, .05), (.0048, .052), (.0048, .07), (0, .072)], [(.5, .5, .5, 1)] * 2 + [(.16, .22, .42, 1)] * 5, 10, 'x')
    p.emit(); e = Shape("Addressed_Envelope" + NIGHT, 40); e.box((1.10, 4.62, z + .0015), (.225, .10, .0022), (.84, .80, .68, 1), yaw=-6, ch=0); e.emit()
    e = Shape("Sealed_Envelope" + DAY, 40)
    with e.at((1.07, 4.53, z), 0): e.box((0, 0, .0025), (.230, .104, .004), (.86, .82, .70, 1), ch=.001); e.box((.012, .0, .0048), (.006, .030, .0006), (.20, .22, .32, 1), ch=0); e.box((0, -.013, .0048), (.018, .005, .0006), (.20, .22, .32, 1), ch=0); e.box((.012, .014, .0048), (.022, .004, .0006), (.20, .22, .32, 1), ch=0)
    e.emit(); m = Shape("Desk_Mug" + NIGHT, 40); R.mug(m, .68, 4.70, z, (.56, .58, .52, 1), yaw=140, full=.35); m.emit()
    t = Shape("Transistor_Radio" + NIGHT, 40)
    with t.at((1.42, 4.68, z), -14): t.box((0, 0, .060), (.17, .05, .115), (.52, .20, .15, 1), ch=.010); t.box((-.03, -.027, .060), (.09, .005, .085), (.74, .68, .54, 1), ch=.002); [t.box((-.03, -.031, .030 + .012 * i), (.08, .003, .004), (.40, .34, .26, 1), ch=0) for i in range(6)]; t.lathe([(0, -.008), (.018, -.007), (.020, 0), (0, 0)], BRASS, 16, 'y', (.052, -.026, .078)); t.tube([(.06, .012, .117), (.075, .02, .33)], .0025, STEEL, 5)
    t.emit(); c_ = (.34, .24, .16, 1); I.make_real_chair("Desk_Chair", 1.07, 3.86, 0., col=c_, seed=5, back_h=.90, w=.43)
    j = Shape("Jacket_Draped" + NIGHT, 60); y = 3.640; x = 1.07; JC = (.34, .27, .19, 1)   # over the chair's back, one sleeve hanging
    path = [(y + .10, .46), (y + .085, .62), (y + .055, .80), (y + .030, .905), (y - .010, .930), (y - .050, .905), (y - .070, .74), (y - .085, .52), (y - .080, .36)]
    D.drape(j, x - .225, x + .225, path, JC, seed=3, th=.014, folds=2, deep=.006); j.tube([(x - .245, y - .005, .880), (x - .20, y - .010, .905), (x, y - .010, .912), (x + .20, y - .010, .905), (x + .245, y - .005, .880)], [.030, .040, .034, .040, .030], JC, 12)
    for k, yy, L in ((-1, y - .07, .50), (1, y - .075, .44)): j.tube([(x + k * .20, y - .03, .900), (x + k * .285, yy + .01, .84), (x + k * .30, yy, .70), (x + k * .295, yy + .01, .90 - L), (x + k * .29, yy + .02, .86 - L)], [.050, .058, .052, .046, .044], JC, 12); j.lathe([(.046, 0), (.050, .004), (.050, .05), (.046, .054)], shade(JC, .8), 12, 'z', (x + k * .292, yy + .015, .855 - L), loop=True)
    j.tube([(x - .09, y - .015, .945), (x - .05, y - .055, .935), (x + .05, y - .055, .935), (x + .09, y - .015, .945)], .018, shade(JC, .72), 9); j.prism([(-.07, 0), (.07, 0), (.07, .10), (-.07, .10)], .010, shade(JC, .9), 'y', (x - .13, y - .098, .50)); j.emit()
    b = Shape("Wastebasket", 40); b.lathe([(0, 0), (.105, 0), (.11, .006), (.135, .27), (.142, .275), (.142, .285), (.128, .285), (.104, .012), (0, .010)], (.36, .42, .40, 1), 22, 'z', (1.70, 4.02, 0)); b.emit(); b = Shape("Wastebasket_Paper" + NIGHT, 40); [D.crumpled(b, 1.70 + .05 * math.cos(2.1 * i), 4.02 + .05 * math.sin(2.1 * i), .19 + .03 * (i == 3), r=.040, seed=i, col=PAPER) for i in range(4)]; b.emit()


def dresser():
    s = Shape("Dresser", 40); c = (.36, .22, .14, 1)
    with s.at((XW + .03, 2.60, 0), 90):
        w, d, h = 1.00, .46, .86; [s.box((k * (w / 2 - .012), -d / 2, h / 2 + .03), (.024, d - .03, h - .07), c, ch=.003) for k in (-1, 1)]; s.box((0, -.01, h / 2 + .03), (w - .03, .014, h - .07), shade(c, .8), ch=0); s.box((0, -d / 2 - .005, h - .012), (w + .05, d + .03, .030), shade(c, 1.12), ch=.008); s.box((0, -d / 2, .09), (w - .04, d - .05, .03), c, ch=0); [s.prism([(-.03, .09), (.03, .09), (.016, 0), (-.016, 0)], .05, c, 'y', (k * (w / 2 - .05), yy, 0)) for k in (-1, 1) for yy in (-.05, -d + .06)]
        R.drawers(s, -w / 2 + .024, 0., .66, h - .035, -d + .02, c, 1, metal=BRASS); R.drawers(s, 0., w / 2 - .024, .66, h - .035, -d + .02, c, 1, metal=BRASS, out=(.03,)); R.drawers(s, -w / 2 + .024, w / 2 - .024, .11, .65, -d + .02, c, 2, metal=BRASS); s.box((0, -d + .05, .655), (w - .05, .05, .012), c, ch=0)
    s.emit(); z = .866; t = Shape("Room_TV", 40); v = Shape("Room_TV_Screen", 40); cc = (.19, .18, .18, 1)
    with t.at((-1.67, 2.60, z), 90 + 0), v.at((-1.67, 2.60, z), 90):
        t.box((0, .02, .215), (.54, .24, .40), cc, ch=.016); t.loft([[(a * .25, .135, .22 + b * .17) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(a * .15, .20, .20 + b * .10) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], shade(cc, .7)); R.frame(t, -.25, .25, .055, .405, -.118, -.096, .028, shade(cc, .75)); t.box((0, .02, .010), (.44, .20, .02), BLACK, ch=0); [t.lathe([(0, -.014), (.011, -.012), (.012, 0), (0, 0)], STEEL, 12, 'y', (.12 + .04 * i, -.100, .038)) for i in range(3)]
        v.panel(S.rr(.43, .29, .04), lambda a, b: (a, -.102 - .016 * (1 - (a / .22) ** 2) * (1 - (b / .15) ** 2), .232 + b), .004, (.16, .22, .26, 1), step=.05, out=(0, -1, 0)); t.tube([(-.05, .05, .415), (-.10, .07, .45), (-.34, .09, .60)], .003, STEEL, 5); t.tube([(-.05, .05, .415), (.0, .07, .45), (.25, .09, .62)], .003, STEEL, 5); t.lathe([(0, 0), (.035, 0), (.030, .015), (0, .03)], BLACK, 14, 'z', (-.05, .05, .410))
    t.emit(); v.emit(); k = Shape("Dresser_Things", 40); k.lathe([(0, 0), (.065, 0), (.085, .016), (.087, .022), (.078, .022), (.060, .006), (0, .006)], (.60, .66, .62, 1), 22, 'z', (-1.64, 2.99, z)); k.emit(); k = Shape("Dresser_Things_His" + NIGHT, 40); [k.lathe([(0, 0), (.0115, 0), (.0115, .0016), (0, .0016)], (STEEL, (.66, .40, .26, 1))[i % 2], 10, 'z', (-1.64 + .03 * math.cos(i * 1.9), 2.99 + .03 * math.sin(i * 1.9), z + .007 + .0016 * i)) for i in range(6)]
    D.bottle(k, -1.76, 2.20, z, h=.20, r=.032, col=(.30, .44, .34, 1), label=PAPER); k.lathe([(0, 0), (.030, 0), (.032, .09), (.029, .09), (.027, .008), (0, .008)], (.70, .76, .76, 1), 14, 'z', (-1.66, 2.27, z)); [k.tube([(-1.66 + .01 * i, 2.27, z + .02), (-1.67 + .035 * i, 2.285, z + .17)], .005, ((.30, .50, .66, 1), (.80, .78, .70, 1))[i], 6) for i in (0, 1)]; k.box((-1.55, 2.14, z + .012), (.085, .055, .022), (.26, .18, .12, 1), yaw=20, ch=.004); k.emit()
    I.make_framed("Small_Mirror", (XW + .018, 2.60, 1.66), '+X', .46, .58, bar=.040, deep=.026, mat=.004, picture='boat', col=(.30, .20, .13, 1), seed=2, name="Small_Mirror_Frame", picture_name="Small_Mirror_Backing"); m = Shape("Small_Mirror", 40); m.box((XW + .046, 2.60, 1.66), (.005, .40, .52), (.60, .66, .66, 1), ch=.002); m.emit()


def corners():
    s = Shape("Nightstand", 40); x, y, c = -1.00, 4.52, (.34, .22, .14, 1); [s.box((x + a * .17, y + b * .15, .30), (.030, .030, .60), c, ch=.004) for a in (-1, 1) for b in (-1, 1)]; s.box((x, y, .612), (.42, .38, .024), shade(c, 1.1), ch=.006); s.box((x, y, .22), (.34, .30, .018), c, ch=.003); [s.box((x + a * .17, y, .53), (.018, .28, .12), c, ch=0) for a in (-1, 1)]; s.box((x, y + .15, .53), (.32, .018, .12), c, ch=0); s.emit(); d = Shape("Nightstand_Drawer", 40); R.drawers(d, x - .155, x + .155, .47, .595, y - .155, shade(c, 1.1), metal=BRASS); d.emit()
    z = .625; h = Shape("Nightstand_Things" + NIGHT, 40); D.tumbler(h, x - .09, y + .06, z, fill=.5, drink=(.70, .78, .78, 1), r=.034, h=.11); h.box((x + .10, y - .07, z + .011), (.056, .086, .021), (.78, .74, .64, 1), yaw=18, ch=.002); h.box((x + .10, y - .055, z + .0225), (.056, .05, .001), (.62, .18, .13, 1), yaw=18, ch=0); h.box((x + .03, y - .11, z + .004), (.045, .05, .006), (.30, .36, .44, 1), yaw=-12, ch=.001); h.box((x - .10, y - .09, z + .002), (.05, .026, .003), (.60, .20, .14, 1), yaw=30, ch=0); h.tube([(x - .075 + .009 * math.cos(a), y - .075 + .009 * math.sin(a), z + .003) for a in [6.2832 * i / 10 for i in range(10)]], .0014, BRASS, 5, loop=True); h.box((x - .045, y - .070, z + .002), (.045, .007, .002), BRASS, yaw=20, ch=0); h.box((x, y + .0, .245), (.20, .14, .03), (.42, .44, .40, 1), yaw=8, ch=.003); h.emit()
    # the basin on the east wall, its pipes, a strip of tin behind it
    b = Shape("Basin_Bowl", 40); P = CERAMIC
    with b.at((XE - .018, 2.62, 0), -90):                  # back on y 0, front to -y
        R_ = lambda w, d, z, cy, r: [(p, cy + q, z) for p, q in S.rr(w, d, r, 6)]; b.loft([R_(.24, .16, .66, -.15, .07), R_(.40, .30, .72, -.18, .10), R_(.48, .385, .80, -.1925, .06), R_(.48, .385, .838, -.1925, .06), R_(.47, .375, .845, -.1925, .055), R_(.37, .25, .840, -.215, .09), R_(.33, .21, .77, -.215, .09), R_(.18, .11, .715, -.215, .05)], P, caps=False); b.add(R_(.24, .16, .66, -.15, .07), [list(range(28))[::-1]], P, closed=False); b.add(R_(.18, .11, .715, -.215, .05), [list(range(28))], P, closed=False); b.box((0, -.016, .89), (.48, .030, .11), P, ch=.010); b.lathe([(0, 0), (.020, 0), (.020, .003), (0, .003)], STEEL, 14, 'z', (0, -.215, .716))
        for k in (-1, 1): b.lathe([(.018, 0), (.018, .03), (.012, .04), (.012, .055), (0, .06)], STEEL, 12, 'z', (k * .13, -.060, .842)); [b.rod((k * .13 - .024 * math.cos(a), -.060 - .024 * math.sin(a), .898), (k * .13 + .024 * math.cos(a), -.060 + .024 * math.sin(a), .898), .0055, P, 7) for a in (.5, 2.07)]; b.tube([(k * .13, -.05, .70), (k * .13, -.05, .46), (k * .13, -.01, .44)], .009, (.60, .40, .24, 1), 8)
        b.tube([(0, -.060, .842), (0, -.060, .93), (0, -.085, .955), (0, -.14, .945), (0, -.15, .92)], .011, STEEL, 10); b.tube([(0, -.15, .66), (0, -.15, .47), (.02, -.13, .40), (.07, -.10, .40), (.085, -.08, .46), (.085, -.01, .50)], .018, (.62, .62, .60, 1), 10); [b.prism([(0, .66), (-.28, .76), (-.28, .74), (0, .58)], .020, IRN, 'x', (k * .17, 0, 0)) for k in (-1, 1)]
        b.box((0, -.005, 1.16), (.60, .008, .42), (.70, .70, .62, 1), ch=.002); [b.box((0, -.010, 1.06 + .105 * i), (.60, .004, .004), (.50, .50, .44, 1), ch=0) for i in range(3)]; [b.box((-.195 + .13 * i, -.010, 1.16), (.004, .004, .42), (.50, .50, .44, 1), ch=0) for i in range(4)]; b.box((.0, -.06, 1.395), (.44, .11, .014), (.66, .70, .68, 1), ch=.004)
        b.lathe([(0, 0), (.042, 0), (.046, .010), (.040, .010), (0, .004)], (.60, .66, .62, 1), 16, 'z', (.19, -.10, .846)); b.box((.19, -.10, .860), (.055, .034, .018), (.78, .72, .52, 1), yaw=10, ch=.006)
    b.emit(); k = Shape("Basin_Things" + NIGHT, 40)
    with k.at((XE - .018, 2.62, 0), -90): k.lathe([(0, 0), (.028, 0), (.030, .08), (.027, .08), (.025, .008), (0, .008)], (.62, .70, .70, 1), 14, 'z', (-.14, -.06, 1.403)); k.tube([(-.14, -.06, 1.42), (-.16, -.07, 1.56)], .0045, (.76, .30, .22, 1), 6); k.box((-.02, -.06, 1.412), (.10, .03, .018), (.80, .80, .76, 1), ch=.006); k.lathe([(0, 0), (.022, 0), (.022, .09), (.012, .10), (0, .10)], (.30, .46, .40, 1), 14, 'z', (.12, -.06, 1.403))
    k.emit(); t = Shape("Hook_Towel", 60)
    with W.on_wall(t, 'E', XE), t.at((-3.22, -.018, 0)): t.lathe([(0, -.05), (.012, -.048), (.008, -.02), (.018, 0), (0, 0)], BRASS, 10, 'y', (0, 0, 1.52)); t.cloth(lambda a, b: ((a - .5) * .30 * (.25 + .75 * (1 - b) ** .6), -.030 - .020 * math.sin(a * 16) * (1 - .6 * b) - .015 * b, .86 + .66 * b), 18, 14, .006, (.62, .66, .60, 1), lambda a, b: (.40, .30, .26, 1) if .08 < b < .12 or .15 < b < .17 else None)
    t.emit(); p = Shape("Poster", 40)                      # a second line: a horn, an umbrella, no words
    with W.on_wall(p, 'E', XE), p.at((-1.42, -.018, 1.56), 0, pitch=-1.2):
        p.cloth(lambda a, b: ((a - .5) * .58, -.004 - .020 * max(0, a - .9) * 8 * max(0, .15 - b) * 6, (b - .5) * .82), 8, 8, .0015, (.76, .60, .30, 1)); p.prism([(-.24, -.33), (.24, -.33), (.24, -.12), (.10, -.18), (-.04, -.10), (-.24, -.20)], .002, (.40, .20, .32, 1), 'y', (0, -.007, 0)); p.prism([(-.19, .14), (-.02, .30), (.15, .14), (.09, .165), (.035, .145), (-.02, .165), (-.075, .145), (-.13, .165)], .003, (.64, .18, .13, 1), 'y', (0, -.008, 0)); p.tube([(-.02, -.009, .28), (-.02, -.009, -.08)], .004, (.20, .16, .14, 1), 5); p.prism([(-.12, -.02), (.08, .03), (.16, .10), (.19, .06), (.17, .0), (.08, .0), (-.12, -.045)], .003, (.86, .72, .30, 1), 'y', (.0, -.011, 0)); [p.prism([(.016 * math.cos(a), .016 * math.sin(a)) for a in [6.2832 * i / 8 for i in range(8)]], .002, (.40, .50, .44, 1), 'y', (u, -.008, v)) for u, v in ((.18, .30), (-.20, .33), (.07, .35), (.22, .20), (-.22, .02))]; [p.box((u, -.009, v), (.05, .003, .02), (.82, .78, .62, 1), ch=0) for u in (-.26, .26) for v in (-.38, .38)]
    p.emit(); I.make_framed("Old_Print", (XW + .018, 3.72, 1.62), '+X', .34, .42, bar=.03, deep=.022, mat=.03, picture='bayou', col=(.30, .20, .13, 1), seed=11); I.make_box_fan("Box_Fan", -1.52, 1.28, yaw=1.15, w=.50)
    d = Shape("Canvas_Duffle" + NIGHT, 60); CV = (.42, .42, .28, 1); cx, cy = 1.44, 1.30  # from Korea: canvas gone soft, brass eyes, a strap
    def bag(a, b):
        L = .78; t = b * L - L / 2; e = (1 - abs(2 * b - 1) ** 5) ** .5 if 0 < b < 1 else 0.; q = a * 6.2832; r = .185 * max(.25, e) * (1 + .05 * math.sin(3 * q + 9 * b) + .05 * noise(a * 6, b * 9, 2)); z_ = r * math.sin(q) * .92; return (r * math.cos(q) * 1.06, t, max(-.150, z_) + .156)
    with d.at((cx, cy, 0), 14):
        n, m = 22, 20; d.loft([[bag(i / n, j / m) for i in range(n)] for j in range(m + 1)], CV); [d.tube([tuple(p[k] + (0, 0, .002)[k] for k in range(3)) for p in [bag(i / 16, b) for i in range(17)]], .0055, shade(CV, .7), 5) for b in (.20, .80)]; d.tube([(.0, -.30, .320), (.05, -.16, .345), (.09, 0, .350), (.05, .16, .345), (0, .30, .320)], [.011, .013, .014, .013, .011], shade(CV, .78), 7); [d.lathe([(.008, 0), (.014, .001), (.014, .004), (.008, .005)], BRASS, 10, 'y', (.06 * math.cos(a), .385, .156 + .06 * math.sin(a)), loop=True) for a in (.5, 1.6, 2.7, 3.8, 4.9, 6.0)]; d.tube([(.06 * math.cos(a), .392, .156 + .06 * math.sin(a)) for a in [6.2832 * i / 12 for i in range(12)]], .005, (.60, .54, .40, 1), 5, loop=True); d.box((.02, -.02, .336), (.10, .16, .004), shade(CV, .85), yaw=8, ch=0)
    d.emit(); g = Shape("Gas_Heater", 40)                  # a little gas fire, cold since March
    with g.at((-.98, YS + .03, 0), 180): g.box((0, -.10, .30), (.46, .17, .50), (.48, .36, .24, 1), ch=.02); g.box((0, -.188, .30), (.36, .014, .34), BLACK, ch=.004); [g.box((-.14 + .07 * i, -.196, .28), (.045, .016, .26), (.78, .72, .60, 1), ch=.004) for i in range(5)]; [g.box((k * .18, -.10, .025), (.04, .14, .05), IRN, ch=.004) for k in (-1, 1)]; g.tube([(.24, -.06, .10), (.30, -.05, .09), (.30, -.02, 0.02)], .010, BRASS, 7); g.box((0, -.10, .56), (.50, .20, .018), (.42, .30, .20, 1), ch=.005)
    g.emit()


def landing():
    """behind the door: a board landing, the back stair going down to the yard, a small window, a bulb"""
    X0, X1, Y0, Y1, H = -2.9, 1.1, -1.60, -.10, 2.80; c = (.52, .48, .36, 1); w = Shape("Landing_Walls", 40); SW_ = (-.30, .30, 1.10, 1.95)
    for k, at, a, b, hs, zb in (('S', Y0, -X1, -X0, [neg(SW_)], -3.7), ('W', X0, Y0, Y1, [], -3.7), ('E', X1, -Y1, -Y0, [], -.2)):
        with W.on_wall(w, k, at): e = .15 if k == 'S' else 0.; W.holed(w, a - e, b + e, zb, H + .1, .15, shade(c, .8), [quad(h) for h in hs]); n = int((b - a) / .16); [w.box((lerp(a, b, (i + .5) / n), -.009, (zb + H) / 2 if not (k == 'S' and -.34 < lerp(a, b, (i + .5) / n) < .34) else (zb + 1.0) / 2), ((b - a) / n - .006, .018, (H - zb) if not (k == 'S' and -.34 < lerp(a, b, (i + .5) / n) < .34) else 1.0 - zb), shade(c, .9 + .05 * (i * 3 % 5)), ch=.003) for i in range(n)]
    with W.on_wall(w, 'N', Y1): w.box((-1.68, -.008, 1.40), (2.44, .016, 2.80), shade(c, .95), ch=0); w.box((.78, -.008, 1.40), (.64, .016, 2.80), shade(c, .95), ch=0); w.box((0, -.008, 2.68), (.92, .016, .24), shade(c, .95), ch=0); w.box((-1.2, -.008, -1.95), (3.4, .016, 3.5), shade(c, .8), ch=0); R.casing(w, -.45, .45, 0., 2.50, (.34, .25, .17, 1), y=-.018, chips=2, seed=9)
    w.box(((X0 + X1) / 2, (Y0 + Y1) / 2, H + .07), (X1 - X0, Y1 - Y0, .12), (.60, .54, .42, 1), ch=0); w.emit(); g = Shape("Landing_Window_Glass", 40); s = Shape("Landing_Window", 40)
    with W.on_wall(s, 'S', Y0), W.on_wall(g, 'S', Y0): R.sash(s, g, *neg(SW_), 0., .15, (.44, .36, .26, 1), (1, 1), (1, 1)); R.casing(s, *neg(SW_), (.44, .36, .26, 1), y=-.018, sill=.05, chips=2)
    s.emit(); g.emit(); f = Shape("Landing_Floor", 40); n = 15; q = random.Random(3); xs = -.72
    for i in range(n): y = lerp(Y0, Y1, (i + .5) / n); f.box(((xs + X1) / 2, y, -.02), (X1 - xs, .094, .034), shade((.44, .34, .24, 1), q.uniform(.84, 1.1)), ch=.003)
    f.box(((xs + X1) / 2, (Y0 + Y1) / 2, -.13), (X1 - xs, Y1 - Y0, .18), WOODD, ch=0); m = 16; rise, run = 3.42 / m, 2.12 / m * 1.0      # steep, as they are
    for i in range(1, m): x = xs - run * (i - .5); f.box((x, -.85, -rise * i - .018), (run + .03, 1.42, .034), shade((.44, .34, .24, 1), q.uniform(.9, 1.1)), ch=.005); f.box((x + run / 2, -.85, -rise * (i - .5) - .02), (.018, 1.42, rise), shade((.44, .34, .24, 1), .8), ch=0)
    f.box(((X0 + xs) / 2 - .0, -.85, WALK + .05), (2.3, 1.5, .10), (.52, .50, .46, 1), ch=0); f.emit(); r = Shape("Landing_Rail", 40); c2 = (.36, .24, .15, 1)
    r.bar((xs - .02, Y0 + .10, .88), (xs - .02 - run * 15, Y0 + .10, .88 - rise * 15), .055, .05, c2); [r.tube([(xs - .02 - run * i, Y0 + .0, .84 - rise * i), (xs - .02 - run * i, Y0 + .10, .84 - rise * i)], .010, IRN, 7) for i in (1, 7, 13)]; r.emit()
    b = Shape("Landing_Bulb", 40); b.tube([(-.1, -.85, H), (-.1, -.85, 2.44)], .006, BLACK, 6); b.lathe([(.018, 2.34), (.022, 2.36), (.022, 2.42), (0, 2.45)], BRASS, 12, 'z', (-.1, -.85, 0)); b.lathe([(0, 2.22), (.030, 2.23), (.045, 2.265), (.020, 2.34), (0, 2.35)], (.98, .92, .72, 1), 16, 'z', (-.1, -.85, 0)); b.emit()
    k = Shape("Landing_Things", 40); k.box((.80, -1.28, .15), (.36, .40, .30), (.52, .42, .28, 1), yaw=8, ch=.006); k.box((.80, -1.28, .36), (.30, .30, .12), (.44, .50, .52, 1), yaw=-6, ch=.006); k.tube([(.98, -.22, 0.02), (1.05, -.17, 1.25)], .012, (.62, .48, .30, 1), 7); [k.tube([(.975 + .012 * (i - 5), -.235, .20), (.955 + .02 * (i - 5), -.26 + .01 * (i % 3), .01)], .007, (.72, .58, .32, 1), 5) for i in range(11)]; k.emit()


def outside():
    """the street under the window, our front looking north; the laundromat is the ground floor"""
    YF = -5.14; row = [(-37.0, 8.4, 'balcony', 'brick'), (-27.6, 9.0, 'gallery', 'brick'), (-18.6, 5.0, 'shotgun', 'siding'), (-11.0, 7.4, 'cottage', 'siding'), (-1.6, 9.4, 'gallery', 'brick'), (6.8, 5.0, 'shotgun', 'siding'), (14.6, 8.4, 'balcony', 'brick'), (22.6, 5.0, 'shotgun', 'siding'), (29.6, 7.0, 'cottage', 'siding'), (38.8, 9.0, 'gallery', 'brick')]
    own = [(-37.6, 9., 'gallery', 'brick'), (-29., 5., 'shotgun', 'siding'), (-21.8, 7.4, 'cottage', 'siding'), (-11.6, 9.4, 'balcony', 'brick'), (11.4, 8.4, 'gallery', 'brick'), (19.6, 5., 'shotgun', 'siding'), (26.6, 5., 'shotgun', 'siding'), (36., 9., 'gallery', 'brick')]
    M.street(YF, -4.6, 4.6, 11.75, row, own, z=WALK - .15, seed=2, turn=(0., 0.), cars=((-4.6, 0, (.40, .14, .12, 1), 'sedan', 'X'), (3.2, 1, (.56, .55, .50, 1), 'wagon', '-X'), (-9.2, 1, (.22, .28, .36, 1), 'sedan', '-X'), (12.4, 0, (.24, .32, .28, 1), 'pickup', 'X'), (19., 1, (.60, .58, .52, 1), 'sedan', '-X')), lamps=((2.5, 0), (-7.4, 1), (21., 1), (-22., 1)), bins=((-3.2, 0), (9.8, 1)), oaks=((-15.4, -16.5, 11.0, 8.0, 2), (11.4, -16.5, 10.5, 7.5, 2), (-30., -16.6, 12., 9., 1), (27., -16.6, 11., 8., 1), (-16.5, -6.7, 11., 7.5, 1), (15.8, -6.7, 11., 7.5, 1), (32., -6.7, 11., 8., 1), (-40., -6.7, 11., 8., 1)))
    o = bpy.data.objects.get("Out_Streetlight_0")
    if o: o.name = "Street_Lamp_Head"
    g = random.Random(4); col, tr = (.58, .46, .36, 1), (.70, .66, .56, 1); H = lambda z: z - WALK; up = [(0. + k * 2.9 + (.90 if k == 0 else 0.) , H(WIN[2]), 1.20, 1.26) for k in (-1, 0, 1)]; F = O.Shape(O._house_frame(0., 5.12, WALK, '+Y')); ups = [(-u, z, w, h) for u, z, w, h in up]
    gr = [(3.0, .55, 2.6, 2.1), (-2.4, .55, 3.2, 2.1), (.35, 0., 1.0, 2.65)]; O._wall(F, -4.7, 4.7, 0, H(CEIL) + 1.1, ups + gr, 'brick', col, 2, g)
    for u, z, w, h in ups: F.box(u - w / 2 - .12, u + w / 2 + .12, 0, .12, z - .12, z - .0, tr, skip=('-v',)) if abs(u + .9) > .1 else None; F.box(u - w / 2 - .14, u + w / 2 + .14, 0, .07, z + h, z + h + .2, tr, skip=('-v',)); (F.box(u - w / 2, u + w / 2, -.25, -.20, z, z + h, (.16, .17, .18, 1)), [F.box(u - .03 + k, u + .03 + k, -.20, -.14, z, z + h, tr) for k in (-w / 2 + .03, w / 2 - .03)], F.box(u - w / 2, u + w / 2, -.20, -.14, z + h / 2 - .03, z + h / 2 + .03, tr)) if abs(u + .9) > .1 else None
    F.box(-4.8, 4.8, 0, .16, H(CEIL) + .55, H(CEIL) + .75, tr, skip=('-v',)); F.box(-4.84, 4.84, -.3, .26, H(CEIL) + 1.1, H(CEIL) + 1.22, tr); F.box(-4.7, 4.7, 0, .10, 2.80, 2.96, tr, skip=('-v',))
    for u, z, w, h in gr: [F.box(u - w / 2 + w * i / n_ - .03, u - w / 2 + w * i / n_ + .03, -.12, -.06, z, z + h, (.30, .32, .30, 1)) for n_ in (3 if w > 2 else 1,) for i in range(n_ + 1)]; F.box(u - w / 2, u + w / 2, -.12, -.06, z + h - .5, z + h - .44, (.30, .32, .30, 1)); F.box(u - w / 2, u + w / 2, -3.2, -3.1, z, z + h, (.84, .80, .66, 1)) if z else None
    F.emit("Out_Laundromat_Front"); s = Shape("Out_Laundromat_Inside", 40); s.box((0, 5.15, WALK - .16), (9.6, .22, .36), (.50, .48, .44, 1), ch=.01); s.box((0, 3.4, WALK + .02), (9.2, 3.2, .06), (.66, .62, .52, 1), ch=0); s.box((0, 3.4, WALK + 2.95), (9.2, 3.2, .06), (.80, .76, .66, 1), ch=0); [s.box((k * 4.62, 3.4, WALK + 1.5), (.06, 3.2, 3.), (.74, .72, .62, 1), ch=0) for k in (-1, 1)]; s.box((0, 1.82, WALK + 1.5), (9.2, .06, 3.), (.74, .72, .62, 1), ch=0)
    for i in range(11): x = -4.0 + .76 * i; s.box((x, 2.24, WALK + .55), (.70, .70, 1.02), (.82, .82, .78, 1), ch=.02); s.lathe([(.17, 0), (.23, 0), (.23, .03), (.17, .03)], STEEL, 20, 'y', (x, 2.60, WALK + .55), loop=True); s.lathe([(0, 0), (.17, 0), (.17, .01), (0, .02)], (.30, .36, .40, 1), 18, 'y', (x, 2.59, WALK + .55)); s.box((x, 2.60, WALK + .96), (.60, .02, .12), (.30, .44, .50, 1), ch=.003); s.box((x, 2.14, WALK + 1.60), (.70, .60, .94), (.80, .80, .76, 1), ch=.02); s.lathe([(0, 0), (.25, 0), (.25, .03), (0, .04)], (.36, .40, .42, 1), 20, 'y', (x, 2.44, WALK + 1.58))
    s.emit(); w = Shape("Out_Side_Walls", 40); w.box((-4.76, -.9, .5), (.16, 11.8, 8.4), (.50, .40, .32, 1), ch=0); w.box((4.76, -.9, .5), (.16, 11.8, 8.4), (.50, .40, .32, 1), ch=0); w.box((0, -6.85, .5), (9.6, .16, 8.4), (.48, .38, .30, 1), ch=0); w.box((0, -.9, CEIL + .95), (9.6, 12., .14), (.30, .29, .28, 1), ch=0); w.emit()
    b, t = Shape("Laundromat_Sign_Face", 40), Shape("Laundromat_Sign_Text", 60)
    with W.on_wall(b, 'S', 5.12), W.on_wall(t, 'S', 5.12): b.box((-.90, -.17, -.56), (2.56, .06, .54), (.16, .14, .16, 1), ch=.01); [b.box((-.90 + k * 1.05, -.07, -.56), (.05, .15, .30), IRN, ch=.004) for k in (-1, 1)]; e = S.neon_word(t, "LAUNDROMAT", -2.05, -.68, .24, (.95, .34, .46, 1), y=-.235, w=.62, gap=.30, r=.012)
    b.emit(); t.emit()


def main():
    clear_scene(); outside(); room(); bed(); desk(); dresser(); corners(); landing()
    out("new_orleans_room", gamma=.66)


if __name__ == "__main__": main()
