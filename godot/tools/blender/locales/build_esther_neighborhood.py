"""Esther's neighborhood, a world made around her — vol 4 ch 2, "daddy", draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from vol4_daddy_a.json:
  node 18 "A marginally self-aware young woman … They created her world around her,
          straining up against her young intelligence."
  node 19 "Her parents were perfect, lovely people, prompting all manner of prospective
          wonderment."
  node 20 "Esther liked to ride her bike and explore the urban neighborhood in which she
          resided. Esther was learning to speak French and had just fallen in love for the
          second time in her life when he showed up."
  node 25 "Streetlight catches in them and will not settle on a color."
The look follows vol4_esther_neighborhood.jpg: porches and gables on the left, brick
shops under awnings on the right, iron street lamps, street trees, a green bicycle leant
at the first lamp, a church spire at the end of the street, dusk.

The street runs north (+y), x -4.6..4.6. Lamp and bicycle stand at (-6.0, 1.2): under
that light he shows up. A cross street closes the south side. The place is a simulation:
it is meant to be a little too even.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

LIT, DARK, TR = (1.0, 0.82, 0.50, 1), (0.22, 0.26, 0.32, 1), (0.92, 0.90, 0.84, 1)
def house(i, y, col, trim, roof, near):
    n = f"House_{i}"; xf = -13.2; w = 8.6; y0, y1 = y - w / 2, y + w / 2; h = 6.4; bx(f"{n}_Body", xf - 9, xf, y0, y1, -.2, h, col); bx(f"{n}_Base", xf - 9, xf + .08, y0 - .05, y1 + .05, -.2, .75, (0.52, 0.48, 0.45, 1)); boards(f"{n}_Boards", "W", xf, y0, y1, .8, h, col, .26 if near else .5, [(y - 1.9, 1.5, 3.2, 1.3), (y + 1.9, .75, 3.0, 1.1), (y - 1.9, 4.3, 5.9, 1.1), (y + 1.9, 4.3, 5.9, 1.1)], .03)
    loft(f"{n}_Gable", [[(xf - 9, y0, h), (xf - 9, y1, h), (xf - 9, y, h + 4.2)], [(xf, y0, h), (xf, y1, h), (xf, y, h + 4.2)]], shade(col, .96)); [plate(f"{n}_Roof_{k}", [(xf - 9.4, y + k * (w / 2 + .5), h - .45), (xf + .55, y + k * (w / 2 + .5), h - .45), (xf + .55, y, h + 4.32), (xf - 9.4, y, h + 4.32)], .20, roof) for k in (-1, 1)]; [beam(f"{n}_Barge_{k}", (xf + .50, y + k * (w / 2 + .45), h - .55), (xf + .50, y, h + 4.2), .10, .26, trim) for k in (-1, 1)]; bx(f"{n}_Chimney", xf - 5, xf - 4.2, y + 1.2, y + 1.9, h + 1.5, h + 5.4, (0.50, 0.30, 0.24, 1))
    def win(nm, c, z0, z1, ww, lit): bx(f"{n}_{nm}_Case", xf, xf + .09, c - ww / 2 - .12, c + ww / 2 + .12, z0 - .12, z1 + .16, trim); bx(f"{n}_{nm}_Lit", xf + .06, xf + .11, c - ww / 2, c + ww / 2, z0, z1, LIT if lit else DARK); bx(f"{n}_{nm}_Bar", xf + .10, xf + .13, c - ww / 2, c + ww / 2, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, trim); bx(f"{n}_{nm}_BarV", xf + .10, xf + .13, c - .02, c + .02, z0, z1, trim); [bx(f"{n}_{nm}_Shutter_{k}", xf, xf + .06, c + k * (ww / 2 + .30) - .17, c + k * (ww / 2 + .30) + .17, z0, z1, shade(roof, 1.5)) for k in (-1, 1)] if z0 > 4 else None
    win("WinA", y - 1.9, 1.5, 3.2, 1.3, True); win("WinB", y - 1.9, 4.3, 5.9, 1.1, i % 2 == 0); win("WinC", y + 1.9, 4.3, 5.9, 1.1, i % 3 == 1); win("WinAttic", y, 7.3, 8.5, .8, False)
    bx(f"{n}_DoorCase", xf, xf + .08, y + 1.25, y + 2.55, .75, 3.05, trim); bx(f"{n}_Door", xf + .05, xf + .12, y + 1.43, y + 2.37, .75, 2.85, ((0.36, 0.14, 0.12, 1), (0.16, 0.26, 0.24, 1), (0.22, 0.24, 0.36, 1))[i % 3]); bx(f"{n}_DoorLight", xf + .11, xf + .135, y + 1.63, y + 2.17, 1.95, 2.70, LIT); ball(f"{n}_Knob", xf + .16, y + 2.27, 1.75, .04, (0.72, 0.58, 0.30, 1))
    xp = xf + 2.3; bx(f"{n}_Porch", xf, xp, y0 + .2, y1 - .2, -.2, .73, (0.60, 0.57, 0.53, 1)); bx(f"{n}_PorchBoards", xf, xp + .10, y0 + .1, y1 - .1, .68, .76, shade(trim, .84)); plate(f"{n}_PorchRoof", [(xf - .05, y0 - .1, 4.15), (xf - .05, y1 + .1, 4.15), (xp + .45, y1 + .1, 3.38), (xp + .45, y0 - .1, 3.38)], .16, roof); bx(f"{n}_PorchBeam", xp - .22, xp + .02, y0 + .2, y1 - .2, 3.12, 3.40, trim); bx(f"{n}_PorchCeiling", xf, xp, y0 + .2, y1 - .2, 3.36, 3.40, trim)
    P = (y0 + .4, y - .55, y + 1.05, y + 2.75, y1 - .4)
    for k, py in enumerate(P): make_lathe(f"{n}_Post_{k}", (xp - .10, py, .76), [(0, 0), (.15, 0), (.15, .14), (.10, .22), (.085, 2.1), (.14, 2.2), (.15, 2.36), (0, 2.36)], trim, segments=12)
    q = Batch(f"{n}_Rails")
    for a, b in ((P[0], P[1]), (P[1], P[2]), (P[3], P[4])): [q.box(xp - .10, (a + b) / 2, z, .07, b - a, .06, trim) for z in (.88, 1.58)]; m = max(2, int((b - a) / .14)); [q.box(xp - .10, a + (b - a) * (j + .5) / m, .9, .035, .035, .68, trim) for j in range(m)]
    q.done(); bx(f"{n}_PorchLampBox", xf + .12, xf + .28, y + 1.0, y + 1.14, 2.35, 2.62, LIT)
    for k in range(4): bx(f"{n}_Step_{k}", xp + .28 * k, xp + .28 * (k + 1), y + 1.15, y + 2.65, -.2, .57 - .19 * k, (0.66, 0.63, 0.59, 1))
    [rod(f"{n}_StepRail_{k}", (xp - .05, yy, 1.62), (xp + 1.05, yy, .86), .035, trim, 8) for k, yy in enumerate((y + 1.12, y + 2.68))]; [rod(f"{n}_StepPost_{k}", (xp + 1.05, yy, -.05), (xp + 1.05, yy, .90), .05, trim, 8) for k, yy in enumerate((y + 1.12, y + 2.68))]
    bx(f"{n}_Walk", xp + 1.1, -8.4, y + 1.25, y + 2.55, -.1, .035, (0.66, 0.63, 0.59, 1)); (bench(f"{n}_Swing", xf + .75, y - 1.6, .76, math.pi / 2, shade(trim, .8)) if near else None)
    for k in range(7): yy = y0 + .5 + .72 * k + (2.0 if k > 5 else 0); (bush(f"{n}_Bush_{k}", xp + .75 + .15 * (k % 2), yy, .52, .95 + .2 * (k % 3), 0, (0.24, 0.33, 0.18, 1), i * 9 + k) if not y + .7 < yy < y + 3.1 else None)
    [ball(f"{n}_Bloom_{k}", xp + 1.22 + .10 * math.sin(k * 3.1), y0 + .5 + .30 * k, .55 + .22 * math.sin(k * 2.3), .13, (0.94, 0.92, 0.90, 1) if i % 2 == 0 else (0.86, 0.60, 0.66, 1), squash=.8) for k in range(14 if near else 0)]
def bench(n, x, y, z, yaw, col): placed(lambda: [make_rot_box(f"{n}_Seat_{k}", (0, -.12 + .12 * k, .45), (1.4, .10, .035), col) for k in range(3)] + [make_rot_box(f"{n}_Back_{k}", (0, .24 + .03 * k, .62 + .14 * k), (1.4, .03, .10), col) for k in range(3)] + [make_tube(f"{n}_Iron_{k}", [(k * .6, -.20, 0), (k * .6, -.18, .43), (k * .6, .17, .43), (k * .6, .33, .95)], .025, BLACK, segments=6) for k in (-1, 1)] + [rod(f"{n}_Leg_{k}", (k * .6, .17, .43), (k * .6, .26, 0), .025, BLACK) for k in (-1, 1)], (x, y, z), yaw)
def shop(i, y0, y1, h, col, aw, near):
    n = f"Shop_{i}"; xf = 10.2; bx(f"{n}_Upper", xf, xf + 10, y0, y1, 3.5, h, col); bx(f"{n}_Back", xf + 2.2, xf + 10, y0, y1, -.2, 3.5, col); [bx(f"{n}_Pier_{k}", xf - .05, xf + 2.2, a, a + .45, -.2, 3.5, col) for k, a in enumerate((y0, y1 - .45))]; bx(f"{n}_Floor", xf, xf + 2.2, y0, y1, -.2, .12, (0.50, 0.38, 0.28, 1)); bx(f"{n}_Ceil", xf, xf + 2.2, y0 + .4, y1 - .4, 3.3, 3.5, (0.80, 0.70, 0.54, 1)); bx(f"{n}_Glow", xf + 2.1, xf + 2.2, y0 + .45, y1 - .45, .12, 3.3, (0.98, 0.80, 0.52, 1))
    dy = y1 - 1.25 if i % 2 else y0 + 1.25; a, b = (y0 + .45, dy - .62) if i % 2 else (dy + .62, y1 - .45); fr = ((0.20, 0.26, 0.24, 1), (0.34, 0.16, 0.13, 1), (0.22, 0.20, 0.28, 1))[i % 3]
    bx(f"{n}_Riser", xf, xf + .16, a, b, .12, .68, fr); bx(f"{n}_Glass_Pane", xf + .05, xf + .07, a, b, .68, 2.72, GLASS); m = max(2, round((b - a) / 1.7)); [bx(f"{n}_Mullion_{k}", xf, xf + .12, a + (b - a) * k / m - .04, a + (b - a) * k / m + .04, .68, 2.8, fr) for k in range(m + 1)]; bx(f"{n}_Fascia", xf - .10, xf + .16, y0 + .1, y1 - .1, 2.72, 3.42, fr); bx(f"{n}_SignBoard", xf - .13, xf - .09, y0 + .8, y1 - .8, 2.86, 3.28, shade(aw, 1.1))
    bx(f"{n}_Door", xf + .30, xf + .36, dy - .5, dy + .5, .12, 2.72, fr); bx(f"{n}_Door_Lit", xf + .285, xf + .30, dy - .34, dy + .34, .85, 2.50, LIT); ball(f"{n}_DoorKnob", xf + .25, dy + .40, 1.15, .035, (0.72, 0.58, 0.30, 1)); [bx(f"{n}_DoorSide_{k}", xf, xf + .36, dy + k * .56 - .06, dy + k * .56 + .06, .12, 2.72, fr) for k in (-1, 1)]
    for k in range(int((b - a) / .55)): u = a + .35 + .55 * k; q = (i * 3 + k) % 4; (make_cyl(f"{n}_Ware_{k}", (xf + .75, u, .95), .13, .5, SPINES[(i + k) % 10], segments=12) if q == 0 else ball(f"{n}_Ware_{k}", xf + .7, u, .90, .17, SPINES[(i + k * 3) % 10]) if q == 1 else bx(f"{n}_Ware_{k}", xf + .55, xf + .85, u - .16, u + .16, .72, 1.25, SPINES[(i + k * 2) % 10]) if q == 2 else make_lathe(f"{n}_Ware_{k}", (xf + .7, u, .72), [(0, 0), (.10, 0), (.15, .25), (.06, .42), (.08, .48), (0, .48)], SPINES[(i + k) % 10], segments=12))
    bx(f"{n}_WareShelf", xf + .3, xf + 1.2, a, b, .62, .70, (0.62, 0.48, 0.34, 1)); ns = int((y1 - y0 - .3) / .32); q = Batch(f"{n}_Awning"); s0 = y0 + .15; sw = (y1 - y0 - .3) / ns
    for k in range(ns): c = aw if k % 2 else TR; u, v = s0 + sw * k, s0 + sw * (k + 1); q.hexa([(xf - .1, u, 3.40), (xf - .1, v, 3.40), (xf - 1.5, v, 2.72), (xf - 1.5, u, 2.72)][::-1], [(xf - .1, u, 3.45), (xf - .1, v, 3.45), (xf - 1.5, v, 2.77), (xf - 1.5, u, 2.77)][::-1], c); q.box(xf - 1.5, (u + v) / 2, 2.52, .03, sw, .24, c)
    q.done(); [rod(f"{n}_AwningArm_{k}", (xf, yy, 2.55), (xf - 1.48, yy, 2.74), .018, BLACK) for k, yy in enumerate((y0 + .2, y1 - .2))]
    m = max(2, int((y1 - y0) / 2.1)); w = (y1 - y0) / m
    for f in range(int((h - 4.2) / 3.0)):
        for k in range(m): c, z = y0 + w * (k + .5), 4.35 + 3.1 * f; bx(f"{n}_Win_{f}{k}", xf - .04, xf + .02, c - .5, c + .5, z, z + 1.75, LIT if (i * 2 + k + f) % 3 == 0 else DARK); bx(f"{n}_WinSill_{f}{k}", xf - .14, xf, c - .62, c + .62, z - .14, z, (0.74, 0.68, 0.60, 1)); bx(f"{n}_WinHead_{f}{k}", xf - .10, xf, c - .64, c + .64, z + 1.75, z + 1.98, (0.74, 0.68, 0.60, 1)); bx(f"{n}_WinBar_{f}{k}", xf - .07, xf - .03, c - .5, c + .5, z + .85, z + .92, TR); [bx(f"{n}_WinJamb_{f}{k}{q_}", xf - .07, xf, c + q_ * .53 - .04, c + q_ * .53 + .04, z, z + 1.75, TR) for q_ in (-1, 1)]
    bx(f"{n}_Cornice", xf - .35, xf + .1, y0, y1, h - .35, h + .15, shade(col, 1.25)); bx(f"{n}_CorniceLow", xf - .18, xf + .1, y0, y1, h - .65, h - .35, shade(col, .85)); [bx(f"{n}_Bracket_{k}", xf - .30, xf, y0 + .4 + .8 * k - .06, y0 + .4 + .8 * k + .06, h - .75, h - .35, shade(col, 1.25)) for k in range(int((y1 - y0 - .4) / .8) + 1)]
    [bx(f"{n}_Course_{k}", xf - .012, xf, y0, y1, 3.6 + .5 * k, 3.62 + .5 * k, shade(col, .78)) for k in range(int((h - 4.4) / .5))] if near else None
def bike():
    G = (0.24, 0.42, 0.34, 1); C = (0.70, 0.72, 0.74, 1)
    for k, y in (("F", .54), ("B", -.54)): make_tube(f"Bike_Tyre_{k}", [(0, y + .335 * math.cos(t), .34 + .335 * math.sin(t)) for t in [math.tau * q / 28 for q in range(29)]], .018, TYRE, segments=7); [rod(f"Bike_Spoke_Stock_{k}{q}", (0, y, .34), (0, y + .32 * math.cos(q * math.tau / 14), .34 + .32 * math.sin(q * math.tau / 14)), .003, C, 4) for q in range(14)]; make_cyl(f"Bike_Hub_{k}", (0, y, .34), .025, .10, C, axis="X", segments=8); make_tube(f"Bike_Guard_{k}", [(0, y + .37 * math.cos(t), .34 + .37 * math.sin(t)) for t in [.2 + 2.9 * q / 14 for q in range(15)]], .020, G, segments=6)
    for i, (a, b, r) in enumerate((((0, -.05, .30), (0, -.20, .80), .017), ((0, -.05, .30), (0, .38, .62), .019), ((0, -.17, .62), (0, .36, .76), .017), ((0, -.05, .30), (0, -.54, .34), .012), ((0, -.19, .74), (0, -.54, .34), .010), ((0, .36, .76), (0, .54, .34), .015), ((0, .33, .88), (0, .37, .74), .020))): rod(f"Bike_Frame_{i}", a, b, r, G, 8)
    rod("Bike_SeatPost", (0, -.20, .80), (0, -.225, .92), .012, C); make_soft_box("Bike_Saddle", (0, -.24, .95), (.17, .26, .06), (0.44, 0.27, 0.16, 1), round=.5); rod("Bike_Stem", (0, .33, .88), (0, .31, 1.0), .013, C); make_tube("Bike_Bars", [(-.30, .10, .98), (-.26, .22, 1.02), (-.10, .32, 1.03), (.10, .32, 1.03), (.26, .22, 1.02), (.30, .10, .98)], .012, C, segments=7); [rod(f"Bike_Grip_{k}", (k * .30, .12, .985), (k * .305, .02, .96), .018, (0.44, 0.27, 0.16, 1), 8) for k in (-1, 1)]; make_cyl("Bike_Chainring", (.05, -.05, .30), .09, .012, C, axis="X", segments=18); [(rod(f"Bike_Crank_{k}", (k * .06, -.05, .30), (k * .08, -.05 + k * .12, .30 - k * .10), .010, C), bx(f"Bike_Pedal_{k}", k * .13 - .05, k * .13 + .05, -.05 + k * .12 - .035, -.05 + k * .12 + .035, .29 - k * .10, .31 - k * .10, BLACK)) for k in (-1, 1)]
    bx("Bike_Basket_Floor", -.16, .16, .42, .66, .80, .82, (0.58, 0.42, 0.26, 1)); [bx(f"Bike_Basket_{k}", *q, .80, 1.02, (0.58, 0.42, 0.26, 1)) for k, q in enumerate(((-.17, -.15, .42, .66), (.15, .17, .42, .66), (-.17, .17, .40, .42), (-.17, .17, .66, .68)))]; ball("Bike_Lamp", 0, .70, .74, .045, LIT); rod("Bike_Stand", (.02, -.12, .28), (.16, -.20, .0), .010, C); bx("Bike_Rack", -.06, .06, -.80, -.36, .73, .745, C)
def main():
    clear_scene(); bx("Road", -4.6, 4.6, -20, 118, -.4, -.14, (0.33, 0.33, 0.36, 1)); [bx(f"Kerb_{k}", k * 4.6 - (.18 if k < 0 else 0), k * 4.6 + (.18 if k > 0 else 0), -12, 118, -.4, 0, (0.62, 0.60, 0.57, 1)) for k in (-1, 1)]; [bx(f"RoadDash_{i}", -.06, .06, -10 + 6 * i, -7.4 + 6 * i, -.14, -.133, (0.72, 0.66, 0.44, 1)) for i in range(21)]
    G = (0.30, 0.38, 0.20, 1); bx("Verge", -6.8, -4.78, -12, 118, -.4, .01, G); bx("Walk_W", -8.6, -6.8, -12, 118, -.4, .04, (0.68, 0.65, 0.61, 1)); [bx(f"Walk_W_Joint_{i}", -8.6, -6.8, -12 + 1.8 * i, -11.98 + 1.8 * i, .04, .043, (0.50, 0.48, 0.45, 1)) for i in range(44)]; bx("Lawns", -23, -8.6, -12, 118, -.4, .0, G); bx("Walk_E", 4.78, 12.5, -12, 118, -.4, .04, (0.66, 0.62, 0.58, 1)); [bx(f"Walk_E_Joint_{i}", 4.78, 10.2, -12 + 1.8 * i, -11.98 + 1.8 * i, .04, .043, (0.48, 0.46, 0.43, 1)) for i in range(44)]; bx("Land", -160, 160, -110, 260, -1.2, -.42, (0.28, 0.33, 0.20, 1))
    H = [((0.66, 0.68, 0.60, 1), TR, (0.24, 0.26, 0.32, 1)), ((0.58, 0.66, 0.72, 1), TR, (0.28, 0.24, 0.26, 1)), ((0.78, 0.70, 0.54, 1), TR, (0.30, 0.24, 0.20, 1)), ((0.70, 0.56, 0.54, 1), TR, (0.24, 0.24, 0.28, 1))]
    for i in range(10): house(i, -5.5 + 11.4 * i, *H[i % 4], i < 4)
    y = -12.0; S = [((0.52, 0.26, 0.20, 1), (0.24, 0.26, 0.34, 1), 7.6, 10.6), ((0.60, 0.46, 0.34, 1), (0.52, 0.16, 0.15, 1), 6.2, 7.6), ((0.46, 0.24, 0.20, 1), (0.20, 0.36, 0.28, 1), 8.6, 10.8), ((0.56, 0.34, 0.26, 1), (0.60, 0.44, 0.20, 1), 6.8, 8.0)]
    for i in range(16): c, aw, w, h = S[(i * 3 + i // 4) % 4]; shop(i, y, y + w, h, c, aw, i < 6); y += w + .02
    for i in range(9):
        post_lamp(f"LampW_{i}", -6.0, 1.2 + 13 * i, .0, 4.3); post_lamp(f"LampE_{i}", 5.9, 7.6 + 13 * i, .04, 4.3)
        tree(f"StreetTreeW_{i}", -5.8, 7.4 + 13 * i, 6.6 + .6 * (i % 3), 2.2, 0, (0.24, 0.32, 0.16, 1), seed=i); tree(f"StreetTreeE_{i}", 5.9, 1.4 + 13 * i, 6.0 + .5 * (i % 2), 1.9, 0, (0.26, 0.32, 0.17, 1), seed=i + 20); bx(f"TreePit_{i}", 5.2, 6.6, .7 + 13 * i, 2.1 + 13 * i, .03, .055, (0.26, 0.20, 0.15, 1)); make_lathe(f"Planter_{i}", (6.0, 4.6 + 13 * i, .04), [(0, 0), (.24, 0), (.34, .50), (.37, .50), (.37, .56), (.28, .56), (0, .50)], (0.42, 0.34, 0.30, 1), segments=16); ball(f"Planter_{i}_Green", 6.0, 4.6 + 13 * i, .78, .36, (0.26, 0.36, 0.18, 1), noise=.15, squash=.8, seed=i); bench(f"Bench_{i}", 9.5, 4.4 + 13 * i, .04, -math.pi / 2, (0.44, 0.28, 0.17, 1)) if i < 5 else None
    [ball(f"Leaf_{i}", -6.2 + 1.2 * math.sin(i * 2.1), 5.0 + 4 * math.sin(i * 1.3), .03, .05, (0.60, 0.44, 0.18, 1), squash=.25) for i in range(24)]
    placed(bike, (-6.42, 1.0, .01), yaw=.28, roll=-.12)
    for i, (x, y, yaw, c) in enumerate(((-3.4, 23, 0, (0.24, 0.30, 0.36, 1)), (3.4, 30, math.pi, (0.42, 0.18, 0.16, 1)), (3.4, 37, math.pi, (0.62, 0.62, 0.60, 1)), (-3.4, 41, 0, (0.40, 0.42, 0.34, 1)), (3.4, 52, math.pi, (0.28, 0.28, 0.32, 1)), (-3.4, 60, 0, (0.52, 0.46, 0.38, 1)), (3.4, 70, math.pi, (0.24, 0.32, 0.44, 1)), (3.4, -6.5, math.pi, (0.30, 0.40, 0.42, 1)))): car(f"Car_{i}", x, y, -.14, yaw, c)
    # the end of the street: the church
    C = (0.80, 0.78, 0.74, 1); bx("Church_Tower", -3.2, 3.2, 128, 134.4, -.4, 17, C); make_taper_cyl("Church_Spire", (0, 131.2, 25.5), 4.0, .06, 17, (0.28, 0.32, 0.38, 1), segments=8); bx("Church_Nave", -7, 7, 134.4, 156, -.4, 9, C); loft("Church_Roof", [[(-7.6, yy, 8.8), (0, yy, 15.5), (7.6, yy, 8.8)] for yy in (134.2, 156.5)], (0.28, 0.32, 0.38, 1)); [bx(f"Church_Opening_{i}", -.8, .8, 127.9, 128.05, z, z + 2.6, c) for i, (z, c) in enumerate(((0, (0.30, 0.18, 0.14, 1)), (7, LIT), (13, DARK)))]; [tree(f"ChurchTree_{i}", x, 122 + 3 * (i % 3), 10 + i % 3, 3.6, 0, (0.22, 0.28, 0.16, 1), seed=i) for i, x in enumerate((-20, -13, -7.5, 8, 14, 21))]
    # the cross street and what stands behind her
    bx("Cross", -70, 70, -21, -12, -.45, -.145, (0.33, 0.33, 0.36, 1)); bx("Walk_S", -70, 70, -23.6, -21, -.4, .04, (0.66, 0.62, 0.58, 1)); bx("Lawn_S", -70, 70, -30, -23.6, -.4, 0, G); bx("Side_W", -60, -23, -12, 118, -.42, -.01, G)
    def south():
        for k in range(5): house(20 + k, -17.1 + 11.4 * k + 5.7, *H[(k + 1) % 4], False)
    placed(south, (5.7, -37.5 + 0, 0), yaw=math.pi / 2); [post_lamp(f"LampS_{i}", -22 + 12 * i, -21.8, .04, 4.3) for i in range(5)]; [tree(f"SouthTree_{i}", -16 + 12 * i, -21.9, 6.5, 2.1, 0, (0.24, 0.32, 0.16, 1), seed=i + 50) for i in range(4)]; [tree(f"BackTree_{i}", -29 - 3 * (i % 3), -8 + 9 * i, 9 + i % 4, 3.6, 0, (0.20, 0.27, 0.15, 1), seed=i + 70) for i in range(13)]; [tree(f"SouthBack_{i}", -34 + 8.5 * i, -52 - 2 * (i % 3), 10, 3.8, 0, (0.20, 0.27, 0.15, 1), seed=i + 90) for i in range(9)]
    for i, (x0, x1, yy) in enumerate(((21, 34, -11.8), (36, 50, -11.8))): bx(f"CrossShop_{i}", x0, x1, yy, 6, -.4, 7, (0.50, 0.32, 0.26, 1)); [bx(f"CrossShop_{i}_Win_{k}", x0 + 1 + 2.4 * k, x0 + 2.4 + 2.4 * k, yy - .06, yy, .8, 2.8, LIT if k % 2 else DARK) for k in range(5)]
    out("esther_neighborhood", gamma=.7)


if __name__ == "__main__": main()
