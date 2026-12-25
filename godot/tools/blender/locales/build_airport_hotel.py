"""An airport hotel at night, its lobby and its front — vol 5 prologue, draft 1 (2026-12-25).

Reads from vol5_prelude_arcana_ep07_backyard_dogs.json, its last lines:
  "EXT. AN AIRPORT HOTEL - NIGHT"
  "Clinton checks in, slinging a bag over his shoulder."
and, before that, "Further instruction awaits when I'm at the airport."
Laid out after the painting the scene shows (vol5_prelude_ep07_airport_hotel.jpg): a long front desk
on the left lit from under its top, dark panelling with one large picture, two lamps, plants in
square pots, glass doors in the far wall, a canopy on round columns with shuttle buses under it,
the airport's lights over the road and one aeroplane coming in. The rest of the lobby (the lifts,
the luggage cart, the coffee table, the chairs by the window) is what such a place needs.
Lobby x -5.6..6.4, y 0..11, 3.4 m high; its glass front faces north, the airfield beyond.
Two plans: v5p_airport_hotel (inside), v5p_airport_hotel_front (outside, from the forecourt).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_kitchen as K, deep_out as O
from _props.deep_den import *
from _props.deep_desert import noise, fbm, smooth, polar_ground
from _props.deep_suburb import sheet, slabs, ladder, ASPHALT, CONCRETE, KERB, turf
from _props.deep_car import make_deep_car
from _props.deep_plants import leaf as blade, OVAL

X0, X1, D, H = -5.6, 6.4, 11., 3.4
WALLC, PANEL, PANEL_DK, BRONZE, STONE, GLOW = (.56, .48, .36, 1), (.24, .145, .09, 1), (.17, .10, .065, 1), (.12, .10, .085, 1), (.52, .49, .44, 1), (.98, .84, .58, 1)
POT, METAL, FAB = (.13, .12, .115, 1), (.56, .54, .50, 1), (.44, .37, .28, 1)


def downlight(s, x, y, z, r=.075): s.lathe([(r * .82, 0), (r, 0), (r * 1.18, -.010), (r * 1.18, .002)], (.70, .66, .58, 1), 18, c=(x, y, z), loop=True); s.lathe([(0, .004), (r * .84, .004), (r * .84, -.002), (0, -.002)], GLOW, 18, c=(x, y, z))


def the_room():
    shell("Lobby", X0, X1, 0, D, H, WALLC, {'N': [(2.25, 7.9, 0, 3.22)], 'E': [(9.1, 3.2, 0, 3.22)], 'S': [(-3.2, 1.2, 0, 2.15), (-1.3, 1.2, 0, 2.15), (3.9, 2.2, 0, 2.5)]}, t=.25, trimc=PANEL_DK, ceil=(.62, .55, .43, 1), skirt=.12, rail=0, crown=False)
    # woven carpet: long broken threads of slate, tan and dark blue; a stone threshold at the doors
    s = Shape("Lobby_Carpet"); g = random.Random(5); s.box((.4, D / 2, -.06), (12.2, 11.1, .10), (.14, .13, .14, 1), ch=0)
    ny = 92; y = 0.
    for j in range(ny):
        w = D / ny; x = X0
        while x < X1 - .01:
            L = g.uniform(.25, 1.5); b = min(X1, x + L); k = noise(x * .8, y * .55, 3) * .7 + g.random() * .5
            c = (.36, .28, .19, 1) if k > .74 else (.20, .20, .235, 1) if k > .42 else (.145, .14, .16, 1)
            s.box(((x + b) / 2, y + w / 2, -.006 + .0012 * (g.random() - .5)), (b - x, w, .010), shade(c, g.uniform(.86, 1.14)), ch=0); x = b
        y += w
    s.emit()
    s = Shape("Lobby_Threshold"); s.box((1.0, D - .42, .004), (3.0, .80, .012), (.24, .22, .20, 1), ch=.003); [s.box((1.0, D - .75 + .11 * i, .011), (2.8, .06, .006), (.15, .14, .135, 1), ch=0) for i in range(7)]; s.emit()
    # the lowered ceiling over the desk, its step, the lamps let into both
    s = Shape("Lobby_Soffit"); C = (.60, .53, .41, 1)
    s.box(((X0 - 1.45) / 2, 4.6, 3.06), (-1.45 - X0, 9.2, .66), C, ch=0); s.box((-1.40, 4.6, 2.79), (.10, 9.2, .12), shade(C, 1.08), ch=.01); s.box((2.4, 5.5, H - .05), (6.6, 8.6, .10), shade(C, 1.05), ch=0)
    for x in (-4.6, -3.2, -2.0):
        for y in (1.2, 3.1, 5.0, 6.9, 8.6): downlight(s, x, y, 2.727)
    for x in (.2, 2.6, 5.0):
        for y in (2.1, 4.6, 7.1, 9.2): downlight(s, x, y, H - .105, .085)
    for x, y in ((1.4, 3.3), (1.4, 7.6)): s.box((x, y, H - .11), (.55, .20, .02), (.66, .60, .50, 1), ch=.004); [s.box((x - .24 + .06 * i, y, H - .125), (.03, .18, .012), (.36, .33, .28, 1), ch=0) for i in range(9)]
    s.emit()
    # the back office's wall at the desk's far end, its door ajar on the dark
    s = Shape("Office_Wall"); y = 9.2
    with s.at((0, y, 0)): holed(s, X0, -1.45, 0, 2.76, .16, WALLC, [[(-4.35, 0), (-3.45, 0), (-3.45, 2.1), (-4.35, 2.1)]])
    s.box((-1.62, y + .08, 1.38), (.36, .34, 2.76), WALLC, ch=.01); s.box((-1.62, y + .08, .06), (.40, .38, .12), PANEL_DK, ch=.006); s.box((-2.5, y - .025, 1.38), (1.35, .05, 2.76), PANEL, ch=.004)
    for z in (.92, 1.84): s.box((-2.5, y - .052, z), (1.35, .006, .012), PANEL_DK, ch=0)
    s.box((-4.45, 10.2, 1.4), (.04, 1.7, 2.8), (.12, .11, .10, 1), ch=0); s.box((-3.6, 10.94, 1.4), (3.9, .04, 2.8), (.16, .15, .13, 1), ch=0)
    s.box((-1.54, 10.12, 1.7), (.14, 1.76, 3.4), WALLC, ch=0); s.box((-1.46, 10.12, .06), (.03, 1.74, .12), PANEL_DK, ch=.004); s.box((-3.6, D - .03, 3.0), (4.0, .05, .8), WALLC, ch=0)
    for a, b in (((.4, D - .03, H - .03), (12., .07, .07)), ((X0 + .03, D / 2, H - .03), (.07, D, .07)), ((X1 - .03, D / 2, H - .03), (.07, D, .07)), ((.4, .03, H - .03), (12., .07, .07))): s.box(a, b, (.62, .55, .43, 1), ch=0)
    s.emit()
    I.make_real_door("Office_Door", -3.9, y + .08, axis='X', hinge=-1, swing=1, open_deg=52, w=.90, h=2.1, wall_t=.16, col=PANEL, trim=PANEL_DK)


def the_back_wall():
    s = Shape("Desk_Panelling"); g = random.Random(3); n = 7
    for i in range(n):
        a = 9.15 * i / n; w = 9.15 / n
        for z, h in ((.0, .92), (.92, .92), (1.84, .88)): s.box((X0 + .022, a + w / 2, z + h / 2), (.044, w - .012, h - .012), shade(PANEL, g.uniform(.88, 1.14)), ch=.004)
    s.box((X0 + .006, 4.58, 1.36), (.010, 9.15, 2.72), PANEL_DK, ch=0)
    for y in (.7, 8.35): s.box((X0 + .05, y, 1.36), (.10, .10, 2.72), PANEL_DK, ch=.006)
    s.emit()
    s = Shape("Desk_Picture")                                       # one large painting: a low sun in mist over still water
    with s.at((X0 + .046, 4.35, 1.72), yaw=90):
        w, h = 2.9, 1.55
        for e in (-1, 1): s.box((0, -.022, e * (h / 2 + .02)), (w + .10, .044, .05), PANEL_DK, ch=.006); s.box((e * (w / 2 + .02), -.022, 0), (.05, .044, h), PANEL_DK, ch=.006)
        nx, nz = 84, 46; s.box((0, -.008, 0), (w, .014, h), (.30, .26, .20, 1), ch=0)
        for i in range(nx):
            for j in range(nz):
                u, v = (i + .5) / nx - .5, (j + .5) / nz - .5; q = fbm(u * 5 + 3, v * 9, 4) + .3 * fbm(u * 14, v * 20, 7); d = math.exp(-((u * w - .35) ** 2 + ((v - .2) * h) ** 2) * 2.2); br = .5 + .5 * noise(u * 9, v * 46, 2)
                shore = -.17 + .05 * noise(u * 6, 2., 8) + .02 * noise(u * 26, 5., 3)
                c = (.40 + .34 * d + .22 * (q - .5) + .05 * br, .32 + .30 * d + .20 * (q - .5) + .04 * br, .21 + .18 * d + .13 * (q - .5)) if v > shore else (.13 + .10 * q + .30 * d + .08 * br, .15 + .10 * q + .24 * d + .06 * br, .19 + .09 * q + .14 * d + .04 * br)
                if shore < v < shore + .07 * noise(u * 8 + 4, 1., 6) + .015: c = (.15 + .05 * br, .12 + .04 * br, .10)
                x0, x1, z0, z1 = w * (i / nx - .5), w * ((i + 1) / nx - .5), h * (j / nz - .5), h * ((j + 1) / nz - .5)
                s.add([(x0, -.019, z0), (x1, -.019, z0), (x1, -.019, z1), (x0, -.019, z1)], [[0, 1, 2, 3]], tuple(min(1, max(.02, e)) for e in c) + (1,))
    s.emit()


def the_desk():
    s = Shape("Desk"); xf, ya, yb = -1.95, .9, 8.3; g = random.Random(7)
    s.box((xf - .26, (ya + yb) / 2, .54), (.48, yb - ya, 1.02), PANEL_DK, ch=0)
    n = 5
    for i in range(n):
        a = ya + (yb - ya) * i / n; w = (yb - ya) / n
        for j in range(3): s.box((xf + .012, a + w / 2, .13 + .275 * (j + .5)), (.030, w - .010, .265), shade(PANEL, g.uniform(.90, 1.16)), ch=.004)
    s.box((xf - .03, (ya + yb) / 2, .055), (.02, yb - ya, .10), (.86, .66, .40, 1), ch=0)                      # the glow along its foot and under the top
    s.box((xf + .022, (ya + yb) / 2, .985), (.012, yb - ya - .1, .05), GLOW, ch=0)
    s.box((xf - .20, (ya + yb) / 2, 1.065), (.78, yb - ya + .08, .07), STONE, ch=.008)
    for i in range(170): s.box((g.uniform(xf - .56, xf + .17), g.uniform(ya, yb), 1.1002), (.012, .014, .0012), shade(STONE, g.choice((.55, .7, 1.35))), yaw=g.uniform(0, 90), ch=0)
    for y in (ya + .02, yb + .14): s.box((xf - .16, y, .57), (.58, .20, 1.14), shade(PANEL, 1.25), ch=.010); s.box((xf - .16, y, .06), (.62, .24, .12), PANEL_DK, ch=.006)
    s.box((xf - .86, (ya + yb) / 2, .74), (.74, yb - ya, .035), (.38, .27, .17, 1), ch=.005)                      # the clerks' side: a lower top, drawers, wires
    for i in range(6): y = ya + .7 + 1.18 * i; s.box((xf - .80, y, .37), (.60, .46, .70), PANEL, ch=.004); [s.box((xf - 1.108, y, .14 + .22 * k), (.018, .43, .205), shade(PANEL, 1.12), ch=.004) for k in range(3)]; [s.rod((xf - 1.13, y - .06, .16 + .22 * k), (xf - 1.13, y + .06, .16 + .22 * k), .006, METAL, 6) for k in range(3)]
    s.emit()
    s = Shape("Desk_Screens")
    for y in (4.75, 6.95):
        with s.at((xf - .50, y, .757), yaw=-90):                  # a flat screen turned to the clerk, its back to the hall
            s.box((0, 0, .012), (.26, .20, .022), BLACK, ch=.006); s.box((0, .03, .16), (.07, .03, .30), BLACK, ch=.006)
            with s.at((0, 0, .47), roll=-14): s.box((0, 0, 0), (.52, .045, .34), (.10, .10, .105, 1), ch=.012); s.box((0, -.024, 0), (.48, .004, .29), (.34, .46, .56, 1), ch=0); s.box((0, .026, 0), (.30, .02, .20), (.13, .13, .135, 1), ch=.008)
        with s.at((xf - .90, y, .757), yaw=-90): keyboard(s, .42, .14, (.14, .14, .145, 1))
        s.lump((xf - .90, y - .30, .772), .032, (.12, .12, .12, 1), k=.5, noise=0, n=12, m=6); s.box((xf - .72, y + .52, .79), (.20, .17, .06), (.14, .14, .145, 1), ch=.008); s.tube([(xf - .72, y + .45, .83), (xf - .72, y + .47, .865), (xf - .72, y + .57, .865), (xf - .72, y + .59, .83)], .018, (.10, .10, .10, 1), 8)
    s.emit()
    for i, y in enumerate((4.7, 6.85)):
        s = Shape(f"Desk_Chair_{i}")
        with s.at((xf - 1.62, y, 0), yaw=70 + 34 * i):
            for k in range(5): a = k * 1.2566; s.tube([(0, 0, .11), (.16 * math.cos(a), .16 * math.sin(a), .09), (.29 * math.cos(a), .29 * math.sin(a), .065)], [.026, .022, .016], BLACK, 6); s.lathe([(0, -.012), (.03, -.012), (.03, .012), (0, .012)], BLACK, 10, 'x', (.29 * math.cos(a), .29 * math.sin(a), .03))
            s.rod((0, 0, .08), (0, 0, .46), .024, METAL, 10); cushion(s, (0, 0, .50), (.50, .48, .09), (.15, .15, .16, 1), seed=i, r=.10, crown=.02)
            s.tube([(0, .20, .46), (0, .29, .55), (0, .28, .78)], .018, BLACK, 6)
            with s.at((0, .24, .92), roll=80): cushion(s, (0, 0, 0), (.44, .50, .07), (.15, .15, .16, 1), seed=i + 4, r=.10, crown=.02)
        s.emit()
    s = Shape("Desk_Lamps"); T = 1.1
    for y in (1.75, 8.0): lamp(s, xf - .36, y, T, .66 if y < 4 else .56, METAL, (.94, .86, .68, 1), .20 if y < 4 else .16, 'stick')
    s.emit()
    s = Shape("Desk_Things")                                         # cards in their stands, a pen on its chain, a bell, a bowl of apples, key cards
    for y, a in ((7.38, -80), (7.60, -96)):
        with s.at((xf - .18, y, T), yaw=a): s.box((0, .02, .10), (.15, .006, .20), (.80, .76, .66, 1), roll=-14, ch=0); s.box((0, .02, .012), (.16, .08, .024), PANEL_DK, ch=.003)
    s.lathe([(0, 0), (.045, 0), (.045, .012), (.036, .016), (.034, .035), (.018, .052), (.006, .055), (.006, .066), (.009, .07), (0, .074)], (.70, .58, .30, 1), 20, c=(xf - .02, 6.1, T))
    s.lathe([(0, .012), (.10, .016), (.15, .06), (.158, .06), (.108, .004), (.05, 0), (0, 0)], (.20, .19, .18, 1), 26, c=(xf - .10, 5.35, T)); [s.lump((xf - .10 + .055 * math.cos(i * 1.26), 5.35 + .055 * math.sin(i * 1.26), T + .055), .036, (.42, .50, .20, 1), k=.9, noise=.06, seed=i, n=12, m=8) for i in range(5)]; s.lump((xf - .10, 5.35, T + .10), .036, (.46, .52, .22, 1), k=.9, noise=.06, n=12, m=8)
    s.box((xf - .06, 3.9, T + .010), (.23, .31, .02), (.16, .11, .08, 1), yaw=4, ch=.004); s.box((xf - .06, 3.9, T + .021), (.20, .28, .004), (.82, .79, .70, 1), yaw=4, ch=0); s.rod((xf - .10, 3.74, T + .03), (xf + .0, 3.86, T + .03), .005, BLACK, 6)
    for i in range(4): s.box((xf - .30 + .004 * i, 4.30, T + .004 + .003 * i), (.054, .086, .002), ((.80, .76, .66, 1), (.24, .32, .40, 1))[i % 2], yaw=8 * i - 10, ch=0)
    s.emit()


def planter(name, x, y, h=.62, w=.40, plant='palm', seed=1, z=0., leaf=(.20, .34, .13, 1)):
    s = Shape(name + "_Pot"); a, b = w * .36, w * .50
    s.loft([[(x + i * r, y + j * r, z + q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, q in ((a, 0), (b, h), (b - .025, h), (b - .03, h - .06))], POT); s.box((x, y, z + h - .05), (2 * b - .06, 2 * b - .06, .02), (.12, .08, .05, 1), ch=0); s.emit()
    if plant == 'palm':
        s = Shape(name + "_Leaves"); g = random.Random(seed)
        for i in range(15):                                          # canes with fans of narrow leaves
            a_, r, H_ = i * 2.4, g.uniform(.02, .12), g.uniform(.55, 1.35); q = g.uniform(.10, .34); P = [(x + r * math.cos(a_), y + r * math.sin(a_), z + h - .06), (x + (r + q * .35) * math.cos(a_), y + (r + q * .35) * math.sin(a_), z + h + H_ * .6), (x + (r + q) * math.cos(a_), y + (r + q) * math.sin(a_), z + h + H_)]
            s.tube(P, [.010, .008, .004], (.24, .28, .12, 1), 5)
            for k in range(11):
                t = .35 + .65 * k / 10; p = [P[1][j] + (P[2][j] - P[1][j]) * (2 * t - 1) if t > .5 else P[0][j] + (P[1][j] - P[0][j]) * 2 * t for j in range(3)]
                b_ = a_ + (k % 2 * 2 - 1) * g.uniform(.5, 1.5); L = g.uniform(.20, .34)
                blade(s, p, b_, L, .028, shade(leaf, g.uniform(.75, 1.35)), .45, 1.5, .2, OVAL)
        s.emit()
    else: K.plant(name + "_Leaves", x, y, z + h - .06, h=.52, r=.36, n=52, leaf_l=.24, leaf_w=.085, col=leaf, seed=seed, trail=.1)


def armchair(nm, x, y, a, col=FAB, seed=0, z=0.):
    s = Shape(nm)
    with s.at((x, y, z), yaw=a):
        for i in (-1, 1):
            for j in (-1, 1): s.box((i * .31, j * .30, .06), (.045, .045, .12), PANEL_DK, ch=.004)
            s.box((i * .335, -.01, .36), (.11, .76, .50), shade(col, .96), ch=.030)
        s.box((0, .32, .46), (.78, .14, .68), shade(col, .94), ch=.035); s.box((0, -.03, .20), (.60, .68, .18), shade(col, .85), ch=.015)
        cushion(s, (0, -.06, .37), (.56, .62, .16), col, seed=seed, r=.05, crown=.025)
        with s.at((0, .19, .62), roll=76): cushion(s, (0, 0, 0), (.55, .40, .13), col, seed=seed + 1, r=.05, crown=.03)
    s.emit()


def the_sitting_end():
    armchair("Lobby_Chair_A", 4.35, 7.55, 28, seed=1); armchair("Lobby_Chair_B", 5.55, 6.15, -64, seed=3); armchair("Lobby_Chair_C", 3.25, 5.55, 112, (.24, .25, .29, 1), seed=5)
    s = Shape("Lobby_Side_Table"); x, y = 5.55, 7.35
    s.box((x, y, .56), (.62, .62, .04), PANEL_DK, ch=.006); s.box((x, y, .28), (.54, .54, .52), PANEL, ch=.006); s.box((x - .275, y, .30), (.01, .46, .22), shade(PANEL, 1.2), ch=.003); s.box((x, y, .02), (.48, .48, .04), BLACK, ch=0)
    lamp(s, x, y, .58, .60, (.30, .27, .23, 1), (.94, .86, .68, 1), .18, 'jug'); s.box((x - .18, y - .18, .585), (.21, .28, .012), (.34, .38, .42, 1), yaw=12, ch=0); s.emit()
    s = Shape("Lobby_Coffee_Table"); x, y = 4.35, 6.25
    s.lathe([(0, .40), (.46, .40), (.48, .41), (.48, .43), (0, .43)], (.30, .20, .13, 1), 40, c=(x, y, 0)); s.lathe([(.16, 0), (.18, .01), (.10, .06), (.08, .36), (.14, .40)], BLACK, 20, c=(x, y, 0)); s.lathe([(0, 0), (.18, 0), (0, .001)], BLACK, 20, c=(x, y, .001))
    for i, (a, c) in enumerate(((14, (.50, .24, .16, 1)), (-20, (.30, .38, .44, 1)), (40, (.62, .56, .44, 1)))): s.box((x - .12 + .02 * i, y + .08, .434 + .007 * i), (.21, .28, .006), c, yaw=a, ch=0)
    mug(s, x + .2, y - .14, .43, (.80, .77, .70, 1), yaw=40); s.emit()
    s = Shape("Lobby_Rug")
    with s.at((4.4, 6.5, .002)): s.box((0, 0, .008), (3.1, 3.3, .016), (.22, .16, .12, 1), ch=.004); s.box((0, 0, .0165), (2.9, 3.1, .003), (.30, .23, .17, 1), ch=0); [s.box((0, -1.4 + .20 * i, .0185), (2.8, .03, .002), (.42, .34, .24, 1), ch=0) for i in range(15)]
    s.emit()
    planter("Plant_Door_W", -1.05, 10.35, .66, .46, 'palm', 3); planter("Plant_Corner", 5.75, 10.35, .66, .48, 'palm', 5); planter("Plant_By_Chair", 3.35, 8.55, .55, .40, 'leafy', 2); planter("Plant_Front", 5.75, 3.6, .80, .52, 'leafy', 6)
    planter("Plant_Desk", -2.30, 2.45, .22, .34, 'leafy', 8, z=1.10)
    s = Shape("Lobby_Bin"); s.lathe([(0, 0), (.15, 0), (.15, .92), (.155, .93), (.155, .97), (.12, .98), (.10, .94), (0, .94)], BRONZE, 26, c=(2.72, 10.45, 0)); s.emit()
    # along the east wall: a coffee table with its urns; two pictures
    s = Shape("Coffee_Station"); x = X1 - .30; y = 4.95
    s.box((x, y - 1.15 + 0, .44), (.52, 1.9, .84), PANEL, ch=.006); s.box((x - .01, y - 1.15, .88), (.58, 1.98, .045), STONE, ch=.006)
    for i in range(3): s.box((x - .268, y - 1.78 + .63 * i, .45), (.018, .60, .74), shade(PANEL, 1.15), ch=.005); s.rod((x - .295, y - 1.55 + .63 * i, .56), (x - .295, y - 1.55 + .63 * i, .72), .007, METAL, 6)
    for i in range(2):
        c = (x + .06, y - 1.72 + .38 * i, .905); s.lathe([(0, 0), (.10, 0), (.10, .03), (.085, .035), (.092, .06), (.092, .28), (.08, .32), (.03, .34), (.03, .37), (0, .375)], METAL, 24, c=c); s.tube([(c[0] - .09, c[1], c[2] + .09), (c[0] - .14, c[1], c[2] + .09), (c[0] - .14, c[1], c[2] + .06)], .010, BLACK, 6)
    for i in range(3): s.lathe([(0, 0), (.032, 0), (.042, .10), (.042, .30 - .05 * i), (.038, .30 - .05 * i), (0, .29 - .05 * i)], (.80, .76, .66, 1), 14, c=(x - .06, y - .86 + .11 * i, .905))
    s.box((x + .02, y - .42, .935), (.30, .22, .06), (.18, .12, .08, 1), ch=.004); [s.box((x - .06 + .055 * i, y - .42, .97), (.045, .17, .02), ((.66, .30, .20, 1), (.80, .76, .66, 1), (.36, .42, .30, 1), (.70, .56, .30, 1))[i], ch=.003) for i in range(4)]; s.emit()
    I.make_framed("Lobby_Picture_A", (X1, 3.8, 1.75), '-X', 1.3, .95, bar=.03, deep=.03, mat=.09, picture='abstract', col=PANEL_DK, seed=4); I.make_framed("Lobby_Picture_B", (X1, 1.5, 1.7), '-X', .8, 1.05, bar=.03, deep=.03, mat=.09, picture='leaves', col=PANEL_DK, seed=9)


def the_lift_end():
    s = Shape("Lifts")
    with on_wall(s, 'S', 0):
        for u in (3.2, 1.3):
            for k in (-1, 1): s.box((u + k * .30, .10, 1.075), (.592, .04, 2.14), shade(METAL, 1.05 if k > 0 else .97), ch=.003); s.box((u + k * .66, .03, 1.10), (.12, .24, 2.2), shade(METAL, .75), ch=.006)
            s.box((u, .03, 2.21), (1.44, .24, .13), shade(METAL, .75), ch=.006); s.box((u, -.095, 2.21), (.24, .012, .07), (.10, .10, .10, 1), ch=.002); s.prism([(-.02, 0), (.02, 0), (0, .03)], .006, GLOW, 'y', (u - .05, -.103, 2.195)); s.box((u, .02, .005), (1.2, .26, .012), shade(METAL, .6), ch=0)
        s.box((2.25, -.012, 1.12), (.11, .024, .24), METAL, ch=.004)
        for z in (1.07, 1.17): s.lathe([(0, -.034), (.020, -.032), (.022, -.024), (.022, -.02)], GLOW if z > 1.1 else (.70, .66, .58, 1), 14, 'y', (2.25, 0, z))
    s.emit()
    # the way to the rooms: a passage with doors, its own lamps
    s = Shape("Passage"); W = (.50, .42, .31, 1); a, b = 2.8, 5.0
    for x in (a - .06, b + .06): s.box((x, -4.0, 1.3), (.12, 7.6, 2.6), W, ch=0)
    s.box((3.9, -7.85, 1.3), (2.4, .12, 2.6), W, ch=0); s.box((3.9, -4.0, 2.62), (2.4, 7.8, .08), (.60, .53, .41, 1), ch=0); s.box((3.9, -4.0, -.03), (2.4, 7.8, .06), (.19, .17, .17, 1), ch=0)
    for i in range(16): s.box((3.9, -.4 - .48 * i, .002), (2.14, .16, .004), (.32, .25, .17, 1), ch=0)
    for x, k in ((a, 1), (b, -1)):
        s.box((x + k * .012, -4.0, .06), (.02, 7.6, .12), PANEL_DK, ch=0)
        for y in (-1.7, -4.1, -6.5) if k > 0 else (-2.6, -5.0, -7.0): s.box((x + k * .012, y, 1.05), (.024, .92, 2.1), PANEL_DK, ch=.004); s.box((x + k * .028, y, 1.03), (.02, .80, 2.0), PANEL, ch=.006); s.rod((x + k * .055, y + .30, 1.0), (x + k * .055, y + .18, 1.0), .010, METAL, 7); s.box((x + k * .02, y + .56, 1.5), (.016, .12, .09), METAL, ch=.003)
    for y in (-1.6, -4.0, -6.4): downlight(s, 3.9, y, 2.578)
    s.box((3.9, -7.78, 1.5), (.9, .02, .66), (.62, .56, .44, 1), ch=0); s.box((3.9, -7.77, 1.5), (.7, .012, .46), (.30, .36, .38, 1), ch=0); s.emit()
    s = Shape("Passage_Casing")
    with on_wall(s, 'S', 0):
        for k in (-1, 1): s.box((-3.9 + k * 1.145, .10, 1.25), (.12, .33, 2.5), PANEL_DK, ch=.008)
        s.box((-3.9, .10, 2.535), (2.41, .33, .12), PANEL_DK, ch=.008)
    s.emit()
    s = Shape("Luggage_Cart"); B = (.66, .52, .26, 1)                 # the birdcage kind
    with s.at((.75, .95, 0), yaw=8):
        s.box((0, 0, .17), (1.10, .60, .05), B, ch=.010); s.box((0, 0, .20), (1.04, .54, .02), (.40, .13, .10, 1), ch=.004)
        for x in (-1, 1):
            for y in (-1, 1): s.lathe([(0, -.02), (.075, -.02), (.08, 0), (.075, .02), (0, .02)], RUB, 16, 'y', (x * .42, y * .24, .08)); s.rod((x * .42, y * .24, .08), (x * .42, y * .24, .16), .014, METAL, 7); s.tube([(x * .50, y * .25, .18), (x * .50, y * .25, 1.30), (x * .42, y * .21, 1.58), (x * .20, y * .10, 1.74), (0, 0, 1.78)], .015, B, 8)
        s.rod((-.42, .0, 1.62), (.42, 0, 1.62), .012, B, 8); s.lump((0, 0, 1.80), .03, B, noise=0, n=12, m=8)
        s.box((-.18, .02, .46), (.46, .30, .50), (.17, .19, .23, 1), ch=.03); s.tube([(-.28, .02, .71), (-.28, .02, .76), (-.08, .02, .76), (-.08, .02, .71)], .010, BLACK, 6); s.box((.26, .0, .34), (.36, .26, .26), (.30, .18, .10, 1), yaw=9, ch=.03)
    s.emit()


RUB = (.09, .09, .09, 1)


def the_glass_front():
    s = Shape("Glass_Front_Frame"); y = D + .12; b, d = .075, .15
    for x in (-1.66, -.36, 2.36, 4.45, 6.16): s.box((x, y, 1.61), (b, d, 3.22), BRONZE, ch=.006)
    s.box((2.25, y, 3.18), (7.9, d, b), BRONZE, ch=.006); s.box((2.25, y, 2.36), (7.9, d, b), BRONZE, ch=.006)
    for a, c in ((-1.66, -.36), (2.36, 4.45), (4.45, 6.16)): s.box(((a + c) / 2, y, .06), (c - a, d, .12), BRONZE, ch=.006)
    x = X1 + .12
    for q in (7.54, 9.1, 10.66): s.box((x, q, 1.61), (d, b, 3.22), BRONZE, ch=.006)
    for z, h in ((3.18, b), (2.36, b), (.06, .12)): s.box((x, 9.1, z), (d, 3.2, h), BRONZE, ch=.006)
    s.box((1.0, y - .10, 2.46), (.42, .10, .10), BLACK, ch=.01); s.emit()
    s = Shape("Glass_Doors")                                            # two sliding leaves, shut
    for k in (-1, 1):
        c = 1.0 + k * .665
        for e in (-1, 1): s.box((c + e * .615, y - .03, 1.165), (.085, .05, 2.31), shade(BRONZE, 1.25), ch=.005)
        for z, h in ((.09, .16), (1.05, .09), (2.27, .10)): s.box((c, y - .03, z), (1.15, .05, h), shade(BRONZE, 1.25), ch=.005)
        s.tube([(1.0 + k * .13, y - .055, .85), (1.0 + k * .13, y - .10, .86), (1.0 + k * .13, y - .10, 1.24), (1.0 + k * .13, y - .055, 1.25)], .012, METAL, 7)
    s.emit()


# ---------------------------------------------------------------- outside
ROW = [(-4.7, 14.1), (-4.7, 20.6), (3.9, 14.1), (3.9, 20.6)]


def bus(nm, x, y, yaw, L=7.6, band=(.16, .24, .34, 1), lit=True, z=-.15):
    """a shuttle: a rounded white body, a long band of dark windows, a folding door, two wheels a side"""
    s = Shape(nm); W, H_ = 1.12, 2.85; C = (.74, .74, .72, 1); G_ = (.10, .12, .14, 1)
    with s.at((x, y, z), yaw=yaw):
        def ring(u, k, a=1.): return [(u, W * q * k, .34 + (H_ - .34) * v * a) for q, v in ((-.92, 0), (-1, .06), (-1, .60), (-.97, .86), (-.86, .97), (-.6, 1), (.6, 1), (.86, .97), (.97, .86), (1, .60), (1, .06), (.92, 0))]
        R = [ring(-L / 2, .92, .96), ring(-L / 2 + .10, .985, .99), ring(-L / 2 + .35, 1), ring(L / 2 - .9, 1), ring(L / 2 - .35, .985, .97), ring(L / 2 - .08, .95, .82), ring(L / 2, .90, .42)]
        s.loft(R, C)
        for k in (-1, 1):
            s.box((-.25, k * (W + .004), 1.62), (L - 2.1, .02, .92), G_, ch=.03)
            for i in range(6): s.box((-L / 2 + .95 + (L - 2.2) * i / 5, k * (W + .012), 1.62), (.05, .02, .94), (.16, .17, .18, 1), ch=.003)
            if lit: [s.box((-L / 2 + 1.0 + (L - 2.2) * (i + .5) / 5, k * (W + .0155), 1.72), ((L - 2.2) / 5 - .16, .003, .5), (.50, .44, .32, 1) if i % 2 else (.40, .36, .28, 1), ch=0) for i in range(5)]
            s.box((0, k * (W + .006), .98), (L - 1.2, .014, .16), band, ch=.003); s.box((0, k * (W + .006), .48), (L - .9, .014, .10), (.30, .30, .31, 1), ch=.003)
            for u in (-L / 2 + 1.35, L / 2 - 1.55): s.lathe([(0, 0), (.50, 0), (.50, .02), (0, .02)] if k > 0 else [(0, 0), (.50, 0), (.50, -.02), (0, -.02)], (.05, .05, .05, 1), 26, 'y', (u, k * (W - .014), .46)); s.wheel((u, k * (W - .085), .42), .42, .24, hub=(.52, .52, .52, 1), out=k)
            s.lathe([(0, 0), (.09, .0), (.09, .03), (0, .05)], (.96, .92, .78, 1), 14, 'x', (L / 2 - .05, k * .78, .78)); s.box((-L / 2 + .02, k * .80, .95), (.05, .10, .30), (.70, .12, .08, 1), ch=.008); s.tube([(L / 2 - .42, k * (W - .02), 2.2), (L / 2 - .1, k * (W + .22), 2.15), (L / 2 - .1, k * (W + .22), 1.95)], .018, BLACK, 6); s.box((L / 2 - .08, k * (W + .22), 1.80), (.06, .18, .34), BLACK, ch=.02)
        s.box((L / 2 - .045, 0, 1.84), (.10, 1.90, 1.02), G_, ch=.03); s.box((L / 2 + .008, 0, 1.84), (.012, .035, .98), (.05, .05, .05, 1), ch=0)
        for k in (-.5, .4): s.rod((L / 2 + .014, k, 1.36), (L / 2 + .014, k + .42, 1.72), .008, BLACK, 5)
        s.box((L / 2 - .10, 0, 2.62), (.30, 1.20, .20), (.12, .12, .12, 1), ch=.02); s.box((L / 2 + .02, 0, .48), (.16, 2.12, .26), (.20, .20, .21, 1), ch=.04); s.box((L / 2 + .012, 0, .98), (.03, 1.0, .22), (.10, .10, .10, 1), ch=.01)
        for i in range(4): s.box((L / 2 + .03, 0, .91 + .05 * i), (.012, .96, .014), METAL, ch=0)
        s.box((-L / 2 - .02, 0, .48), (.16, 2.12, .26), (.20, .20, .21, 1), ch=.04); s.box((-L / 2 - .008, 0, 1.85), (.03, 1.5, .72), G_, ch=.02); s.box((-L / 2 - .008, 0, .98), (.03, 1.4, .40), shade(C, .82), ch=.01)
        s.box((L / 2 - 1.02, -W - .010, 1.36), (.86, .03, 1.98), (.13, .14, .15, 1), ch=.01); s.box((L / 2 - 1.02, -W - .028, 1.36), (.04, .02, 1.94), C, ch=0)
        s.box((0, 0, H_ + .06), (1.6, 1.0, .14), shade(C, .9), ch=.03); s.box((0, 0, .32), (L - .5, 2.0, .16), (.08, .08, .08, 1), ch=0)
    s.emit()


def forecourt():
    s = Shape("Forecourt_Paving"); g = random.Random(3)
    for i in range(18):
        for j in range(3): s.box((-10.6 + 1.2 * i, 12.05 + 1.2 * j, -.08), (1.185, 1.185, .12), shade((.44, .41, .37, 1), g.uniform(.88, 1.1)), ch=.004)
    s.box((-.4, 13.25, -.17), (21.8, 3.7, .10), (.2, .19, .18, 1), ch=0)
    s.box((0, 14.97, -.12), (124, .20, .22), KERB, ch=.03); s.emit()
    s = Shape("Forecourt_Drive", 60); sheet(s, ladder(-70, 74, 3., 9.), [15.05, 16.5, 18, 20, 21.7], lambda x, y: -.16, lambda x, y: shade(ASPHALT, .72 + .3 * noise(x * .4, y * .6, 3) + (.12 if 21.0 > y > 15.6 and abs(x) < 6 else 0)))
    sheet(s, ladder(-120, 120, 6., 14.), [24.2, 27, 30, 33.4, 37, 40], lambda x, y: -.16, lambda x, y: shade(ASPHALT, .74 + .3 * noise(x * .3, y * .5, 5)))
    for a, b in ((-31, -23), (27, 35), (-80, -70), (74, 84)): sheet(s, [a, (a + b) / 2, b], [21.7, 23, 24.2] if abs(a) < 50 else [15.05, 18, 21, 24.2], lambda x, y: -.16, lambda x, y: shade(ASPHALT, .74 + .3 * noise(x * .3, y * .5, 5)))
    for i in range(24): s.box((-92 + 8. * i, 33.5, -.155), (3., .12, .012), (.62, .58, .46, 1), ch=0)
    for i in range(12): s.box((13.2 + 2.7 * i, 26.7, -.155), (.10, 5.0, .012), (.56, .54, .50, 1), ch=0)
    s.emit()
    s = Shape("Forecourt_Island", 60)
    for a, b in ((-70, -31), (-23, 27), (35, 74)):                    # two ways out through the island to the road
        sheet(s, ladder(a + .2, b - .2, 2.5, 9.), [21.9, 22.4, 23.4, 24.0], lambda x, y: -.02 + .05 * noise(x, y, 4), lambda x, y: turf(x, y, 5, (.15, .23, .10, 1)))
        for y in (21.8, 24.1): s.box(((a + b) / 2, y, -.10), (b - a, .20, .20), KERB, ch=.03)
        for x in (a + .1, b - .1): s.box((x, 22.95, -.10), (.20, 2.1, .20), KERB, ch=.03)
    sheet(s, ladder(-120, 120, 6., 14.), [40.2, 43, 46, 50], lambda x, y: -.05, lambda x, y: turf(x, y, 6, (.13, .20, .09, 1))); s.box((0, 40.1, -.10), (240, .20, .2), KERB, ch=.02); s.emit()
    s = Shape("Canopy"); C = (.62, .60, .55, 1)
    s.box((-.4, 17.3, 3.62), (12.6, 11.4, .34), C, ch=.02); s.box((-.4, 17.3, 3.42), (12.3, 11.1, .06), (.60, .55, .45, 1), ch=0); s.box((-.4, 17.3, 3.82), (12.9, 11.7, .10), (.34, .33, .31, 1), ch=.01)
    for i in range(4): s.box((-4.7 + 2.87 * i, 17.3, 3.385), (.05, 10.9, .02), (.40, .37, .30, 1), ch=0)
    for x in (-5.4, -2.6, .4, 3.2, 5.2):
        for y in (12.8, 15.8, 18.8, 21.8): downlight(s, x, y, 3.385, .10)
    for x, y in ROW: s.lathe([(.36, -.16), (.36, .16), (.30, .18), (.27, .22), (.27, 3.34), (.34, 3.39)], (.66, .64, .59, 1), 30, c=(x, y, 0))
    s.emit()
    s = Shape("Bollards")
    for x in (-2.4, -1.0, 3.0, 5.6, 7.2): s.lathe([(0, .82), (.06, .82), (.085, .78), (.085, .62), (.075, .61), (.075, .56), (.085, .55), (.085, -.02)], [METAL, METAL, METAL, METAL, GLOW, METAL, METAL], 18, c=(x, 14.45, 0))
    s.emit()
    bus("Shuttle_Near", -5.0, 18.4, 0); bus("Shuttle_Far", -9.5, 27.0, 180, band=(.30, .30, .31, 1), lit=False)
    for i, (x, k, c) in enumerate(((14.55, 'sedan', (.30, .32, .36, 1)), (17.25, 'suv', (.52, .52, .50, 1)), (22.65, 'sedan', (.32, .12, .10, 1)), (28.05, 'pickup', (.18, .22, .26, 1)), (33.4, 'sedan', (.56, .54, .48, 1)))): make_deep_car(f"Parked_Car_{i}", x, 26.9, {'sedan': 4.6, 'suv': 4.5, 'pickup': 5.6}[k], c, kind=k, along='Y', z0=-.15)
    for i, (x, y) in enumerate(((-14.5, 12.2), (-12.8, 12.6), (12.4, 12.2), (14.2, 12.6), (16.0, 12.1), (-16.4, 12.4), (18, 12.5))): O.make_shrub(f"Bed_Shrub_{i}", x, y, .62, .95, z0=-.05, seed=i, detail=1)
    s = Shape("Terrace_Bench"); s.box((8.7, 6.35, .42), (1.5, .44, .06), PANEL, ch=.01); [s.box((8.7 + e, 6.35, .20), (.08, .38, .40), BLACK, ch=.01) for e in (-.6, .6)]; s.emit(); planter("Terrace_Plant_A", 7.5, 6.3, .7, .5, 'leafy', 11); planter("Terrace_Plant_B", 10.1, 6.3, .7, .5, 'leafy', 12)
    s = Shape("Beds"); [s.box((x, 12.4, -.06), (9.5, 1.9, .12), (.16, .11, .08, 1), ch=.01) for x in (-15.6, 15.0)]; sheet(s, ladder(-60, -11, 6, 8), [11.3, 13, 14.9], lambda x, y: -.08, lambda x, y: turf(x, y, 7, (.14, .22, .09, 1))); sheet(s, ladder(10.4, 60, 6, 8), [11.3, 13, 14.9], lambda x, y: -.08, lambda x, y: turf(x, y, 8, (.14, .22, .09, 1))); s.emit()
    for i, (x, y, h) in enumerate(((-20, 22.9, 6.5), (-34, 22.9, 7), (12, 22.9, 6.2), (24, 22.9, 6.6), (40, 22.9, 7))): O.make_red_oak(f"Forecourt_Tree_{i}", x, y, h, z0=-.03, seed=i + 3, detail=1 if abs(x) < 30 else .5)
    for i, (x, y, a) in enumerate(((-17, 22.95, 90.), (9, 22.95, 90.), (37, 22.95, 90.), (-52, 22.95, 90.))): O.make_street_lamp(f"Lot_Lamp_{i}", x, y, a, h=7., z0=-.05, on=True)


def tower_front():
    """the hotel over the lobby: seven storeys of rooms, a few with a lamp on, a lit edge along the roof"""
    s = Shape("Hotel_Front"); C = (.40, .36, .31, 1); g = random.Random(11); y = D + .26
    for a, b, y in ((-25, X0 - .25, D + .26), (X1 + .25, 25, 5.6)):
        s.box(((a + b) / 2, (y - 1.2) / 2 - .6, 1.7), (b - a, y + 1.2, 3.44), (.30, .27, .23, 1), ch=0)
        n = int((b - a) / 3.3)
        for i in range(n):
            x = a + (b - a) * (i + .5) / n; s.box((x, y + .02, 1.55), (1.9, .10, 2.2), BRONZE, ch=.01); s.box((x, y + .07, 1.55), (1.7, .02, 2.0), g.choice(((.62, .48, .28, 1), (.10, .11, .13, 1), (.12, .13, .16, 1))), ch=0); s.box((x, y + .085, 1.55), (.05, .02, 2.0), BRONZE, ch=0)
    y = D + .26
    for x in (6.62, -5.82): s.box((x, D + .10, 1.70), (.44, .42, 3.42), (.44, .41, .36, 1), ch=.02)
    for x in (11.2, 16.0, 20.8): s.box((x, D - .1, 1.70), (.55, .55, 3.42), (.44, .41, .36, 1), ch=.03); s.box((x, D - .1, .12), (.68, .68, .28), (.36, .34, .30, 1), ch=.02)
    s.box((15.8, 8.4, -.06), (18.3, 5.6, .12), (.36, .34, .30, 1), ch=0); s.box((15.8, 8.4, 3.44), (18.3, 5.4, .06), (.58, .52, .42, 1), ch=0)
    for x in (9., 13.6, 18.4): downlight(s, x, 8.4, 3.405, .10)
    s.box((0, D - 6, 14.2), (50, 12.5, 21.4), C, ch=0); s.box((.4, D + .10, 3.52), (12.8, .34, .24), (.30, .27, .23, 1), ch=0)
    for f in range(7):
        z = 3.7 + 3.0 * f
        s.box((0, y + .02, z + .03), (50.1, .12, .12), shade(C, 1.18), ch=.01)
        for i in range(15):
            x = -23.1 + 3.3 * i; k = g.random(); lit = (.86, .66, .38, 1) if k < .22 else (.58, .46, .30, 1) if k < .32 else (.11, .12, .15, 1)
            s.box((x, y + .01, z + 1.62), (2.0, .10, 1.72), shade(C, .62), ch=.01); s.box((x, y + .045, z + 1.62), (1.84, .05, 1.56), lit, ch=0)
            for e in (-1, 1): s.box((x + e * .74, y + .075, z + 1.62), (.34, .012, 1.54), shade(lit, .72 if k < .32 else 1.7), ch=0)
            s.box((x, y + .08, z + 1.62), (.05, .03, 1.56), BRONZE, ch=0); s.box((x, y + .09, z + .72), (2.1, .10, .06), shade(C, 1.2), ch=.006); s.box((x, y + .04, z + .42), (1.2, .06, .34), shade(C, .5), ch=.006)
        for x in (-24.75, 24.75): s.box((x, y + .03, z + 1.5), (.4, .14, 3.0), shade(C, 1.1), ch=.01)
    s.box((0, y - .1, 24.95), (50.4, .6, .30), shade(C, .8), ch=.02); s.box((0, y + .22, 24.74), (50.2, .05, .10), GLOW, ch=0); s.box((9, D - 6, 26.4), (9, 6, 2.6), shade(C, .8), ch=.02); s.emit()


def airfield():
    s = Shape("Airfield_Ground", 60); R = [54. + 9 * i for i in range(8)]
    while R[-1] < 410: R.append(R[-1] * 1.10)
    R[-1] = 420.
    polar_ground(s, 0, 0, [8., 20., 38.] + R, 72, lambda x, y: -.30 + .03 * noise(x * .1, y * .1, 3), lambda x, y, z, k: shade((.15, .15, .17, 1) if 86 < y < 108 or 150 < y < 186 else (.10, .14, .09, 1), .85 + .3 * noise(x * .06, y * .06, 5))); s.emit()
    s = Shape("Airfield_Fence")
    for i in range(61): x = -120 + 4 * i; s.rod((x, 50.3, -.3), (x, 50.3, 2.2), .035, (.30, .30, .30, 1), 6); s.bar((x, 50.3, 2.2), (x, 50.05, 2.5), .03, .03, (.30, .30, .30, 1))
    for z in (.1, 1.1, 2.15): s.rod((-120, 50.3, z), (120, 50.3, z), .022, (.30, .30, .30, 1), 5)
    for i in range(240): x = -120 + 1. * i; s.bar((x, 50.3, 0), (x + 1.0, 50.3, 2.15), .008, .008, (.26, .26, .26, 1)); s.bar((x + 1.0, 50.3, 0), (x, 50.3, 2.15), .008, .008, (.26, .26, .26, 1))
    s.emit()
    s = Shape("Airfield_Lights"); g = random.Random(4)
    for y, c, d in ((85, (.36, .50, .90, 1), 7), (109, (.36, .50, .90, 1), 7), (149, (.96, .90, .72, 1), 11), (187, (.96, .90, .72, 1), 11)):
        for i in range(int(300 / d)): s.lump((-150 + d * i, y, -.02), .16 if y < 120 else .24, c, noise=0, n=6, m=4)
    for i in range(8): x = -150 + 46 * i + g.uniform(-8, 8); y = 226 + g.uniform(-6, 14); s.rod((x, y, -.3), (x, y, 26), .28, (.30, .30, .32, 1), 6, .16); [s.box((x + e, y - .4, 26), (1.0, .4, .8), (1, .95, .80, 1), ch=0) for e in (-1.3, 0, 1.3)]
    s.emit()
    s = Shape("Terminal"); C = (.24, .24, .27, 1)                      # the terminals: long low glass, lit from inside, piers with aircraft at them
    for x, w, h, y in ((-70, 120, 12, 262), (60, 100, 15, 270), (-160, 60, 9, 268), (150, 70, 10, 262)):
        s.box((x, y + 10, h / 2), (w, 20, h + .6), C, ch=0); s.box((x, y + 9, h + .8), (w + 6, 26, 1.0), shade(C, 1.3), ch=.1)
        for r in range(int(h / 4)):
            for i in range(int(w / 5)): s.box((x - w / 2 + 5 * (i + .5), y - .1, 2.4 + 4 * r), (4.4, .3, 2.6), shade((.92, .74, .46, 1), g.uniform(.55, 1.05)), ch=0)
    for x in (-105, -60, -20, 40, 84): s.box((x, 252, 3.8), (4, 22, 2.6), shade(C, 1.2), ch=0); s.box((x - 2.1, 252, 3.9), (.2, 20, 1.2), (.80, .66, .44, 1), ch=0)
    s.lathe([(4.2, 0), (3.2, 30), (3.0, 34), (6.2, 37), (6.6, 38)], (.36, .36, .38, 1), 20, c=(104, 238, 0)); s.lathe([(6.4, 38), (7.2, 42)], (.50, .62, .66, 1), 20, c=(104, 238, 0)); s.lathe([(7.4, 42), (7.4, 43), (3, 44.5), (0, 44.8)], (.34, .34, .36, 1), 20, c=(104, 238, 0)); s.rod((104, 238, 44), (104, 238, 54), .18, C, 6); s.lump((104, 238, 54), .6, (.95, .25, .16, 1), noise=0, n=8, m=6); s.emit()
    plane("Plane_Landing", 74, 128, 34, 208, 1.0, pitch=4)
    for i, (x, y, a) in enumerate(((-84, 238, 84), (-40, 236, 96), (12, 238, 90), (62, 236, 86))): plane(f"Plane_At_Gate_{i}", x, y, 3.3, a, .8, wheels=True)
    # the town beyond, only lights and low blocks
    s = Shape("Far_Town")
    for i in range(110): a = g.uniform(-1.5, 1.5); r = g.uniform(330, 405); x, y = r * math.sin(a), r * math.cos(a); w, h = g.uniform(8, 26), g.uniform(4, 16); s.box((x, y, h / 2 - .4), (w, 8, h), shade((.11, .11, .14, 1), g.uniform(.8, 1.3)), yaw=-math.degrees(a), ch=0); [s.lump((x * .985 + g.uniform(-w, w) / 2, y * .985, g.uniform(1, h)), g.uniform(.4, .75), g.choice(((.96, .80, .48, 1), (.90, .88, .80, 1), (.96, .62, .30, 1))), noise=0, n=5, m=3) for _ in range(3)]
    s.emit()


def plane(nm, x, y, z, yaw, k=1., pitch=0., wheels=False):
    """a twin-engined airliner 34 m long, its nose toward its own +x"""
    s = Shape(nm); C = (.72, .73, .75, 1); T = (.20, .30, .46, 1)
    with s.at((x, y, z), yaw=yaw, pitch=-pitch, k=(k, k, k)):
        P = [(-17, .25, 1.5), (-13, .9, 1.0), (-8, 1.75, .3), (-4, 2., 0), (9, 2., 0), (12.5, 1.8, -.05), (15, 1.2, -.3), (16.4, .55, -.5), (17, .08, -.6)]
        s.loft([[(u, r * math.cos(a), dz + r * math.sin(a)) for a in [6.2832 * i / 14 for i in range(14)]] for u, r, dz in P], C)
        for q in (-1, 1):
            s.add([(3.6, q * 1.6, -.9), (-2.2, q * 1.6, -.9), (-6.2, q * 17, .7), (-4.4, q * 17, .75), (3.2, q * 1.6, -1.3), (-1.8, q * 1.6, -1.2), (-6.1, q * 17, .6), (-4.5, q * 17, .6)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(C, .85))
            s.add([(-13.2, q * .5, 1.5), (-16, q * .5, 1.6), (-17.4, q * 6, 2.2), (-16.2, q * 6, 2.2), (-13.4, q * .5, 1.3), (-15.8, q * .5, 1.4), (-17.3, q * 6, 2.1), (-16.3, q * 6, 2.1)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(C, .85))
            s.lathe([(0, -2.2), (.75, -2.0), (1.05, -.4), (1.0, 1.4), (.85, 1.5), (.8, 1.2), (0, 1.1)], shade(C, .8), 14, 'x', (2.2, q * 5.6, -1.9)); s.box((.8, q * 5.6, -.9), (2.6, .2, 1.0), C, ch=0)
            s.lump((-5.3, q * 17.1, .7), .28, (.92, .20, .12, 1) if q > 0 else (.24, .80, .36, 1), noise=0, n=6, m=4); s.box((0.5, q * 2.0, .45), (20, .06, .30), (.80, .70, .50, 1), ch=0)
        s.prism([(-12.4, 1.8), (-15.8, 7.4), (-17.6, 7.4), (-16.6, 1.5)], .26, T, 'y'); s.box((14.2, 0, .75), (1.0, 1.7, .4), (.10, .12, .14, 1), ch=.1)
        if not wheels: [s.lump((3.0, q * 1.9, -.9), .5, (1, .97, .86, 1), noise=0, n=8, m=6) for q in (-1, 1)]
        for u, v in ((12.6, 0), (-1.2, 2.6), (-1.2, -2.6)): s.rod((u, v, -1.4), (u, v, -3.4), .14, (.4, .4, .4, 1), 6); [s.lathe([(0, -.14), (.55, -.14), (.55, .14), (0, .14)], RUB, 12, 'y', (u, v + e, -3.55)) for e in (-.25, .25)]
    s.emit()


def main():
    clear_scene(); the_room(); the_back_wall(); the_desk(); the_sitting_end(); the_lift_end(); the_glass_front(); forecourt(); tower_front(); airfield(); out("airport_hotel", gamma=.62)


if __name__ == "__main__": main()
