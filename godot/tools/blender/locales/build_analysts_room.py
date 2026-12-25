"""The Analyst's room behind the gray door — vol 8, chapters 30 and 32, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch30_new_inquiry 104  "a plain one, painted gray, with the sign of the coat drawn
                             on it in chalk, a hood and two sleeves"
  vol8_ch32_index 27, 40     "only an alcove off the Long Reading Room with a desk in it",
                             then a door, painted gray
  same 43                    "There wasn't much to see. A desk. A chair. The walls lined
                             floor to ceiling with drawers, the long shallow kind used for
                             maps, hundreds of them, all closed. A lamp."
  same 119, 120              the girl sits on the floor "with her back against the wall of
                             drawers"
  vol8_ch32_index_b 56       "the long drawer under its desk, its own drawer"
Laid out after vol8_analysts_room.jpg: the door on the left with the chalk coat, the desk
and its lamp under a window at the back. The chalk is on the outside of the door; here the
leaf stands folded right back against the left wall, so its outside faces the room. The
text has no window; the painting's is kept and noted.

Room x -2.2..2.2, y 0..4.4, 3.0 m high. The doorway is in the west wall, y .25..1.15.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import Batch, placed, plate
from _props.stage_kit_c8 import *

OAK, WALL, G, FLOOR = (0.46, 0.38, 0.30, 1), (0.42, 0.43, 0.48, 1), (0.52, 0.53, 0.55, 1), (0.36, 0.34, 0.36, 1)
X, D, H = 2.2, 4.4, 3.0


def main():
    clear_scene(); d = .30; win = (.62, 1.02, 2.72, .98)
    room("Room", -X, X, 0, D, H, WALL, FLOOR, (0.38, 0.38, 0.42, 1), {"W": [(.70, 0, 2.05, .90)], "N": [win]}, base=shade(G, .8), t=.25)
    # drawers floor to ceiling: both long walls, the back wall round the window, the wall behind you
    drawer_wall("Drawers_W", "W", -X, 2.12, D, 0, 2.94, OAK, 1.12, .155, d); drawer_wall("Drawers_E", "E", X, 0, D - d, 0, 2.94, OAK, 1.35, .155, d)
    drawer_wall("Drawers_N_L", "N", D, -X + d, win[0] - .62, 0, 2.94, OAK, 1.0, .155, d); drawer_wall("Drawers_N_U", "N", D, win[0] - .62, X - d, 0, .90, OAK, 1.5, .155, d); drawer_wall("Drawers_N_R", "N", D, win[0] + .62, X - d, .90, 2.94, OAK, .7, .155, d); drawer_wall("Drawers_S", "S", 0, -1.55, X - d, 0, 2.94, OAK, 1.12, .155, d)
    # the window, set back between the drawers
    window("Window", "N", D, *win[:3], win[3], (0.34, 0.33, 0.36, 1), cols=3, rows=3, casing=.09, sill=.16, t=.25, glass=(0.50, 0.58, 0.80, 0.30))
    bx("Window_Reveal_T", win[0] - .62, win[0] + .62, D - d, D, 2.80, 2.94, OAK)
    # the doorway, the leaf folded back on the left wall with its outside to the room
    for n, a in (("L", (.16, .25, 0, 2.14)), ("R", (1.15, 1.20, 0, 2.14)), ("T", (.25, 1.15, 2.05, 2.14))): bx(f"Door_Case_{n}", -X, -X + .03, *a, shade(G, 1.08))
    bx("Door_Leaf", -X + .045, -X + .09, 1.17, 2.06, .01, 2.04, G); [bx(f"Door_Hinge_{i}", -X + .03, -X + .10, 1.15, 1.18, z, z + .12, IRON) for i, z in enumerate((.25, 1.70))]; bx("Door_Plate", -X + .09, -X + .10, 1.94, 1.99, .92, 1.12, BRASS); ball("Door_Knob", -X + .14, 1.965, 1.04, .032, BRASS)
    c = 1.60; make_tube("Door_ChalkCoat", [(-X + .094, c + u, z) for u, z in ((.05, 1.62), (.11, 1.55), (.23, 1.16), (.17, 1.13), (.10, 1.38), (.13, .88), (-.13, .88), (-.10, 1.38), (-.17, 1.13), (-.23, 1.16), (-.11, 1.55), (-.05, 1.62), (-.075, 1.74), (0, 1.83), (.075, 1.74), (.05, 1.62))], .0065, (0.92, 0.92, 0.90, 1), segments=4); make_tube("Door_ChalkHood", [(-X + .094, c + u, z) for u, z in ((-.045, 1.62), (0, 1.58), (.045, 1.62), (.035, 1.72), (0, 1.76), (-.035, 1.72), (-.045, 1.62))], .005, (0.92, 0.92, 0.90, 1), segments=4); rod("Door_ChalkSeam", (-X + .094, c, 1.57), (-X + .094, c, .89), .004, (0.92, 0.92, 0.90, 1), 4)
    # outside the doorway: a little of the reading room, dim shelves
    bx("Out_Floor", -X - 5, -X - .25, -2.5, 4, -.12, 0, (0.31, 0.20, 0.14, 1)); bx("Out_Ceiling", -X - 5, -X - .25, -2.5, 4, 4.2, 4.3, (0.26, 0.20, 0.18, 1)); bx("Out_N", -X - 5, -X - .25, 4, 4.2, 0, 4.2, WALL); bx("Out_S", -X - 5, -X - .25, -2.7, -2.5, 0, 4.2, WALL); bx("Out_W", -X - 5.2, -X - 5, -2.7, 4.2, 0, 4.2, WALL); bx("Out_Over", -X - .27, -X - .25, -2.5, 4, 3.0, 4.2, WALL); book_wall("Out_Books", "W", -X - 5, -2.4, 3.9, 0, 4.1, (0.38, 0.26, 0.18, 1), 1.0, .37, seed=3, coarse=1.4); globe("Out_Lamp", -X - 2.6, .7, 2.9, .13, 4.2)
    # the desk with its long drawer, the chair, the lamp
    W = (0.50, 0.34, 0.22, 1); dx, dy = .28, 3.42; bx("Desk_Top", dx - .85, dx + .85, dy - .38, dy + .38, .72, .765, W); bx("Desk_LongDrawer", dx - .80, dx + .20, dy - .37, dy - .33, .60, .715, shade(W, .92)); bx("Desk_Apron", dx - .82, dx + .22, dy - .33, dy + .35, .60, .72, shade(W, .8)); bx("Desk_LongPull", dx - .36, dx - .24, dy - .39, dy - .37, .645, .67, BRASS); bx("Desk_Pedestal", dx + .24, dx + .82, dy - .34, dy + .35, .06, .72, shade(W, .88)); [bx(f"Desk_Drawer_{k}", dx + .27, dx + .79, dy - .362, dy - .34, .10 + .205 * k, .285 + .205 * k, W) for k in range(3)]; [bx(f"Desk_Pull_{k}", dx + .47, dx + .59, dy - .385, dy - .362, .18 + .205 * k, .205 + .205 * k, BRASS) for k in range(3)]
    for i, (x, y) in enumerate(((dx - .80, dy - .33), (dx - .80, dy + .33))): bx(f"Desk_Leg_{i}", x - .035, x + .035, y - .035, y + .035, 0, .72, shade(W, .85))
    bx("Desk_Back", dx - .80, dx + .24, dy + .30, dy + .33, .25, .72, shade(W, .75)); wood_chair("Chair", dx - .28, dy - .72, .12, W)
    lx, ly = dx - .30, dy + .12; make_cyl("Lamp_Base", (lx, ly, .78), .085, .03, IRON, segments=16); make_tube("Lamp_Arm", [(lx, ly, .79), (lx - .03, ly + .02, 1.05), (lx + .02, ly, 1.20), (lx + .12, ly - .04, 1.24)], .012, IRON, segments=7); make_lathe("Lamp_Shade", (lx + .17, ly - .06, 1.10), [(.11, 0), (.095, .05), (.035, .14), (0, .15), (0, .13), (.03, .11), (.085, .04), (.10, 0)], (0.34, 0.36, 0.38, 1), segments=16); ball("Lamp_Bulb", lx + .17, ly - .06, 1.13, .04, BULB)
    make_rot_box("Desk_Paper", (dx + .20, dy - .06, .770), (.62, .40, .008), (0.86, 0.80, 0.62, 1), yaw=.04); make_rot_box("Desk_Card", (dx - .02, dy - .18, .778), (.15, .10, .006), (0.92, 0.88, 0.76, 1), yaw=-.15); rod("Desk_Pen", (dx + .10, dy - .22, .782), (dx + .24, dy - .19, .782), .006, IRON); [make_rot_box(f"Desk_Book_{k}", (dx + .66, dy + .10, .79 + .05 * k), (.26, .34, .046), SPINES[k * 2], yaw=.08 * k) for k in range(3)]
    # night over other roofs of the same building, as the painting has it
    bx("Sky", -20, 24, 40, 40.4, -10, 26, (0.22, 0.26, 0.52, 1)); S = (0.32, 0.32, 0.42, 1); bx("Wing", -6, 9, 21, 26, -8, 3.2, S); [bx(f"Wing_Win_{i}{j}", -5 + 1.5 * i, -4.4 + 1.5 * i, 20.9, 21, .3 - 2.4 * j, 1.5 - 2.4 * j, (0.92, 0.68, 0.34, 1) if (i * 5 + j * 3) % 4 == 0 else shade(S, .6)) for i in range(9) for j in range(3)]; bx("Tower", 3.0, 5.6, 19, 22, -8, 7.0, shade(S, .9)); make_lathe("Tower_Spire", (4.3, 20.5, 7.0), [(0, 0), (1.9, 0), (0, 5.2)], shade(S, .8), segments=8); [bx(f"Tower_Win_{k}", 4.0, 4.6, 18.9, 19, 1.2 + 2.2 * k, 2.6 + 2.2 * k, (0.92, 0.68, 0.34, 1)) for k in range(3)]
    out("analysts_room", gamma=.75)


if __name__ == "__main__": main()
