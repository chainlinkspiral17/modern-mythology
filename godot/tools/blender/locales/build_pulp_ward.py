"""The ward of sleepers — vol 3 ch 5 and ch 8, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch5_pulp_the_ward.json:
  node 6  "long white tubes laid end to end down a ceiling running on farther than
          any ceiling has a right to run … Jack Perkins lies under it on a narrow
          cot railed in steel"
  node 8  "a long row of sleepers laid out like specimens in a museum drawer, each
          one tethered to the wall by bundles of cable and clear rubber hose."
  node 10 "The hoses run red and yellow and clear. The cables run to black glass
          boxes where a green line jumps and falls"
  node 23 "Somewhere down the row a door sighs open and sighs shut"
vol3_ch8_pulp_the_catwalk.json:
  node 10 "The corridor goes on, turns, goes on, doors all the way down, every door
          shut, every door numbered, a little window of wired glass in each and
          behind every window the same white light, the same green lines, the same
          sleepers."
  node 11 "The air is cold and scrubbed, blown down out of vents"
The plan follows the painting both scenes show (vol3_pulp_ward_rows.jpg): the cots
heads to the west wall, the numbered doors down the east wall. The sleepers and
the figures in green are not built: the cots are made up and empty. Jack's own,
the second, has its cover thrown back and its hose hanging.

x -3.9..2.9, y 0..84, 3.05 high. Behind the doors are shallow lit rooms with a cot
and a box each. At the far end the ward turns east.
NEXT (draft 2): the glass bridge the corridor becomes (vol3_rooms has it).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_soft_box, make_tube, make_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

W0, W1, LEN, H = -3.9, 2.9, 84.0, 3.05
WALLC, FLOOR, CEIL, CHROME, SHEET, GREEN = (0.72, 0.75, 0.74, 1), (0.56, 0.60, 0.59, 1), (0.74, 0.76, 0.75, 1), (0.62, 0.65, 0.68, 1), (0.88, 0.90, 0.90, 1), (0.25, 1.0, 0.45, 1)
TUBE, STEELD, HOSES = (1, 1, 1, 1), (0.42, 0.45, 0.47, 1), [(0.62, 0.08, 0.10, 1), (0.82, 0.68, 0.20, 1), (0.80, 0.86, 0.86, 1)]
PITCH = 2.15


def cot(n, y, full, turned=False):
    """a narrow cot railed in steel, its head on the west wall"""
    p = f"Cot_{n}"; x0, x1 = W0 + .42, W0 + 2.52; w = .46; yc = y
    make_soft_box(f"{p}_Mattress", ((x0 + x1) / 2, yc, .70), (x1 - x0 - .06, w * 2 - .06, .17), SHEET, round=.25); make_soft_box(f"{p}_Pillow", (x0 + .32, yc, .85), (.44, .66, .14), shade(SHEET, 1.05), round=.5, puff=.1)
    if turned: heap(f"{p}_Cover", x1 - .55, yc + .10, .48, .26, [shade(SHEET, .92), shade(SHEET, .86)], seed=3, z=.76, n=7)
    else: make_soft_box(f"{p}_Cover", (x0 + 1.32, yc, .765), (1.46, w * 2 + .04, .13), shade(SHEET, .94), round=.3); bx(f"{p}_Fold", x0 + .60, x0 + .80, yc - w - .02, yc + w + .02, .80, .845, shade(SHEET, 1.04))
    bx(f"{p}_Deck", x0, x1, yc - w, yc + w, .54, .61, STEELD)
    if full:
        for k in (-1, 1):
            v = yc + k * (w + .03); make_tube(f"{p}_Rail_{k:+d}", [(x0 + .55, v, .60), (x0 + .55, v, 1.00), (x0 + .60, v, 1.05), (x1 - .30, v, 1.05), (x1 - .25, v, 1.00), (x1 - .25, v, .60)], .017, CHROME, segments=8); rod(f"{p}_RailMid_{k:+d}", (x0 + .55, v, .84), (x1 - .25, v, .84), .012, CHROME)
            for j in range(3): u = x0 + .85 + .33 * j; rod(f"{p}_RailBar_{k:+d}{j}", (u, v, .60), (u, v, 1.05), .010, CHROME, 5)
            beam(f"{p}_Under_{k:+d}", (x0 + .1, yc + k * .34, .32), (x1 - .1, yc + k * .34, .32), .05, .07, STEELD)
        for u, h in ((x0 + .02, 1.12), (x1 - .02, .98)): make_tube(f"{p}_End_{u:.1f}", [(u, yc - w, .18), (u, yc - w, h - .06), (u, yc - w + .06, h), (u, yc + w - .06, h), (u, yc + w, h - .06), (u, yc + w, .18)], .020, CHROME, segments=8); rod(f"{p}_EndBar_{u:.1f}", (u, yc - w, .75), (u, yc + w, .75), .014, CHROME)
        for u in (x0 + .03, x1 - .03):
            for k in (-1, 1): make_cyl(f"{p}_Castor_{u:.1f}{k:+d}", (u, yc + k * w, .085), .075, .045, RUBBER, axis="Y", segments=12); rod(f"{p}_Fork_{u:.1f}{k:+d}", (u, yc + k * w, .10), (u, yc + k * w, .22), .018, STEELD)
    else:
        b = Batch(f"{p}_Frame"); C = CHROME
        for k in (-1, 1): b.box((x0 + x1) / 2 + .12, yc + k * (w + .03), 1.03, 1.25, .035, .035, C); b.box((x0 + x1) / 2 + .12, yc + k * (w + .03), .83, 1.25, .025, .025, C); [b.box(x0 + .55 + .42 * j, yc + k * (w + .03), .60, .025, .025, .43, C) for j in range(4)]
        for u, h in ((x0 + .02, 1.12), (x1 - .02, .98)): b.box(u, yc, h - .04, .04, w * 2, .04, C); [b.box(u, yc + k * w, .05, .04, .04, h - .05, C) for k in (-1, 1)]; [b.cone(u, yc + k * w, 0, .07, .13, RUBBER, 8, r1=.07) for k in (-1, 1)]
        b.done()


def tether(n, y, full):
    """the black glass box, the pipes and the bundles that tie a sleeper to the wall"""
    p = f"Box_{n}"; X = W0; yb = y - .50; b = Batch(f"{p}_Parts")
    make_soft_box(f"{p}_Case", (X + .21, yb, 1.92), (.36, .56, .46), BLACK, round=.12); b.box(X + .405, yb, 1.73, .02, .47, .37, (0.03, 0.06, 0.06, 1))
    pts = [(-.21, 0), (-.13, 0), (-.10, .04), (-.07, -.05), (-.04, .13), (-.01, -.08), (.03, .02), (.07, 0), (.12, 0), (.14, .07), (.17, -.03), (.21, 0)]; make_tube(f"{p}_Line", [(X + .418, yb + a, 1.93 + c) for a, c in pts], .006, GREEN, segments=4)
    b.box(X + .07, yb, 1.86, .14, .12, .12, STEELD); [b.box(X + .418, yb - .20 + .06 * i, 1.75, .012, .025, .025, (GREEN, (1, .75, .25, 1), (.9, .2, .2, 1))[i % 3]) for i in range(5)]
    b.box(X + .05, y + .42, 1.35, .10, .50, .62, STEELD); b.box(X + .115, y + .42, 1.42, .04, .40, .20, (0.80, 0.82, 0.80, 1)); [b.box(X + .115, y + .27 + .10 * i, 1.72, .03, .06, .06, BLACK) for i in range(4)]     # the outlet panel, its sockets
    for i in range(3): v = y + .82 + .10 * i; b.cone(X + .07, v, 0, .032, H, CHROME, 8, r1=.032); [b.box(X + .05, v, z, .12, .06, .05, STEELD) for z in (.7, 1.6, 2.5)]
    b.done(); hx, hy = W0 + 1.02, y + .28
    for i in range(6 if full else 3):
        a = (X + .13, y + .24 + .07 * i, 1.70 - .02 * (i % 2)); e = (hx + .10 * i, hy - .10 * (i % 3), .86); c = HOSES[i % 3]; make_tube(f"{p}_Hose_{i}", [a, (a[0] + .16, a[1] - .02, a[2] - .30), (a[0] + .30, (a[1] + e[1]) / 2 - .05 * (i % 2), .98 + .03 * i), (e[0] - .18, e[1], .94 + .015 * i), e], .011, c, segments=6)
    for i in range(3 if full else 2): make_tube(f"{p}_Cable_{i}", [(X + .20 + .06 * i, yb + .12, 1.70), (X + .24 + .05 * i, yb + .20, 1.32), (X + .55, y - .15 + .05 * i, 1.02), (hx, y - .10 + .06 * i, .87)], .012, BLACK, segments=6)
    if full or n % 2: rod(f"{p}_Drip_Pole", (X + .30, y - .86, 0), (X + .30, y - .86, 2.05), .014, CHROME); rod(f"{p}_Drip_Hook", (X + .30, y - .98, 2.04), (X + .30, y - .74, 2.04), .010, CHROME); make_soft_box(f"{p}_Drip_Bag", (X + .30, y - .96, 1.86), (.06, .13, .24), (0.84, 0.86, 0.80, 1), round=.5); make_cyl(f"{p}_Drip_Foot", (X + .30, y - .86, .03), .20, .05, STEELD, segments=12)


def door_(n, y, open_=0.0):
    """a shut steel door with a number plate and a little window of wired glass; a lit room behind it"""
    p = f"Door_{n}"; x = W1
    for nm, a, b, z0, z1 in (("L", y - .58, y - .48, 0, 2.18), ("R", y + .48, y + .58, 0, 2.18), ("T", y - .58, y + .58, 2.10, 2.20)): bx(f"{p}_Frame_{nm}", x - .03, x + .14, a, b, z0, z1, STEELD)
    for nm, a, b, z0, z1 in (("Low", y - .48, y + .48, .02, 1.36), ("High", y - .48, y + .48, 1.92, 2.10), ("L", y - .48, y - .14, 1.36, 1.92), ("R", y + .18, y + .48, 1.36, 1.92)): bx(f"{p}_Leaf_{nm}", x + .03, x + .08, a, b, z0, z1, shade(WALLC, .92))
    bx(f"{p}_Glass", x + .05, x + .065, y - .14, y + .18, 1.36, 1.92, (0.78, 0.88, 0.86, .32)); bx(f"{p}_Plate", x + .015, x + .03, y - .42, y - .22, 1.52, 1.64, (0.90, 0.90, 0.86, 1)); bx(f"{p}_Kick", x + .02, x + .03, y - .44, y + .44, .06, .30, CHROME)
    rod(f"{p}_Handle", (x - .02, y + .36, .96), (x - .02, y + .36, 1.24), .013, CHROME); [bx(f"{p}_HandleLug_{z}", x - .02, x + .03, y + .345, y + .375, z, z + .02, CHROME) for z in (.96, 1.22)]


def main():
    clear_scene(); rnd = random.Random(2); T = .2; n_doors = [2.6 + 3.05 * i for i in range(27)]
    bx("Ward_Floor", W0 - T, 24, -T, LEN + 4, -.12, 0, FLOOR); bx("Ward_Ceiling", W0 - T, 24, -T, LEN + 4, H, H + .12, CEIL)
    bx("Ward_Wall_West", W0 - T, W0, -T, LEN + 4, 0, H, WALLC); bx("Ward_Wall_South", W0, W1 + T, -T, 0, 0, H, WALLC); bx("Ward_Wall_End", W0, 24, LEN + 2.6, LEN + 2.8, 0, H, WALLC); wall("Ward_Wall_East", "E", W0, W1, 0, LEN, H, WALLC, [(y, 0, 2.15, 1.10) for y in n_doors]); bx("Turn_Wall", W1 + T, 24, LEN - .2, LEN, 0, H, WALLC)
    for i in range(29): bx(f"WestSeam_Stock_{i}", W0, W0 + .012, 3.0 * i, 3.0 * i + .02, .16, H, shade(WALLC, .75))
    bx("WestBase", W0, W0 + .02, 0, LEN + 2.6, 0, .15, STEELD); bx("WestDuct", W0, W0 + .16, 0, LEN + 2.6, 2.62, 2.78, STEELD); bx("Bumper_West", W0, W0 + .05, 0, LEN + 2.6, .92, 1.06, shade(WALLC, .8))
    for i in range(int((LEN + 2.6) / .6)): (bx(f"FloorSheen_Stock_{i}", W0, W1, .6 * i - .003, .6 * i + .003, 0, .002, shade(FLOOR, .85)) if i % 3 == 0 else None)
    for r, x in enumerate((-1.95, .95)):                      # the tubes, end to end
        bx(f"TubeTray_{r}", x - .13, x + .13, .3, LEN + 1.4, H - .07, H, shade(CEIL, .9))
        for i in range(56): bx(f"Tubes_{r}_Stock_{i}", x - .06, x + .06, .4 + 1.5 * i, .4 + 1.5 * i + 1.42, H - .115, H - .07, TUBE)
    for i in range(18): y = 2.0 + 4.6 * i; bx(f"Vent_{i}", -.86, -.14, y, y + .60, H - .03, H, STEELD); [bx(f"Vent_{i}_Slat_Stock_{k}", -.83, -.17, y + .05 + .09 * k, y + .09 + .09 * k, H - .045, H - .03, shade(STEELD, .7)) for k in range(6)]
    for i, y in enumerate(n_doors):
        door_(i, y)
        if i < 12:                                            # behind the door: the same white light, a cot, a green line
            x0, x1 = W1 + T, W1 + 3.1; bx(f"Cell_{i}_Back", x1, x1 + .1, y - 1.45, y + 1.45, 0, H, (0.92, 0.95, 0.94, 1)); [bx(f"Cell_{i}_Side_{k:+d}", x0, x1, y + k * 1.45 - .05, y + k * 1.45 + .05, 0, H, (0.86, 0.90, 0.89, 1)) for k in (-1, 1)]
            bx(f"Cell_{i}_Tube", x0 + .4, x1 - .3, y - .08, y + .08, H - .08, H, TUBE); bx(f"Cell_{i}_Cot", x1 - 2.1, x1 - .1, y - .3, y + .55, .45, .75, SHEET); bx(f"Cell_{i}_CotLegs", x1 - 2.0, x1 - .2, y - .2, y + .45, 0, .45, STEELD); bx(f"Cell_{i}_Box", x1 - .3, x1, y - .1, y + .45, 1.45, 1.85, BLACK); bx(f"Cell_{i}_Line", x1 - .32, x1 - .30, y - .04, y + .39, 1.63, 1.65, GREEN)
    b = Batch("Far_Rooms"); [b.box(W1 + 3.2, y, 0, .1, 2.9, H, (0.90, 0.94, 0.93, 1)) for y in n_doors[12:]]; b.done()
    for i in range(38):
        y = 1.55 + PITCH * i; full = i < 9; cot(i, y, full, turned=i == 1)
        if i < 24: tether(i, y, full)
        else:
            q = Batch(f"Box_{i}_Far"); q.box(W0 + .2, y - .5, 1.7, .36, .56, .44, BLACK); q.box(W0 + .39, y - .5, 1.9, .02, .40, .03, GREEN); q.box(W0 + .06, y + .42, 1.35, .10, .5, .6, STEELD); [q.box(W0 + .55 + .1 * k, y + .1 * k, .85, .02, .02, .75, HOSES[k], roll=-.5) for k in range(3)]; q.done()
    make_tube("Jack_Hose", [(W0 + .13, 1.55 + PITCH + .30, 1.7), (W0 + .5, 1.55 + PITCH + .40, 1.1), (W0 + 1.4, 1.55 + PITCH + .56, .98), (W0 + 1.55, 1.55 + PITCH + .60, .30), (W0 + 1.75, 1.55 + PITCH + .75, .02), (W0 + 2.0, 1.55 + PITCH + .7, .015)], .011, HOSES[2], segments=6)
    bx("EndDoor", -1.4, .5, LEN + 2.55, LEN + 2.6, 0, 2.15, STEELD); [bx(f"EndDoor_Glass_{k}", -.95 + 1.0 * k, -.75 + 1.0 * k, LEN + 2.53, LEN + 2.55, 1.35, 1.85, TUBE) for k in (0, 1)]
    # the clipboard board on a hook, a steel trolley and a bin by the door
    table("Trolley", 1.95, 6.2, .50, .85, .92, CHROME, leg=.03, top=.03, apron=False); bx("Trolley_Shelf", 1.72, 2.18, 5.82, 6.58, .30, .33, CHROME); [bottle(f"Trolley_Bottle_{i}", 1.85 + .10 * (i % 3), 5.98 + .14 * i, .92, [(0.80, 0.84, 0.82, 1), (0.50, 0.30, 0.16, 1)][i % 2], h=.17, r=.03) for i in range(4)]; make_rot_box("Trolley_Board", (1.98, 6.45, .94), (.23, .32, .015), (0.55, 0.42, 0.26, 1), yaw=.3)
    out("pulp_ward", gamma=.8)


if __name__ == "__main__": main()
