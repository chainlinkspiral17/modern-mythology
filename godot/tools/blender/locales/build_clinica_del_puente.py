"""The Clínica del Puente beside the overpass — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch6 94–99 "a white box beside the overpass with a blue cross on the door and a line of
     children outside it that went around the corner. FREE VITAMINS, said a banner"; "through the
     door, he could see a corridor painted the green of hospitals everywhere and a row of blue
     plastic chairs and, at the end, a second door with a small round window in it"
  ch10 49, 52, 68 the floodlight; "A generator coughed behind the clinic"; "the side door, the
     delivery door"; ch16 44 "a grey steel door with a buzzer and no handle on the outside"
  ch23 24 "On the steps, where it would start, somebody had swept the paper cups … into a single
     drift against the wall, a white dune of them"
  ch31 32, 48, 66 the queue "along the front of the building and round the corner and down the side
     street"; "a bench there, a concrete one"; the side door's step
  ch50b 39–43 "a flight of fourteen steps up to the Clínica del Puente from the road, poured
     concrete, painted white every year …, with a blue handrail"; the guard's booth at the gate; "a
     light on in a window on the second floor, in the long room where the cots were"
  ch40 79 "the long white roof of the wing behind it"; ch62b 49, 54 the bus shelter on the corner,
     the billboard and its scaffold
The road runs east-west at y -9..-1.5; the steps climb north to the doors at (0, 5), floor 2.24 m
up. The side street climbs along the west wall, so that the delivery door stands at street
height there; the overpass crosses over it. The painting has the clinic at street level, no
steps, queue ropes and a wall shrine; the text has steps and no ropes, so steps are built.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

WH, BLUE, HG = (0.84, 0.84, 0.81, 1), (0.16, 0.30, 0.58, 1), (0.50, 0.68, 0.56, 1); F = 2.24; X0, X1, Y0, Y1 = -8.0, 8.5, 5.0, 14.0
def st(a, b, v): t = max(0.0, min(1.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def lane(y): return 2.12 * st(1, 9.5, y) + .02 * max(0, y - 9.5)


def main():
    clear_scene(); SIGNS["names"] = 0; rnd = random.Random(4)
    # road, pavement, the plinth the clinic stands on, the climbing side street
    bx("Road", -110, 110, -9.5, -2.2, -.4, -.12, (0.30, 0.30, 0.31, 1)); [bx(f"RoadDash_Stock_{i}", -100 + 7 * i, -97 + 7 * i, -5.95, -5.80, -.12, -.105, (0.78, 0.74, 0.62, 1), chamfer=0) for i in range(29)]; bx("Walk_N", -110, 60, -2.2, 1.0, -.4, 0, (0.60, 0.57, 0.53, 1)); bx("Walk_S", -110, 110, -13, -9.5, -.4, 0, (0.60, 0.57, 0.53, 1)); [bx(f"Walk_Joint_Stock_{i}", -40 + 2 * i - .01, -40 + 2 * i + .01, -2.2, 1.0, 0, .004, (0.44, 0.42, 0.39, 1), chamfer=0) for i in range(45)]
    loft("SideStreet", [[(-13.2, y, lane(y)), (X0 - .02, y, lane(y)), (X0 - .02, y, -1), (-13.2, y, -1)] for y in [1 + .75 * i for i in range(50)]], (0.44, 0.42, 0.40, 1)); loft("SideWalk", [[(X0 - 1.5, y, lane(y) + .10), (X0 + .02, y, lane(y) + .10), (X0 + .02, y, -1), (X0 - 1.5, y, -1)] for y in [1 + .75 * i for i in range(50)]], (0.60, 0.57, 0.53, 1))
    bx("Forecourt_W", X0, -2.6, 1.0, Y0, -.3, .02, (0.56, 0.54, 0.50, 1)); bx("Forecourt_E", 2.6, X1, 1.0, Y0, -.3, .02, (0.56, 0.54, 0.50, 1)); bx("Plinth", X0, X1, Y0 - .06, Y1, -1, F, shade(WH, .82))
    # fourteen steps, painted white, blue rails
    for i in range(14): bx(f"Step{i}", -2.5, 2.5, .8 + .3 * i, Y0 + .1, -.1 if i == 0 else .16 * i - .02, .16 * (i + 1), shade(WH, 1.0 if i % 2 else .96))
    bx("Landing", -2.5, 2.5, Y0 - .02, Y0 + .3, F - .16, F, WH); [loft(f"StepWall{k:+d}", [[(k * 2.5, .7, -.1), (k * 2.5, .7, .30), (k * 2.5, Y0, F + .28), (k * 2.5, Y0, -.1)], [(k * 2.72, .7, -.1), (k * 2.72, .7, .30), (k * 2.72, Y0, F + .28), (k * 2.72, Y0, -.1)]], WH) for k in (-1, 1)]
    for k in (-1, 1): make_tube(f"BlueRail{k:+d}", [(k * 2.61, .72, .30), (k * 2.61, .72, 1.12), (k * 2.61, Y0 - .1, F + 1.10), (k * 2.61, Y0 - .1, F + .2)], .032, BLUE, segments=8); [rod(f"BlueRail_Post{k:+d}{i}", (k * 2.61, .72 + 1.05 * i, .30 + .46 * 1.05 * i), (k * 2.61, .72 + 1.05 * i, 1.12 + .46 * 1.05 * i), .02, BLUE) for i in range(1, 4)]
    # the white box: two floors, doors standing open on the green inside
    H = 6.6; wall("Front", "S", X0, X1, Y0 + .25, Y1, H, WH, [(0, 0, 2.45, 2.2), (-5.4, 1.0, 2.2, 1.5), (5.6, 1.0, 2.2, 1.5)] , .25, z=F); wall("WestWall", "W", X0, X1, Y0, Y1, H, WH, [(9.8, 0, 2.15, 1.05)], .25, z=F); bx("EastWall", X1, X1 + .25, Y0, Y1, F, F + H, WH); bx("BackWall", X0 - .25, X1 + .25, Y1, Y1 + .25, F, F + H, WH); bx("Roof", X0 - .25, X1 + .25, Y0, Y1 + .25, F + H - .3, F + H, shade(WH, .75)); [bx(f"Parapet{i}", *q, F + H, F + H + .55, WH) for i, q in enumerate(((X0 - .3, X1 + .3, Y0 - .05, Y0 + .2), (X0 - .3, X1 + .3, Y1, Y1 + .3), (X0 - .3, X0 - .05, Y0, Y1), (X1 + .05, X1 + .3, Y0, Y1)))]
    for i, x in enumerate((-6.4, -4.0, -1.6, .8, 3.2, 5.6)): bx(f"Up_Win{i}", x, x + 1.6, Y0 - .03, Y0 + .02, F + 4.0, F + 5.4, (0.90, 0.84, 0.62, 1) if i == 2 else (0.24, 0.30, 0.34, 1)); bx(f"Up_Bar{i}", x + .78, x + .82, Y0 - .06, Y0 - .02, F + 4.0, F + 5.4, WH); bx(f"Up_Sill{i}", x - .08, x + 1.68, Y0 - .12, Y0, F + 3.92, F + 4.0, shade(WH, .85))
    for i, y in enumerate((6.2, 12.0)): bx(f"SideUp_Win{i}", X0 - .28, X0 - .23, y, y + 1.5, F + 4.0, F + 5.4, (0.24, 0.30, 0.34, 1)); bx(f"SideUp_Sill{i}", X0 - .36, X0 - .22, y - .08, y + 1.58, F + 3.92, F + 4.0, shade(WH, .85))
    for i, x in enumerate((-5.4, 5.6)): window(f"LobbyWin{i}", "S", Y0 + .25, x, F + 1.0, F + 2.2, 1.5, shade(WH, .8), 3, 1, t=.25, sill=0)
    for k in (-1, 1): make_rot_box(f"FrontDoor{k:+d}", (k * 1.66, Y0 - .30, F + 1.2), (1.08, .06, 2.38), WH, yaw=k * -.72); c, s = math.cos(k * -.72), math.sin(k * -.72); [make_rot_box(f"BlueCross{k:+d}{j}", (k * 1.66 + s * .04, Y0 - .30 - c * .04, F + 1.45), q, BLUE, yaw=k * -.72) for j, q in enumerate(((.62, .02, .20), (.20, .02, .62)))]; make_rot_box(f"DoorBar{k:+d}", (k * 1.66 + s * .05, Y0 - .30 - c * .05, F + 1.0), (.7, .03, .05), STEEL, yaw=k * -.72)
    bx("Door_Head", -1.2, 1.2, Y0 - .06, Y0 + .1, F + 2.42, F + 2.55, shade(WH, .7))
    # the banner across the front: blue bars for words, the road running into a sun
    bz = F + 2.72; make_box("Banner", (0, Y0 - .10, bz + .60), (8.4, .03, 1.15), (0.90, 0.89, 0.84, 1)); [bx(f"Banner_Word_Stock_{i}", a, b, Y0 - .13, Y0 - .115, z, z + h, BLUE, chamfer=0) for i, (a, b, z, h) in enumerate(((-3.9, -2.6, bz + .62, .34), (-2.35, .1, bz + .62, .34), (-3.9, -3.2, bz + .24, .20), (-3.0, -1.5, bz + .24, .20), (-1.3, .0, bz + .24, .20)))]; make_cyl("Banner_Sun", (2.95, Y0 - .125, bz + .74), .26, .02, (0.92, 0.70, 0.24, 1), axis="Y", segments=22); make_prism("Banner_Road", (2.95, Y0 - .125, bz + .40), [(-.55, -.30), (.55, -.30), (.07, .26), (-.07, .26)], .016, (0.40, 0.42, 0.44, 1), axis="Y"); [rod(f"Banner_Rope{i}", (x, Y0 - .10, z), (x + (.3 if x > 0 else -.3), Y0 + .0, z + (.2 if z > bz + .5 else -.1)), .010, WHITE) for i, (x, z) in enumerate(((-4.2, bz + 1.17), (4.2, bz + 1.17), (-4.2, bz + .03), (4.2, bz + .03)))]
    for i, x in enumerate((-3.2, 5.0)): make_tube(f"Flood{i}_Arm", [(x, Y0, F + H + .3), (x, Y0 - .7, F + H + .75), (x, Y0 - 1.0, F + H + .55)], .035, IRON, segments=6); make_rot_box(f"Floodlight{i}", (x, Y0 - 1.08, F + H + .42), (.62, .22, .42), IRON, roll=.0, pitch=0); make_rot_box(f"Flood{i}_Lens", (x, Y0 - 1.12, F + H + .20), (.54, .22, .04), (1.0, .97, .86, 1))
    # inside: the lobby, blue chairs, the board of doctors, the corridor to the second door
    bx("Lobby_Floor", X0, X1, Y0 + .2, Y1, F - .02, F + .01, (0.62, 0.66, 0.62, 1)); bx("Lobby_Back1", X0, -1.4, 9.0, 9.15, F, F + 3.2, HG); bx("Lobby_Back2", 1.4, X1, 9.0, 9.15, F, F + 3.2, HG); bx("Lobby_Over", -1.4, 1.4, 9.0, 9.15, F + 2.5, F + 3.2, HG); bx("Lobby_Ceil", X0, X1, Y0 + .2, Y1, F + 3.2, F + 3.35, WH); bx("Corr_W", -1.5, -1.4, 9.1, Y1, F, F + 3.2, HG); bx("Corr_E", 1.4, 1.5, 9.1, Y1, F, F + 3.2, HG); bx("Corr_End", -1.5, 1.5, Y1 - .1, Y1, F, F + 3.2, HG); bx("RoundDoor", -.55, .55, Y1 - .16, Y1 - .10, F, F + 2.1, (0.42, 0.50, 0.48, 1)); make_cyl("RoundDoor_Window", (0, Y1 - .18, F + 1.5), .17, .03, BLACK, axis="Y", segments=20); make_lathe("RoundDoor_Rim", (0, 0, 0), [(0, 0)] * 2 + [(.001, .001)], STEEL) if False else None
    [bx(f"LobbyTube{i}", -2.4 + 3.6 * i, -1.0 + 3.6 * i, 7.0, 7.12, F + 3.12, F + 3.2, FLAME) for i in range(2)]; bx("CorrTube", -.1, .1, 10.5, 12.0, F + 3.12, F + 3.2, FLAME); [plastic_chairs(f"BlueChairs{i}", x, y, n, yaw, z=F) for i, (x, y, n, yaw) in enumerate(((-4.6, 7.0, 6, math.pi), (-4.6, 8.2, 6, math.pi), (4.6, 8.4, 6, 0)))]; plastic_chairs("CorrChairs", 1.05, 11.2, 5, -math.pi / 2, z=F); bx("LobbyDado", X0, X1, 8.96, 9.0, F, F + 1.1, shade(HG, .75)); bx("FeltBoard", 2.4, 3.6, 8.93, 8.99, F + 1.3, F + 2.3, BLACK); [bx(f"Felt_Row{i}", 2.55, 3.1 + .06 * (i % 4), 8.92, 8.935, F + 2.12 - .13 * i, F + 2.17 - .13 * i, WHITE) for i in range(6) if i != 4]
    # the side: the delivery door, grey steel, its buzzer, a tiled inside of dark; the wing behind; the generator
    flat("SteelDoor", "W", X0, 9.30, 10.30, -.18, -.10, F, F + 2.12, (0.46, 0.48, 0.50, 1)); [bx(f"SteelFrame{i}", X0 - .30, X0 - .2, *q, (0.36, 0.38, 0.40, 1)) for i, q in enumerate(((9.18, 9.28, F, F + 2.22), (10.32, 10.42, F, F + 2.22), (9.18, 10.42, F + 2.15, F + 2.25)))]; bx("Buzzer", X0 - .30, X0 - .25, 10.55, 10.67, F + 1.25, F + 1.45, STEEL); bx("SideStep", X0 - 1.0, X0 - .24, 9.0, 10.6, F - .3, F, shade(WH, .8)); bx("SideLamp", X0 - .45, X0 - .25, 9.65, 9.95, F + 2.4, F + 2.52, FLAME); [bx(f"Poster{i}", X0 - .275, X0 - .255, y, y + .7, F + 1.0, F + 2.0, c) for i, (y, c) in enumerate(((6.3, (0.70, 0.76, 0.78, 1)), (7.4, (0.82, 0.74, 0.66, 1))))]
    bx("Wing", -5.5, 6.5, Y1 + .25, 46, -1, F + 4.4, shade(WH, .94)); loft("Wing_Roof", [[(-6.0, y, F + 4.4), (.5, y, F + 6.0), (7.0, y, F + 4.4), (7.0, y, F + 4.2), (-6.0, y, F + 4.2)] for y in (Y1 + .1, 46.4)], WH); [bx(f"Wing_Win{i}", -5.56, -5.48, 16 + 2.6 * i, 17.6 + 2.6 * i, F + 2.2, F + 3.4, (0.24, 0.30, 0.34, 1)) for i in range(11)]
    make_soft_box("Generator", (-7.0, 16.4, lane(16) + .65), (1.1, 2.0, 1.1), (0.60, 0.46, 0.20, 1), round=.12); make_cyl("Generator_Pipe", (-6.8, 17.1, lane(16) + 1.6), .06, .9, RUST, segments=8); make_tube("Generator_Cable", [(-7.0, 15.4, lane(16) + .6), (-7.9, 14.8, lane(15) + .2), (X0 - .3, 14.0, F + 1.0), (X0 - .3, 13.8, F + 3)], .025, BLACK, segments=6)
    # paper cups swept against the wall, the bench, the gate and the guard's booth, the shelter, the billboard
    b = Batch("PaperCups")
    for i in range(130): a = rnd.random(); u = rnd.gauss(0, .55); b.cone(-3.9 + u, Y0 - .32 - a * .5, .02 + max(0, .16 - abs(u) * .16) * rnd.random(), .028, .07, shade((0.90, 0.89, 0.86, 1), rnd.uniform(.9, 1.05)), n=7, r1=.038, yaw=rnd.random())
    b.done(); bx("Bench_Seat", -7.6, -5.4, -1.55, -1.0, .36, .46, (0.62, 0.60, 0.56, 1)); [bx(f"Bench_Leg{i}", x, x + .25, -1.48, -1.08, 0, .36, (0.56, 0.54, 0.50, 1)) for i, x in enumerate((-7.4, -5.85))]
    [bx(f"FrontFence{i}", *q, .02, .45, shade(WH, .86)) for i, q in enumerate(((X0, -3.1, 1.0, 1.22), (3.1, X1, 1.0, 1.22)))]
    for i in range(int(4.9 / .16)): rod(f"FenceBar_Stock_W{i}", (X0 + .05 + .16 * i, 1.11, .45), (X0 + .05 + .16 * i, 1.11, 1.35), .012, IRON, 5); rod(f"FenceBar_Stock_E{i}", (3.15 + .175 * i, 1.11, .45), (3.15 + .175 * i, 1.11, 1.35), .012, IRON, 5)
    [rod(f"FenceTop{i}", (a, 1.11, 1.33), (c, 1.11, 1.33), .02, IRON) for i, (a, c) in enumerate(((X0, -3.1), (3.1, X1)))]; bx("Booth", 9.0, 10.6, .9, 2.5, 0, 1.0, WH); [bx(f"Booth_Post{i}", x, x + .1, y, y + .1, 1.0, 2.3, WH) for i, (x, y) in enumerate(((9.0, .9), (10.5, .9), (9.0, 2.4), (10.5, 2.4)))]; bx("Booth_Roof", 8.85, 10.75, .75, 2.65, 2.3, 2.42, shade(BLUE, 1.1)); bx("Booth_Glass", 9.1, 10.5, .93, .945, 1.0, 2.3, GLASS); stool("Booth_Stool", 9.8, 1.8, .6, WOOD); bx("Gate_Arm", 10.7, 14.5, 1.1, 1.2, 1.0, 1.1, (0.80, 0.30, 0.24, 1))
    def shelter(): [rod(f"Shelter_Post{i}", (x, y, 0), (x, y, 2.4), .035, STEEL, 8) for i, (x, y) in enumerate(((-1.7, .55), (1.7, .55), (-1.7, -.6), (1.7, -.6)))]; bx("Shelter_Roof", -1.9, 1.9, -.75, .75, 2.4, 2.5, BLUE); bx("Shelter_Back", -1.7, 1.7, .56, .575, .35, 2.2, GLASS); bx("Shelter_Bench", -1.4, 1.4, .10, .48, .42, .48, WOOD); [bx(f"Shelter_BenchLeg{k:+d}", k * 1.1 - .04, k * 1.1 + .04, .2, .4, 0, .42, STEEL) for k in (-1, 1)]
    placed(shelter, (-19.5, -.5, 0)); [rod(f"Bill_Pole{i}", (x, y, 0), (x, y, 7.6), .05, STEEL, 8) for i, (x, y) in enumerate(((13.2, 2.8), (16.0, 2.8), (18.8, 2.8), (13.2, 4.2), (16.0, 4.2), (18.8, 4.2)))]; [rod(f"Bill_Ledger{i}{j}", (13.2, y, z), (18.8, y, z), .035, STEEL) for i, z in enumerate((1.9, 3.6)) for j, y in enumerate((2.8, 4.2))]; [beam(f"Bill_Brace{i}", (x, 2.8, .1), (x + 2.8, 2.8, 3.6), .05, .05, STEEL) for i, x in enumerate((13.2, 16.0))]; bx("Billboard", 12.6, 19.4, 2.62, 2.74, 3.7, 7.6, (0.78, 0.76, 0.72, 1)); bx("Bill_Plank", 13.0, 19.0, 2.9, 4.1, 3.55, 3.62, WOOD)
    # the overpass over the side street, its painted pillars, the ramp curling away
    land0 = lambda x, y: 0.0; highway("Overpass", [(-52, -60, 9), (-34, -38, 9.6), (-22, -19, 10), (-16, -3, 10.2), (-14.8, 12, 10.4), (-16.5, 28, 10.6), (-22, 44, 10.8), (-32, 60, 11)], 10.5, CONC, depth=1.5, piers=(1, 2, 3, 4, 5, 6), pier=(2.6, 1.7), base=land0, rail=False); highway("Overpass_Ramp", [(-120, 10, 4), (-90, 12, 5.4), (-62, 8, 6.8), (-40, -4, 7.8), (-30, -20, 8.8), (-28, -34, 9.6)], 6.5, shade(CONC, .92), depth=1.1, piers=(1, 2, 3), pier=(2.0, 1.4), base=land0)
    post_z = 7.8; street_lamp("DeadLamp", -13.4, -1.4, 0, post_z, 1.8, yaw=-math.pi / 2); street_lamp("LampE", 21, -1.8, 0, post_z, 1.8, yaw=-math.pi / 2); street_lamp("LampW", -44, -1.8, 0, post_z, 1.8, yaw=-math.pi / 2); por_puesto("Van", 6.5, -7.6, -.12, math.pi / 2); city_bus("Bus", -30, -4.1, -.12, -math.pi / 2)
    # across the road, up the side street, and the city
    C = BARRIO
    for i in range(9): placed(lambda: house_front(f"South{i}", 7.4, 2 + (i * 7) % 3 % 2, C[(i * 4 + 1) % 9], [("shutter", 2.0, 2.4, (0.34, 0.38, 0.40, 1)), ("door", 5.2, 1.0, WOOD) if i % 2 else ("shop", 5.4, 2.0, (0.30, 0.40, 0.36, 1))], seed=i + 3, roof="flat" if i % 3 else "tile"), (30 - 7.5 * i, -13.2, 0), math.pi)
    for i in range(3): placed(lambda: house_front(f"Lane{i}", 7.0, 2, C[(i * 2 + 4) % 9], [("shutter", 2.0, 2.4, (0.36, 0.34, 0.32, 1)), ("door", 5, 1.0, WOOD)], seed=i + 20, roof="flat"), (-23.5 - 1.5 * i, 14 + 9 * i, lane(16 + 9 * i)), math.pi / 2)
    for i in range(3): placed(lambda: house_front(f"East{i}", 7.4, 3 - i % 2, C[(i * 3 + 2) % 9], [("shutter", 2.0, 2.4, (0.36, 0.34, 0.32, 1)), ("door", 5.2, 1.0, WOOD)], seed=i + 30, roof="flat"), (21 + 7.6 * i, 1.2, 0), 0)
    hill = lambda x, y: -1 + 78 * st(52, 200, math.hypot(x + 4, (y - 6) * 1.0)) + 90 * math.exp(-((x + 78) / 55) ** 2 - ((y - 215) / 60) ** 2); far = lambda x, y: math.hypot(x + 4, y - 6) > 56 and not (abs(y + 6) < 14 and abs(x) < 112)
    painted_ground("Hill", -210, 210, -190, 280, 8, lambda x, y: hill(x, y) - (1.0 if math.hypot(x, y) < 60 or abs(y + 6) < 12 else 0), lambda x, y, z: (0.33, 0.43, 0.27, 1) if z > 1 else (0.46, 0.44, 0.38, 1), skirt=30); barrio("Barrio", hill, -160, 160, -140, 190, 1100, seed=5, size=(3.5, 7), keep=far); green("Trees", hill, -200, 200, -180, 270, 520, seed=3, r=(2, 6), keep=far); green("NearTrees", land0, -40, 40, -1, 60, 26, seed=9, r=(1, 2.2), keep=lambda x, y: (x > 11 and y > 9) or (x < -24 and y > 5 and y < 13))
    out("clinica_del_puente", gamma=.8)


if __name__ == "__main__": main()
