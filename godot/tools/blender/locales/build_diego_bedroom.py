"""Diego's Bedroom — vol6 — Diego Ramos, at his grandmother Graciela's
house, 892 Ashberry Drive.

DRAFT 5 (2026-10-09, the overnight run): THE WRONG DRESSING. Drafts 1-4
made this "a shrine to the pitch" — jerseys and a scarf on the wall, a
Mexico flag, striker posters, a shelf of trophies, a soccer ball and
cleats. Nothing in vol6 says Diego plays; the prose says the opposite of
a shrine (ch0): "A photograph of Sam that he printed at the Walgreens
on Fifth, tucked into the corner of the mirror, which is the only
decoration in the room besides a periodic table he has had since seventh
grade and a calendar he stopped updating in March." And:
  "The bed has been slept in but not recently. The sheets are pushed to
   one side." · "On the floor near the desk there is an open duffel bag
   — the green one he has had since eighth grade, with the broken zipper
   on the front pocket ... The bag is half-packed. Three shirts, a phone
   charger, a pair of boots." · "On the desk: a water glass with a finger
   of water left in it. A textbook for a class he is not taking anymore."
   (ch0) · "He pulls the regular curtains in his bedroom — not the
   blackout ones, those are for the Saturday sleep" · "The clock on the
   dresser says three eleven." · "He writes at the small desk that has
   been his desk since he was nine ... He sets the envelope on the
   corner of the desk." (ch18) · "The fan, on the ceiling, clicks on the
   third rotation." (ch16) · "He has the laptop open." (ch23)
Rebuilt as that room, plain and specific: the twin bed with the sheets
pushed aside, the small desk (laptop, the water glass, the textbook, the
blue pen, the letter and its envelope on the corner), the dresser with
the clock and the mirror with SAM'S PHOTOGRAPH in its corner, the
periodic table, the calendar on March, the window's two curtains (the
blackout pair his mother drove up from San Antonio to install, and the
regular pair), the ceiling fan, the half-packed green duffel by the
desk, the closet, his door.
Coordinate frame: Blender Z-up. y=0 is the door (S) wall; the window is
in the N wall over the back yard. glTF export remaps to Godot (x, z, -y).

Draft 6 (pass 448, 2026-11-21): the blackout curtains DRAWN, as the view
`diego_bedroom_blackout` (build_window).

DRAFT 7 (2026-12-24, Andy: "the vol 6 prologue locales are going to need a
deeper build. they break too easily"): the room as the painter sees it, which
is shape alone. Everything in the prologue's list is itself now: the bed with
its sheet and blanket shoved to the wall side (real cloth, let fall:
_props/deep_ramos_cloth.py), the duffel an open canvas bag with handles, a
trailing strap, the front pocket's zip gone and hanging, three shirts and the
charger in it and the boots beside it; the glass a glass with a finger of
water; the print of Sam a print stuck in the mirror's corner; the periodic
table a sheet with curling corners whose cells are one relief; the calendar
left on March with the days struck off and then not. The walls get nothing
else to look at ("the only decoration in the room besides"): what fills the
room is USE: the closet stands open, half its hangers empty; washing, shoes, a
jacket on the chair, a shelf and a bookcase of school things, cords, vents.
  · The house is two storeys (ch 10 "He goes upstairs", ch 16, ch 18, ch 23):
    the window looks DOWN on the yard now, over the patio's low roof. Boyd
    knocks at this window in ch 9 ("heard a knock at his window"): the roof
    under it is where a man can stand.
  · The door stands open on the upstairs hall (_props/deep_ramos.make_upper_hall,
    the same hall behind Graciela's door).
  · The phone and its lit screen are in the night and blackout views only: in
    the prologue he has it with him (ch 6: "Diego unlocks the screen").
  · Out: the traffic wear, the chair stain, the flat rug.
Known: the blackout pair went up "in mid-July" (ch 10, ch 22) and the prologue
is early June; `diego_bedroom` is the view of both, so the pair hangs pushed
aside in both. A prologue view without it (Curtain_Blackout_*) is draft 8's.
Pictures the game lays (tools/meshy_roster.json): the chart, the calendar and
the print keep their old places to the millimetre, their relief lies behind
the pictures. The flat window painting of that list (diego_bedroom_window)
would hide the yard: it should go.

DRAFT 8 (2026-12-25): THE ROOM FOLLOWS ITS PAINTINGS. Andy had painted eight
angles over the simple set of draft 6, before the deep one of draft 7 was
ready. The paintings stay, so everything stands again where draft 6 had it, in
the form the painter gave it: a smooth plastered room with a tiled floor; the
bed with a board headboard, a white cover and the dark striped blanket over its
foot; the slatted chair, the plain table desk with its one drawer; the dresser
with the clock, two books and the dark-framed mirror over it; the door SHUT;
the closet with two pale planks, a gap with clothes in it, and one dark door
slid across; one pair of linen curtains each side of a sliding window. New,
because the paintings show it: the desert poster and four snapshots over the
bed, a pothos and a print leaning at the closet, a plant on the nightstand, a
second green bag with three books on it and metal cases behind, a jacket on a
hook by the door, the big striped rag rug. Moved: the calendar, to the N wall by
the window. Out, because no painting shows it: the bookcase, wall shelf, hook
rail, washing, hamper, backpack, papers, vents, wall boards, ceiling tiles, the
open door and the hall behind it. Where the paintings disagree is in
tools/splat/fixes/v6_diego_bedroom.json (boxes whose paint is not used).
  · The open bag of the text ("On the floor near the desk ... an open duffel bag")
    is the one on the rug, W of the chair, its boots at its S end; the markers
    shot_insert_duffel and shot_insert_boots look there now.
  · Outside: still upstairs (ch 9, ch 10). A block wall at the end of the yard,
    a low hipped house behind it, a taller one to the right, small trees: the
    skyline of painted angles 1 and 2. Painted angle 3 has the wall as from a
    ground floor: its panes are not used.
  · The blackout pair hangs behind the regular pair, out of sight, in the views
    that have it pushed aside; drawn in `diego_bedroom_blackout`.
  · What the paintings bring themselves (the floor's joints, the clock's digits)
    has a shape only in the views nobody painted.
  · Calendar_March has left the E wall: calendar_diego in tools/meshy_roster.json
    still names the old place (no picture of it exists yet).
Draft 9 targets: the REGULAR pair drawn for ch18; one blackout panel pulled back
as he opens it; the clock at 3:11 in ch18's painted room; Deck framing.
"""
import math
import os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, export_glb
from _props.objects import make_smartphone, make_laptop
from _props.structure import make_wall_with_openings, make_ceiling, make_crown_molding
from _props import deep_in as K
from _props import deep_ramos as R
from _props import deep_out as D

ROOM_W = 4.4; ROOM_D = 4.8; CEIL = 2.6   # draft 5 (2026-10-09): was 4.0 x 4.5
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10
PLASTER = (0.80, 0.73, 0.61, 1.0); STONE = (0.66, 0.60, 0.52, 1.0); TRIM = (0.68, 0.61, 0.52, 1.0)
TILE = (0.72, 0.52, 0.39, 1.0); GROUT = (0.54, 0.44, 0.36, 1.0)
WOOD = (0.58, 0.42, 0.28, 1.0); WOOD_DK = (0.50, 0.36, 0.25, 1.0); PALE = (0.74, 0.66, 0.56, 1.0)
LINEN = (0.72, 0.62, 0.50, 1.0); SHEET = (0.84, 0.79, 0.70, 1.0); CANVAS = (0.36, 0.40, 0.27, 1.0); METAL = (0.30, 0.30, 0.31, 1.0)
DOOR = (1.30, 1.085, 0.86, 2.17)          # shut in every painting, and 9 cm taller there than draft 6 had it
WIN = (0.0, 1.46, 1.60, 1.48)   # 2026-11-10 ("look at windows, if they are too small"): was 1.20 x 1.10, sill 0.95
CLOSET = (0.935, 1.055, 1.13, 2.11)
GROUND = -3.0                    # upstairs


def _part(name, make, xf=None):
    S = K.Solid(xf); make(S); return S.emit(name)


def _flat(name, axis, wall, out, us, zs, t, col):
    """a sheet on a wall in one piece, its colours side by side in one face (what lies a hair over it would flicker through it): us, zs the
    lines between its fields, along the wall and up; axis 'Y' a W or E wall at x = wall, 'X' a N or S one at y = wall; col(i, j)"""
    d = wall + out * t / 2; S = K.Solid(); S.sheet([[(d, u, z) if axis == 'Y' else (u, d, z) for z in zs] for u in us], t, col(0, 0), smooth=False, paint=col, under_paint=col); S.emit(name)


def _chart(name, axis, wall, out, yc, zc, w, h, east):
    """the table of the elements: 18 columns, 7 periods, the two rows under them; hydrogen stands at the left of whoever faces it"""
    us, zs = [-0.5], [-0.5]; paper = (0.80, 0.73, 0.65, 1.0)
    for c in range(18): us += [-0.46 + (c + 0.08) * 0.92 / 18, -0.46 + (c + 0.92) * 0.92 / 18]
    for r in range(10): zs += [-0.42 + (r + 0.08) * 0.84 / 10, -0.42 + (r + 0.92) * 0.84 / 10]
    us.append(0.5); zs.append(0.5)
    def cell(i, j):
        if east: i = 36 - i
        if i % 2 == 0 or j % 2 == 0: return paper
        c, r = (i - 1) // 2, 9 - (j - 1) // 2
        if r == 7 or (r == 0 and 0 < c < 17) or (r in (1, 2) and 1 < c < 12) or (r > 7 and not 2 <= c <= 15): return paper
        return ((0.76, 0.46, 0.35, 1.0) if c < 2 else (0.44, 0.56, 0.70, 1.0) if c < 12 else (0.52, 0.64, 0.46, 1.0) if c < 17 else (0.76, 0.46, 0.42, 1.0))
    _flat(name, axis, wall, out, [yc + u * w for u in us], [zc + z * h for z in zs], 0.012, cell)


def _calendar(name, axis, wall, out, u, z, w, h):
    """a picture over a month: seven columns, five weeks"""
    us = [u - w / 2, u - w / 2 + 0.014] + [u - w / 2 + 0.014 + (w - 0.028) * k / 7 for k in range(1, 7)] + [u + w / 2 - 0.014, u + w / 2]; zs = [z - h / 2, z - h / 2 + 0.03] + [z - h / 2 + 0.03 + h * 0.075 * k for k in range(1, 6)] + [z + 0.005, z + h / 2 - 0.016, z + h / 2]
    _flat(name, axis, wall, out, us, zs, 0.010, lambda i, j: (0.86, 0.83, 0.77, 1.0) if i in (0, 8) or j in (0, 6, 8) else (0.36, 0.42, 0.52, 1.0) if j == 7 else (0.80, 0.77, 0.72, 1.0) if (i + j) % 2 else (0.75, 0.72, 0.68, 1.0))


def build_shell():
    make_box("Floor_Slab", (0.0, ROOM_D / 2.0, -0.05), (ROOM_W + 0.4, ROOM_D + 0.4, 0.10), TILE)
    def joints(S):                                                       # tiles of 61 cm; their joints in the views nobody painted: the paintings bring their own
        for k in range(-3, 4): S.box((0.05 + 0.61 * k, ROOM_D / 2.0, 0.0), (0.009, ROOM_D, 0.004), GROUT)
        for k in range(8): S.box((0.0, 0.30 + 0.61 * k, 0.0), (ROOM_W, 0.009, 0.0044), GROUT)
    for nm in ("Floor_Joints__db_letter", "Floor_JointsN__diego_bedroom_night", "Floor_JointsB__diego_bedroom_blackout"): _part(nm, joints)
    pal = {"wall": PLASTER, "baseboard": STONE}
    for nm, anchor, ln, ax, sg, op in (("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', +1, [CLOSET]), ("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', -1, []),
                                       ("Wall_N", (0.0, ROOM_D, 0), ROOM_W + 0.4, 'X', -1, [WIN]), ("Wall_S", (0.0, 0.0, 0), ROOM_W + 0.4, 'X', +1, [DOOR])):
        make_wall_with_openings(nm, anchor, length=ln, height=CEIL, axis=ax, palette=pal, baseboard_face_sign=sg, openings=op)
    make_ceiling("Ceil", (0.0, ROOM_D / 2.0, CEIL), size_x=ROOM_W + 0.4, size_y=ROOM_D + 0.4, with_grid=False, with_stains=False, palette={"tile": (0.66, 0.60, 0.52, 1.0)})
    for nm, ax, length, wx, wy in [("Crown_W", 'Y', ROOM_D, XW, ROOM_D / 2.0), ("Crown_E", 'Y', ROOM_D, XE, ROOM_D / 2.0), ("Crown_N", 'X', ROOM_W, 0.0, YN), ("Crown_S", 'X', ROOM_W, 0.0, YS)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": TRIM})
    dx, dw, dh = DOOR[0], DOOR[2], DOOR[3]
    def leaf(S):                                                          # one long panel, as angles 4 and 8 have it
        S.box((dx, 0.0, dh / 2 + 0.004), (dw - 0.01, 0.045, dh - 0.012), PALE)
        for sx in (-1, 1): S.box((dx + sx * (dw / 2 - 0.065), 0.026, dh / 2), (0.11, 0.008, dh - 0.02), PALE, 0.002)
        for z, h in ((dh - 0.075, 0.13), (0.11, 0.20)): S.box((dx, 0.026, z), (dw - 0.24, 0.008, h), PALE, 0.002)
        S.box((dx, 0.0, -0.002), (dw, 0.16, 0.012), WOOD_DK)
    _part("Bedroom_Door_Leaf", leaf)
    _part("Bedroom_Door_Knob", lambda S: S.lathe((dx - 0.32, 0.028, 0.985), [(0.0, 0.0), (0.030, 0.0), (0.030, 0.006), (0.011, 0.012), (0.011, 0.030), (0.027, 0.040), (0.030, 0.054), (0.022, 0.066), (0.0, 0.070)], K.BRASS, 16, 'Y', True))
    for nm, x in (("A", dx - dw / 2.0 - 0.045), ("B", dx + dw / 2.0 + 0.045)): make_box(f"Bedroom_Door_Casing_{nm}", (x, YS + 0.011, (dh + 0.09) / 2.0), (0.09, 0.022, dh + 0.09), PALE)
    make_box("Bedroom_Door_Casing_Head", (dx, YS + 0.011, dh + 0.045), (dw, 0.022, 0.09), PALE)
    _part("Switch_Door", lambda S: (S.box((dx + 0.617, YS + 0.004, 1.235), (0.078, 0.008, 0.125), (0.80, 0.76, 0.68, 1.0), 0.002), S.box((dx + 0.617, YS + 0.011, 1.235), (0.014, 0.012, 0.030), (0.86, 0.82, 0.74, 1.0), 0.002)))
    for nm, x, y, s in (("Outlet_Desk", XE, 2.360, -1), ("Outlet_Bed", XW, 4.140, 1)):
        _part(nm, lambda S: (S.box((x + s * 0.004, y, 0.31), (0.008, 0.078, 0.125), (0.80, 0.76, 0.68, 1.0), 0.002), [S.box((x + s * 0.009, y, 0.31 + d), (0.004, 0.034, 0.030), (0.62, 0.58, 0.52, 1.0), 0.001) for d in (-0.028, 0.028)]))
    # the jacket on its hook, between the door's casing and the corner (angles 6 and 8)
    def jacket(S):
        S.box((1.942, YS + 0.008, 1.165), (0.045, 0.016, 0.06), METAL, 0.003); S.tube([(1.942, YS + 0.01, 1.155), (1.942, YS + 0.055, 1.145), (1.942, YS + 0.070, 1.170)], 0.008, METAL, 6)
        S.limb([(1.940, YS + 0.040, 1.145), (1.932, YS + 0.052, 1.05), (1.918, YS + 0.058, 0.88), (1.902, YS + 0.060, 0.68), (1.890, YS + 0.060, 0.48), (1.880, YS + 0.056, 0.26)], [(0.022, 0.022), (0.046, 0.034), (0.066, 0.042), (0.080, 0.046), (0.088, 0.046), (0.084, 0.042)], CANVAS, 14, (0, 1, 0), True, 0.08, random.Random(2))
    _part("Door_Jacket", jacket)


def build_window():
    """The window over the back yard: a metal slider, its stool and apron; the REGULAR curtains each side of it on their
    rod, the BLACKOUT pair pushed aside behind them ("not the blackout ones, those are for the Saturday sleep")."""
    wx, wz, ww, wh = WIN; z0, z1 = wz - wh / 2, wz + wh / 2
    def frame(S):
        for sx in (-1, 1): S.box((sx * (ww / 2 - 0.0175), ROOM_D, wz), (0.035, 0.204, wh), METAL)
        S.box((0, ROOM_D, z1 - 0.0325), (ww - 0.07, 0.204, 0.065), METAL); S.box((0, ROOM_D, z0 + 0.030), (ww - 0.07, 0.204, 0.060), METAL)
    _part("Window_Frame", frame)
    def sash(S):                                                          # two sashes that slide past each other, meeting in the middle
        for x0, x1, y in ((-ww / 2 + 0.03, 0.022, ROOM_D + 0.012), (-0.022, ww / 2 - 0.03, ROOM_D - 0.022)):
            for x in (x0 + 0.018, x1 - 0.018): S.box((x, y, wz), (0.036, 0.030, wh - 0.12), METAL)
            for z in (z0 + 0.075, z1 - 0.080): S.box(((x0 + x1) / 2, y, z), (x1 - x0 - 0.07, 0.028, 0.032), METAL)
        S.box((-0.004, ROOM_D - 0.043, 1.52), (0.020, 0.014, 0.070), K._tint(METAL, 0.7), 0.003)
    _part("Window_Sash", sash)
    make_box("Window_Glass", (0, ROOM_D - 0.004, wz), (ww - 0.10, 0.006, wh - 0.16), (0.62, 0.70, 0.78, 0.35))
    def trim(S):
        S.box((0, YN - 0.05, z0 + 0.018), (ww + 0.16, 0.13, 0.034), TRIM, 0.006); S.box((0, YN - 0.010, z0 - 0.060), (ww + 0.10, 0.020, 0.105), TRIM, 0.003)
        for sx in (-1, 1): S.box((sx * (ww / 2 + 0.045), YN - 0.009, wz + 0.02), (0.09, 0.018, wh), TRIM, 0.003)
        S.box((0, YN - 0.011, z1 + 0.085), (ww + 0.18, 0.022, 0.17), TRIM, 0.003)
    _part("Window_Stool", trim)
    iron, dark = (0.13, 0.12, 0.12, 1.0), (0.16, 0.18, 0.24, 1.0)
    top = 2.388
    R.make_rod("Curtain_Regular_Rod", 0.0, YN, '-Y', half=1.165, z=top, off=0.280, col=iron, rings=[s * (0.42 + 0.085 * k) for s in (-1, 1) for k in range(7)])
    R.make_rod("Curtain_Blackout_Rod", 0.0, YN, '-Y', half=1.00, z=top, off=0.185, col=iron)
    for sgn, a, b, zb in ((-1, 0.99, 0.335, 0.42), (+1, 1.035, 0.365, 0.275)):
        R.make_folds(f"Curtain_Regular_Panel_{sgn:+d}", 0.0, YN, '-Y', u0=-sgn * a, u1=-sgn * b, z_top=top - 0.012, z_bot=zb, off=0.280, col=LINEN, folds=8, deep=0.034, seed=7 + sgn, flare=.20, wander=.010)
        R.make_folds(f"Curtain_Blackout_Panel_{sgn:+d}", 0.0, YN, '-Y', u0=-sgn * 0.94, u1=-sgn * 0.52, z_top=top - 0.012, z_bot=zb + 0.03, off=0.185, col=dark, folds=6, deep=0.022, seed=3 + sgn, flare=.10, wander=.004)
    import bpy
    for sgn, a, b, zb, fa, fb in ((-1, 0.99, 0.335, 0.42, 0.0, 0.045), (+1, 1.035, 0.365, 0.275, 0.035, 0.070)):      # they open a little toward the hem
        for v in bpy.data.objects[f"Curtain_Regular_Panel_{sgn:+d}"].data.vertices:
            q = max(0.0, (top - v.co.z) / (top - zb)); t = (a - abs(v.co.x)) / (a - b); v.co.x += sgn * q * (fa * (1 - t) - fb * t)
    # (pass 448, 2026-11-21) THE BLACKOUT PAIR DRAWN, the view `diego_bedroom_blackout`. "The blackout curtains are drawn.
    # The room is dark." (ch16) · "the dark of any room at any hour" (ch10) · "keeping his bedroom in the kind of dark that
    # has no relation to the hour" (ch23). The pushed-aside pair leaves this view by the preset's `strip`
    # (Curtain_Blackout_Panel / _TieBack); the regular pair hangs in front of it as before.
    from _props.view_tags import Views
    V = Views("db", {"b": "diego_bedroom_blackout"})
    for sgn in (-1, +1):
        R.make_folds(f"Curtain_BlackDrawn_{'W' if sgn < 0 else 'E'}" + V.tag("b"), 0.0, YN, '-Y', u0=-sgn * 0.98, u1=sgn * 0.02, z_top=top - 0.012, z_bot=0.33, off=0.185, col=dark, folds=9, deep=0.026, seed=13 + sgn, flare=.10)
    V.check()


def _tree(T, x, y, h, spread, seed):
    """a small tree in full leaf, its crown a few round masses: from upstairs nobody counts leaves, and paint lies well on it"""
    r = random.Random(seed); T.tube([(x, y, GROUND - 0.1), (x + 0.05, y, GROUND + h * 0.35), (x, y + 0.04, GROUND + h * 0.62)], [0.10, 0.075, 0.05], (0.36, 0.30, 0.24, 1.0), 6)
    for k in range(8):
        a = k * 2.399; q = 0.0 if k == 0 else 0.55 * (k / 7.0) ** 0.5; R_ = spread * (0.30 if k == 0 else r.uniform(0.17, 0.24)); cx, cy = x + spread * q * math.cos(a) * 0.62, y + spread * q * math.sin(a) * 0.62; cz = GROUND + h * (0.68 if k == 0 else r.uniform(0.50, 0.86)); cz = min(cz, GROUND + h - R_ * 0.85)
        n, m = 10, 7; ph = r.uniform(0, 6.28); V, F = [], []
        for i in range(m):
            t = math.pi * (i + 0.5) / m
            for j in range(n): u = 2 * math.pi * j / n; w = R_ * (1 + 0.07 * math.sin(3 * u + ph + i) + 0.05 * math.sin(5 * u - i)); V.append((cx + w * math.sin(t) * math.cos(u), cy + w * math.sin(t) * math.sin(u), cz + 0.85 * w * math.cos(t)))
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m - 1) for j in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))[::-1]]
        T.solid(V, F, [D.dim((0.32, 0.38, 0.22, 1.0), r.uniform(0.88, 1.12))] * len(F), True)


def build_outside():
    """what the paintings have past the glass, from upstairs: the porch roof, the yard, a block wall, a low hipped house over it,
    a taller one to the right, small trees; and on past them, for whoever leans to the glass"""
    P = lambda q: (q[0], ROOM_D + q[1], GROUND + q[2]); v_wall = 18.8; block = (0.70, 0.58, 0.48, 1.0)
    B = D.Shape(P)
    B.box(-150, 150, .10 - .35, 160, -.30, -.02, D.dim(D.GRASS, .92)); B.box(-3.2, 3.2, .10, 3.6, -.12, .05, D.CONCRETE)
    B.box(-70, 70, v_wall, v_wall + .20, -.2, 1.88, block); B.box(-70, 70, v_wall - .03, v_wall + .23, 1.88, 1.95, D.dim(block, 1.12))
    for u in range(-12, 13): B.box(u * 3.6 - .22, u * 3.6 + .22, v_wall - .07, v_wall + .27, -.2, 2.02, D.dim(block, 1.05))
    for sg in (-1, 1): B.box(sg * 13.0 - .1, sg * 13.0 + .1, .10, v_wall, -.2, 1.90, block)
    B.emit("View_N_Ground")
    ang = 90.0
    D.make_town_house("View_N_House_0", -10.2, ROOM_D + 32.5, -90.0, w=8.6, d=7.0, stories=1, roof_kind='hip', garage=None, z0=GROUND, seed=3, detail=1, yard=False)
    D.make_town_house("View_N_House_1", 6.6, ROOM_D + 32.5, -90.0, w=11.0, d=8.0, stories=2, roof_kind='gable', garage='L', z0=GROUND - 1.2, seed=5, detail=1, yard=False)
    D.make_roofs_far("View_N_Roofs", [(u, ROOM_D + v, -90.0, t, 'front') for u, v, t in ((-28, 33, 0), (25, 33, 0), (-46, 34, 0), (43, 34, 0), (-19, 58, 0), (0, 60, 0), (18, 58, 0), (36, 60, 0), (-38, 60, 0))], z0=GROUND, seed=8)
    T = D.Shape()
    for i, (x, y, h, sp) in enumerate(((-13.6, 27.0, 3.9, 3.6), (-5.4, 27.0, 4.1, 3.6), (1.9, 13.6, 5.5, 2.6), (3.6, 15.5, 4.8, 3.2), (-1.0, 26.5, 3.6, 3.4), (10.5, 26.0, 4.6, 4.2), (-19.0, 26.0, 4.4, 4.4), (17.5, 20.0, 5.0, 4.6), (-10.8, 13.0, 5.0, 4.6))):
        _tree(T, x, y, h, sp, 31 + i)
    D.make_shrub_bed('', (12.0, ROOM_D + v_wall - .2), (-6.0, ROOM_D + v_wall - .2), depth=1.0, z0=GROUND, seed=4, out=(0, -1), S=T, tall=.9, detail=0)
    T.emit("View_N_Trees")
    F = D.Shape()
    D.make_treeline_far('', (-80, ROOM_D + 76), (80, ROOM_D + 76), 4.8, z0=GROUND, seed=51, S=F); D.make_treeline_far('', (78, ROOM_D + 76), (78, 4), 5.0, z0=GROUND, seed=52, S=F); D.make_treeline_far('', (-78, 4), (-78, ROOM_D + 76), 5.0, z0=GROUND, seed=53, S=F)
    F.emit("View_N_Treeline")
    D._own_wall(P, "View_N", (WIN[2], WIN[3], WIN[1]), .10, -GROUND, 2.55 - GROUND, True, 11)


def build_ceiling():
    """"The fan, on the ceiling, clicks on the third rotation." Four blades, where draft 6 had them."""
    fx, fy = 0.0, 2.5; bronze = (0.36, 0.28, 0.19, 1.0)
    def body(S):
        S.lathe((fx, fy, CEIL - 0.085), [(0.0, 0.0), (0.030, 0.0), (0.075, 0.035), (0.080, 0.085), (0.0, 0.085)], bronze, 18, 'Z', True); S.lathe((fx, fy, 2.27), [(0.0, 0.0), (0.016, 0.0), (0.016, 0.26), (0.0, 0.26)], bronze, 10)
        S.lathe((fx, fy, 2.150), [(0.0, 0.0), (0.060, 0.0), (0.084, 0.020), (0.088, 0.040), (0.118, 0.044), (0.130, 0.056), (0.130, 0.118), (0.112, 0.134), (0.0, 0.138)], bronze, 24)
        for k in range(4): a = math.radians(k * 90.0 + 20.0); S.box((fx + 0.155 * math.cos(a), fy + 0.155 * math.sin(a), 2.222), (0.09, 0.05, 0.012), bronze, 0.002, a)
    _part("Fan_Motor", body)
    for k in range(4):
        a = math.radians(k * 90.0 + 20.0); S = K.Solid(K.frame_yaw(fx, fy, a)); w = 0.065
        S.prism([(0.145, -0.045), (0.24, -w), (0.665, -w), (0.70, -w + 0.02), (0.70, w - 0.02), (0.665, w), (0.24, w), (0.145, 0.045)], 2.221, 2.239, WOOD_DK); S.emit(f"Fan_Blade_{k}")
    _part("Fan_Pull", lambda S: (S.tube([(fx + 0.06, fy, 2.155), (fx + 0.06, fy, 1.985)], 0.0055, K.BRASS, 6), S.lathe((fx + 0.06, fy, 1.950), [(0.0, 0.0), (0.013, 0.002), (0.013, 0.026), (0.006, 0.036), (0.0, 0.036)], K.BRASS, 10)))


def _wave(*q): return sum(a * math.sin(f * t + p) for a, f, t, p in q)


def _cover(name, x0, x1, hem_s, hem_n, top, y0, y1, th, col, *, n=36, ruck=0.012, seed=1, foot=None, paint=None, out=0.060):
    """a cover laid over the mattress: down the S side to hem_s(t), across at top(t, y), down the N side to hem_n(t); t 0 at the
    head, 1 at the foot; x0(y) where it begins; foot: how low its last hand's breadth turns down behind the footboard"""
    ph = [random.Random(seed).uniform(0, 6.28) for _ in range(6)]; P = []
    for i in range(n + 1):
        t = i / n; row = []; zt = lambda y: top(t, y) + ruck * _wave((1.0, 21, t, 5 * y + ph[0]), (0.7, 34, t, -7 * y + ph[1]), (0.6, 9, t, 11 * y + ph[2]))
        dn = 0.0 if foot is None or t < 0.93 else (t - 0.93) / 0.07 * foot
        def pt(y, z): xx = x0(y); return (xx + (x1 - xx) * t, y, z - dn)
        hs, hn, e = hem_s(t), hem_n(t), 0.060
        for k in range(6): u = k / 5; z = hs + (zt(y0) - e - hs) * u; row.append(pt(y0 - (0.020 + 0.014 * math.sin(38 * t + ph[3]) * (1 - u)), z) if hs < zt(y0) - e else pt(y0 - 0.01, zt(y0) - e))
        row.append(pt(y0 + 0.008, zt(y0) - 0.044))
        for k in range(15): y = y0 + 0.030 + (y1 - y0 - 0.06) * k / 14; h = abs(2 * k / 14 - 1); row.append(pt(y, zt(y) - 0.030 * h ** 5))
        row.append(pt(y1 - 0.008, zt(y1) - 0.044))
        for k in range(8):                                                 # and out over the bed's rail
            u = 1 - k / 7; z = hn + (zt(y1) - e - hn) * u; row.append(pt(y1 + out * (0.45 + 0.55 * min(1.0, (1 - u) * 2.2)) + 0.012 * math.sin(30 * t + ph[4]) * (1 - u), z))
        P.append(row)
    S = K.Solid(); S.sheet(P, th, col, paint=paint); S.emit(name)


def build_bed():
    """The twin bed, head to the W wall, the sheets pushed to one side."""
    foot, head = -0.070, -2.055; ys, yn = 2.545, 3.560
    def frame(S):
        for y in (ys, yn): S.box((foot, y, 0.220), (0.085, 0.085, 0.440), WOOD, 0.006)
        S.box((foot, (ys + yn) / 2, 0.318), (0.045, yn - ys - 0.08, 0.205), WOOD, 0.004)
        for y in (ys - 0.012, yn + 0.012): S.box(((foot + head) / 2, y, 0.330), (foot - head - 0.08, 0.045, 0.190), WOOD, 0.004)
        for y in (2.420, 3.505): S.box((head, y, 0.532), (0.075, 0.080, 1.064), WOOD, 0.006)
        S.box((head - 0.004, 2.962, 0.735), (0.040, 1.01, 0.61), WOOD); S.box((head, 2.962, 1.035), (0.055, 1.01, 0.045), WOOD, 0.004)
        S.box(((foot + head) / 2, 3.04, 0.350), (1.90, 0.95, 0.030), K._tint(WOOD, 0.8))
    _part("Bed_Frame", frame)
    _part("Bed_Mattress", lambda S: S.box((-1.100, 3.050, 0.462), (1.78, 0.890, 0.215), SHEET, 0.050))
    rng = random.Random(6)
    _part("Bed_Pillows", lambda S: (K._pillow(S, -1.84, 2.84, 0.560, 0.36, 0.56, 0.16, rng, SHEET, 0.15, 0.10), K._pillow(S, -1.74, 3.15, 0.580, 0.50, 0.84, 0.20, rng, K._tint(SHEET, 1.04), 0.15, -0.16)))
    _cover("Bed_Sheet_Pushed", lambda y: -1.58, -0.74, lambda t: 0.415, lambda t: 0.44 - 0.24 * min(1.0, t * 1.5), lambda t, y: 0.612 + 0.014 * math.sin(3.1 * t) + 0.012 * (y - 2.6), 2.595, 3.530, 0.010, SHEET, ruck=0.007, seed=5, out=0.075)
    _cover("Bed_Blanket_Pushed", lambda y: -0.80 - 0.19 * (y - 2.55), -0.128, lambda t: 0.420, lambda t: 0.10 + 0.20 * max(0.0, t - 0.55) / 0.45, lambda t, y: 0.630 + 0.036 * math.sin(math.pi * min(1.0, 0.15 + t)) * (1 - ((y - 3.05) / 0.62) ** 2) + 0.050 * (y - 2.6) - 0.075 * max(0.0, t - 0.60) / 0.4 * max(0.0, 2.95 - y) / 0.35, 2.585, 3.545, 0.016, (0.22, 0.25, 0.36, 1.0), n=34, ruck=0.008, seed=9, foot=0.24, out=0.086,
           paint=lambda i, j: {0: (0.54, 0.48, 0.42, 1.0), 3: (0.16, 0.18, 0.27, 1.0)}.get(i % 6, (0.22, 0.25, 0.36, 1.0)))
    # the nightstand on the far side: one drawer over a cupboard door
    nx0, nx1, ny0, ny1, nz = XW, -1.650, 3.640, 3.985, 0.565; ny = (ny0 + ny1) / 2
    def stand(S):
        S.box(((nx0 + nx1 - 0.02) / 2, ny, 0.285), (nx1 - nx0 - 0.02, ny1 - ny0 - 0.03, 0.50), WOOD_DK); S.box(((nx0 + nx1) / 2, ny, nz - 0.015), (nx1 - nx0, ny1 - ny0, 0.030), WOOD_DK, 0.004)
        for y in (ny0 + 0.030, ny1 - 0.030): S.box((nx1 - 0.030, y, (nz - 0.03) / 2), (0.040, 0.036, nz - 0.03), WOOD_DK, 0.003); S.box((nx0 + 0.030, y, 0.10), (0.040, 0.036, 0.20), WOOD_DK, 0.003)
        S.box((nx1 - 0.017, ny, 0.465), (0.012, ny1 - ny0 - 0.10, 0.100), WOOD_DK, 0.002); S.box((nx1 - 0.017, ny, 0.235), (0.012, ny1 - ny0 - 0.10, 0.320), WOOD_DK, 0.002)
        S.box((nx1 - 0.004, ny, 0.470), (0.014, 0.055, 0.012), K.BRASS, 0.002); S.box((nx1 - 0.004, ny - 0.095, 0.285), (0.014, 0.012, 0.060), K.BRASS, 0.002)
    _part("Nightstand", stand)
    def things(S):
        S.box((-1.955, 3.735, nz + 0.010), (0.135, 0.105, 0.020), (0.66, 0.64, 0.58, 1.0), 0.003)
    _part("Nightstand_Things", things)
    def plant(S):                                                         # angle 1's: a pot on the back of it, leaves over its edge
        px, py = -1.850, 3.905; r = random.Random(8)
        S.lathe((px, py, nz), [(0.0, 0.0), (0.056, 0.0), (0.074, 0.120), (0.080, 0.122), (0.080, 0.150), (0.068, 0.150), (0.064, 0.130), (0.0, 0.130)], (0.55, 0.42, 0.32, 1.0), 16)
        for k in range(66):
            a = k * 2.399; u = r.random(); el = -0.35 + 1.75 * u; q = 0.60 + 0.40 * r.random(); rx = 0.205 * q * math.cos(el); c = (px + 0.045 + rx * math.cos(a), py + 0.01 + rx * math.sin(a) * 0.95, nz + 0.36 + 0.31 * q * math.sin(el) - 0.05 * (el < 0))
            if c[0] < XW + 0.03: c = (XW + 0.03, c[1], c[2])
            if c[2] < nz + 0.19: continue
            K._leaf(S, c, a, 0.5 * math.sin(el) - 0.35, r.uniform(0.10, 0.15), r, (0.24, 0.32, 0.16, 1.0))
            if k % 4 == 0: S.tube([(px + 0.04 * math.cos(a), py + 0.04 * math.sin(a), nz + 0.13), ((px + c[0]) / 2, (py + c[1]) / 2, (nz + 0.16 + c[2]) / 2 + 0.03), c], 0.005, (0.30, 0.34, 0.18, 1.0), 5)
        S.lathe((px + 0.03, py, nz + 0.13), [(0.0, 0.0), (0.09, 0.03), (0.15, 0.13), (0.16, 0.27), (0.12, 0.42), (0.0, 0.50)], (0.20, 0.27, 0.14, 1.0), 12, 'Z', True)
    _part("Nightstand_Plant", plant)
    # (pass 96) the phone itself, face up ("His phone, on the nightstand, has not vibrated"): ch10's view and ch22 Sunday's
    import bpy
    for v in ("diego_bedroom_blackout", "diego_bedroom_night"):
        make_smartphone("Nightstand_Phone", -1.712, 3.745, nz - 0.004, state="lock", along="Y", w=0.075, l=0.150)
        for o in [o for o in bpy.data.objects if o.name.startswith("Nightstand_Phone") and "__" not in o.name]: o.name = ("Nightstand_PhoneN" if v.endswith("night") else "Nightstand_Phone") + o.name[len("Nightstand_Phone"):].replace(".", "_") + "__" + v


def build_desk():
    """"the small desk that has been his desk since he was nine", on the
    E wall: the laptop, the water glass with a finger of water, the
    textbook for a class he is not taking anymore, the blue pen, the
    letter and its envelope on the corner, a lamp."""
    dx, dy, dz = XE - 0.27, 2.95, 0.72; x0, x1, y0, y1 = 1.532, XE, 2.442, 3.482
    def desk(S):
        S.box(((x0 + x1) / 2, (y0 + y1) / 2, dz - 0.0165), (x1 - x0, y1 - y0, 0.033), WOOD, 0.004)
        for x in (x0 + 0.042, x1 - 0.042):
            for y in (y0 + 0.042, y1 - 0.042): S.box((x, y, (dz - 0.03) / 2), (0.054, 0.054, dz - 0.03), WOOD, 0.003)
        for x in (x0 + 0.034, x1 - 0.030): S.box((x, (y0 + y1) / 2, dz - 0.083), (0.020, y1 - y0 - 0.13, 0.100), WOOD)
        for y in (y0 + 0.034, y1 - 0.034): S.box(((x0 + x1) / 2, y, dz - 0.083), (x1 - x0 - 0.13, 0.020, 0.100), WOOD)
    _part("Desk_Top", desk)
    _part("Desk_Drawer_Front", lambda S: (S.box((x0 + 0.021, 2.800, dz - 0.082), (0.014, 0.440, 0.078), WOOD, 0.003), S.box((x0 + 0.10, 2.80, dz - 0.085), (0.14, 0.40, 0.06), WOOD_DK), S.lathe((x0 + 0.015, 2.815, dz - 0.082), [(0.0, 0.0), (0.007, 0.0), (0.007, -0.010), (0.014, -0.016), (0.014, -0.022), (0.0, -0.026)], K.IRON, 10, 'X')))
    # his chair: four slats, square legs, a rail round them; its place is draft 6's
    cx, cy = dx - 0.58, dy; f = K.frame_yaw(cx, cy, -math.pi / 2.0); hw = 0.20
    def chair(S):
        for u in (-1, 1):
            S.box((u * (hw - 0.024), hw - 0.026, 0.208), (0.042, 0.042, 0.416), WOOD, 0.003)
            q = [(-hw + 0.028, 0.0), (-hw + 0.030, 0.44), (-hw + 0.003, 0.938)]                      # the back posts run from the floor to the top rail, raked over the seat
            for (v0, a), (v1, b) in zip(q, q[1:]): S.convex([(u * (hw - 0.024) + sx * 0.021, v + sy * 0.021, z) for v, z in ((v0, a), (v1, b)) for sy in (-1, 1) for sx in (-1, 1)], [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]], WOOD)
        for u in (-1, 1): S.box((u * (hw - 0.024), 0.0, 0.180), (0.024, 2 * hw - 0.09, 0.030), WOOD, 0.002)
        for v in (-1, 1): S.box((0.0, v * (hw - 0.026), 0.225 if v > 0 else 0.180), (2 * hw - 0.09, 0.024, 0.030), WOOD, 0.002); S.box((0.0, v * (hw - 0.030), 0.390), (2 * hw - 0.09, 0.022, 0.050), WOOD)
        for u in (-1, 1): S.box((u * (hw - 0.026), 0.0, 0.390), (0.022, 2 * hw - 0.09, 0.050), WOOD)
        S.box((0.0, 0.012, 0.432), (0.420, 0.400, 0.032), WOOD, 0.006)
        rake = lambda z: -hw + 0.030 - 0.026 * (z - 0.44) / 0.485
        S.box((0.0, rake(0.882), 0.882), (2 * hw - 0.086, 0.028, 0.096), WOOD, 0.004, roll=0.054); S.box((0.0, rake(0.525), 0.525), (2 * hw - 0.086, 0.026, 0.042), WOOD, 0.003, roll=0.054)
        for k in range(5): S.box(((k - 2) * 0.062, rake(0.69), 0.690), (0.024, 0.014, 0.300), WOOD, 0.002, roll=0.054)
    _part("Desk_Chair", chair, f)
    # (pass 459) a laptop — keys, trackpad, a lit page — not two dark slabs
    make_laptop("Laptop", dx - 0.04, dy - 0.05, dz, yaw=-1.5708, w=0.30, d=0.22, body=(0.42, 0.40, 0.38, 1.0), screen="doc")
    def lower(S):
        g = (0.22, 0.34, 0.30, 1.0); xf = K.frame_yaw(1.850, 3.285, 0.10); c = xf((0, 0, 0)); S.box((c[0], c[1], dz + 0.0185), (0.196, 0.296, 0.030), K.PAPER, 0, 0.10)
        for z in (0.0025, 0.0345): S.box((c[0], c[1], dz + z), (0.206, 0.306, 0.005), g, 0.001, 0.10)
        s = xf((-0.100, 0, 0)); S.box((s[0], s[1], dz + 0.0185), (0.006, 0.306, 0.036), g, 0.002, 0.10)
    _part("Desk_Book", lower)
    def upper(S):
        g = (0.20, 0.36, 0.34, 1.0); xf = K.frame_yaw(1.862, 3.290, 0.16); c = xf((0, 0, 0)); z = dz + 0.037; S.box((c[0], c[1], z + 0.0185), (0.190, 0.272, 0.030), K.PAPER, 0, 0.16)
        for q in (0.0025, 0.0345): S.box((c[0], c[1], z + q), (0.200, 0.282, 0.005), g, 0.001, 0.16)
        s = xf((-0.097, 0, 0)); S.box((s[0], s[1], z + 0.0185), (0.006, 0.282, 0.036), g, 0.002, 0.16)
    _part("Textbook", upper)
    R.make_tumbler("Water_Glass", 1.675, 3.335, dz, r=0.036, h=0.115)
    # the notebook of angle 6; not in the letter's views, whose page and envelope lie there
    def note(S):
        S.box((1.885, 2.600, dz + 0.010), (0.255, 0.180, 0.020), (0.52, 0.42, 0.30, 1.0), 0.002, 0.18); S.box((1.880, 2.604, dz + 0.025), (0.235, 0.168, 0.010), (0.88, 0.85, 0.78, 1.0), 0.001, 0.18); S.box((1.905, 2.590, dz + 0.034), (0.140, 0.009, 0.008), (0.10, 0.10, 0.12, 1.0), 0.002, 0.10)
    for v in ("diego_bedroom", "diego_bedroom_night", "diego_bedroom_blackout"): _part("Desk_Note_%s__%s" % (v[14:16] or 'd', v), note)
    # (pass 581) the letter is ch18's ("At three forty-five he writes the letter to his
    # father") and ch23 Sunday's ("He writes the second letter"): the page and its lines are
    # those two views' (db_letter); the envelope is ch18's; the pen stays
    make_box("Letter_Paper__db_letter", (dx - 0.13, dy - 0.32, dz + 0.001), (0.21, 0.28, 0.002), (0.96, 0.96, 0.94, 1.0))
    # "The letter is fourteen lines." — in the blue pen
    for k in range(14):
        ln = 0.15 - 0.05 * ((k * 7) % 3) / 2.0 if k not in (0, 13) else 0.06
        make_box(f"Letter_Line_{k}__db_letter", (dx - 0.13 - (0.15 - ln) / 2.0, dy - 0.40 + k * 0.016, dz + 0.0025), (ln, 0.004, 0.0005), (0.24, 0.30, 0.56, 1.0))
    def pen(S):
        x = dx - 0.02 - 0.075; S.lathe((x, dy - 0.45, dz + 0.0085), [(0.0, 0.0), (0.0022, 0.0), (0.0058, 0.014), (0.0062, 0.090), (0.0066, 0.092), (0.0066, 0.138), (0.0, 0.142)], (0.18, 0.26, 0.62, 1.0), 10, 'Y')
    _part("Blue_Pen", pen)
    make_box("Letter_Envelope__diego_bedroom_letter", (dx + 0.17, dy - 0.42, dz + 0.0025), (0.22, 0.11, 0.005), (0.94, 0.93, 0.90, 1.0))
    def lamp(S):
        bronze = (0.20, 0.15, 0.12, 1.0); x, y = 1.945, 3.072
        S.lathe((x, y, dz), [(0.0, 0.0), (0.072, 0.0), (0.074, 0.010), (0.052, 0.024), (0.022, 0.038), (0.014, 0.060), (0.014, 0.300), (0.0, 0.300)], bronze, 18, 'Z', True)
        S.lathe((x, y, 0.975), [(0.160, 0.0), (0.110, 0.130), (0.0, 0.130), (0.0, 0.126), (0.105, 0.126), (0.155, 0.0)], (0.76, 0.68, 0.56, 1.0), 24, 'Z', True); S.lathe((x, y, 1.105), [(0.0, 0.0), (0.008, 0.0), (0.010, 0.012), (0.0, 0.020)], bronze, 8)
    _part("Lamp", lamp)
    # THE PERIODIC TABLE "he has had since seventh grade", over the desk
    _chart("Periodic_Table", 'Y', XE, -1, dy + 0.012, 1.595, 0.95, 0.65, True)
    # the calendar he stopped updating in March: between the window and the corner (angles 1, 2 and 3; angles 4 and 6 have it by the door, that paint is not used)
    _calendar("Calendar_March", 'X', YN, -1, 1.655, 1.495, 0.365, 0.710)
    # over the bed: the desert poster and four snapshots. (Angles 1, 5 and 8 have the chart a second time beside them, y 3.0 to 4.2: no
    # shape for it here, "a periodic table" is one; that paint lies on the bare wall, or goes when the pictures are mended)
    _flat("Poster_Desert", 'Y', XW, +1, [2.112, 2.128, 2.852, 2.868], [1.588, 1.604, 1.740, 1.900, 1.990, 2.197, 2.213], 0.012, lambda i, j: (0.82, 0.78, 0.72, 1.0) if i != 1 or j in (0, 5) else ((0.52, 0.42, 0.32, 1.0), (0.44, 0.36, 0.28, 1.0), (0.34, 0.28, 0.30, 1.0), (0.36, 0.42, 0.52, 1.0))[j - 1])
    for k, (y, z, w, h) in enumerate(((2.275, 1.402, 0.185, 0.245), (2.465, 1.306, 0.185, 0.232), (2.545, 1.480, 0.095, 0.112), (2.678, 1.372, 0.135, 0.215))):
        _flat(f"Snapshot_{k}", 'Y', XW, +1, [y - w / 2, y - w * 0.43, y + w * 0.43, y + w / 2], [z - h / 2, z - h * 0.32, z + h * 0.05, z + h * 0.44, z + h / 2], 0.010, lambda i, j: (0.84, 0.80, 0.74, 1.0) if i != 1 or j in (0, 3) else (0.22, 0.22, 0.30, 1.0) if j == 1 else (0.42, 0.42, 0.54, 1.0))


def build_dresser():
    """The dresser on the S wall W of the door: the clock ("three eleven"),
    the mirror with SAM'S PHOTOGRAPH tucked in its corner."""
    x0, x1, y1, dz = -1.345, -0.365, 0.575, 0.840; ddx = (x0 + x1) / 2
    def body(S):
        S.box((ddx, (YS + y1 - 0.02) / 2, 0.435), (x1 - x0 - 0.036, y1 - YS - 0.02, 0.77), WOOD_DK); S.box((ddx, (YS + y1) / 2, dz - 0.020), (x1 - x0, y1 - YS, 0.040), WOOD_DK, 0.008)
        for x in (x0 + 0.046, x1 - 0.046): S.box((x, y1 - 0.032, (dz - 0.04) / 2), (0.056, 0.046, dz - 0.04), WOOD_DK, 0.005); S.box((x, YS + 0.03, 0.05), (0.056, 0.05, 0.10), WOOD_DK)
        S.box((ddx, y1 - 0.024, 0.065), (x1 - x0 - 0.13, 0.016, 0.050), WOOD_DK)
    _part("Dresser", body)
    for i, (z, h) in enumerate(((0.200, 0.200), (0.445, 0.225), (0.690, 0.205))):
        _part(f"Dresser_Drawer_{i}", lambda S: (S.box((ddx, y1 - 0.014, z), (x1 - x0 - 0.150, 0.014, h), WOOD_DK, 0.003), [S.box((ddx - 0.005 + s * 0.052, y1, z + 0.02), (0.012, 0.020, 0.014), K.BRASS) for s in (-1, 1)], S.box((ddx - 0.005, y1 + 0.013, z + 0.02), (0.130, 0.012, 0.016), K.BRASS, 0.003)))
    cx, cy = -0.550, 0.400
    _part("Dresser_Clock", lambda S: (S.box((cx, cy - 0.004, dz + 0.045), (0.160, 0.076, 0.090), (0.10, 0.10, 0.11, 1.0), 0.008), S.box((cx, cy - 0.01, dz + 0.093), (0.07, 0.02, 0.008), (0.20, 0.20, 0.21, 1.0), 0.002)))
    S = K.Solid(lambda p: (cx - p[0], cy + 0.0360 + p[1], dz + 0.047 + p[2]))      # 3:11, as it reads in the room (ch 18); the paintings are the prologue's, 6:18
    seg = {'a': (0, .017, 1), 'g': (0, 0, 1), 'd': (0, -.017, 1), 'b': (.0095, .0085, 0), 'c': (.0095, -.0085, 0), 'f': (-.0095, .0085, 0), 'e': (-.0095, -.0085, 0)}
    for u, on in ((-0.030, 'abgcd'), (0.012, 'bc'), (0.040, 'bc')):
        for q in on: a, b, h = seg[q]; S.box((u + a, 0, b), (0.016 if h else 0.0040, 0.0010, 0.0040 if h else 0.014), (0.86, 0.26, 0.20, 1.0))
    for b in (-.007, .007): S.box((-0.010, 0, b), (0.0045, 0.0010, 0.0045), (0.86, 0.26, 0.20, 1.0))
    for nm in ("Dresser_Clock_Digits__db_letter", "Dresser_Clock_DigitsN__diego_bedroom_night", "Dresser_Clock_DigitsB__diego_bedroom_blackout"): S.emit(nm)
    def books(S):
        S.box((-0.795, 0.400, dz + 0.021), (0.186, 0.150, 0.034), K.PAPER, 0, -0.10); [S.box((-0.795, 0.400, dz + z), (0.196, 0.160, 0.005), (0.56, 0.44, 0.32, 1.0), 0.001, -0.10) for z in (0.0025, 0.0395)]
        S.box((-1.105, 0.345, dz + 0.0125), (0.134, 0.098, 0.025), (0.20, 0.26, 0.34, 1.0), 0.002, -0.20)
    _part("Dresser_Books", books)
    mx, mz, mw, mh, bar = -0.852, 1.427, 0.636, 0.830, 0.052
    def frame(S):
        for s in (-1, 1): S.box((mx + s * (mw - bar) / 2, YS + 0.0175, mz), (bar, 0.035, mh), WOOD_DK, 0.005); S.box((mx, YS + 0.0175, mz + s * (mh - bar) / 2), (mw - 2 * bar + 0.004, 0.034, bar), WOOD_DK, 0.005)
    _part("Mirror_Frame", frame)
    make_box("Mirror_Glass", (mx, YS + 0.010, mz), (mw - 2 * bar + 0.01, 0.020, mh - 2 * bar + 0.01), (0.46, 0.42, 0.36, 1.0))
    # the photograph of Sam, printed at the Walgreens on Fifth, tucked in the corner: its edges under the frame's lip
    _flat("Sam_Photo", 'X', YS + 0.020, +1, [-0.689, -0.680, -0.602, -0.593], [1.656, 1.683, 1.788, 1.798], 0.019, lambda i, j: (0.62, 0.56, 0.48, 1.0) if i == 1 and j == 1 else (0.92, 0.90, 0.86, 1.0))


def build_closet():
    """The closet on the W wall's S end: two pale planks shut, a gap with his clothes in it, one dark door slid over the rest."""
    cy, cw, ch = CLOSET[0], CLOSET[2], CLOSET[3]; a0, a1 = cy - cw / 2, cy + cw / 2
    x0, x1 = -ROOM_W / 2.0 - 0.10, -ROOM_W / 2.0 - 0.72; y0, y1 = a0 - 0.10, a1 + 0.20; wall = (0.62, 0.56, 0.46, 1.0)
    def shell(S):
        S.box(((x0 + x1) / 2, cy, -0.024), (x0 - x1 + 0.1, y1 - y0 + 0.1, 0.04), TILE); S.box(((x0 + x1) / 2, cy, 2.44), (x0 - x1 + 0.1, y1 - y0 + 0.1, 0.05), wall)
        S.box((x1 - 0.03, cy, 1.22), (0.06, y1 - y0 + 0.1, 2.44), wall); S.box(((x0 + x1) / 2, y0 - 0.03, 1.22), (x0 - x1, 0.06, 2.44), wall); S.box(((x0 + x1) / 2, y1 + 0.03, 1.22), (x0 - x1, 0.06, 2.44), wall)
        S.box((x0 - 0.30, cy, 1.78), (0.42, y1 - y0 - 0.004, 0.024), WOOD_DK, 0.003); S.tube([(x0 - 0.30, y0, 1.68), (x0 - 0.30, y1, 1.68)], 0.016, METAL, 10)
        S.box((x0 - 0.28, 1.09, 1.86), (0.30, 0.26, 0.13), (0.55, 0.47, 0.38, 1.0), 0.004)
    _part("Closet_Inside", shell)
    def trim(S):
        S.box((-ROOM_W / 2.0, a0 + 0.008, ch / 2), (0.204, 0.016, ch), PALE); S.box((-ROOM_W / 2.0, a1 - 0.008, ch / 2), (0.204, 0.016, ch), WOOD_DK); S.box((-ROOM_W / 2.0, cy, ch - 0.008), (0.204, cw - 0.034, 0.016), WOOD_DK)
        S.box((XW + 0.010, a0 - 0.022, (ch + 0.05) / 2), (0.020, 0.052, ch + 0.05), PALE, 0.003); S.box((XW + 0.010, (a0 + 1.08) / 2 - 0.02, ch + 0.028), (0.020, 1.08 - a0 + 0.06, 0.056), PALE, 0.003)
        S.prism([(1.478, 0.0), (1.552, 0.0), (1.602, 1.0), (1.690, 2.14), (1.478, 2.14)], XW, XW + 0.030, WOOD_DK, 'X'); S.box((XW + 0.021, 1.395, 2.225), (0.042, 0.640, 0.170), WOOD_DK, 0.005)
    _part("Closet_Casing", trim)
    for k, (p, q) in enumerate(((a0 + 0.018, 0.692), (0.698, 0.985))): _part(f"Closet_Door_Leaf_{k}", lambda S: S.box((XW - 0.004, (p + q) / 2, ch / 2 - 0.004), (0.026, q - p, ch - 0.030), PALE, 0.002))
    _part("Closet_Door_Leaf_2", lambda S: S.box((XW - 0.010, 1.015, ch / 2 - 0.004), (0.040, 0.054, ch - 0.030), WOOD_DK, 0.003))
    _part("Closet_Door_Leaf_3", lambda S: (S.box((XW - 0.004, 1.355, ch / 2 - 0.004), (0.028, 0.270, ch - 0.030), WOOD_DK, 0.003)))
    r = random.Random(4); G = K.Solid()
    for y, kind, c in ((0.62, 'shirt', (0.42, 0.44, 0.50, 1)), (0.74, 'tee', (0.52, 0.48, 0.44, 1)), (0.88, 'shirt', (0.36, 0.38, 0.44, 1)), (1.02, 'shirt', (0.58, 0.58, 0.60, 1)), (1.13, 'shirt', (0.40, 0.44, 0.50, 1)), (1.24, 'tee', (0.66, 0.62, 0.56, 1)), (1.38, 'coat', (0.24, 0.24, 0.26, 1))):
        S = K.Solid(lambda p, y=y: (x0 - 0.30 + p[1], y + p[0], p[2])); K._garment(S, kind, 0.0, 0.0, 1.690, c, r, turn=r.uniform(-0.15, 0.15)); n = len(G.v); G.v += S.v; G.f += [[j + n for j in q] for q in S.f]; G.c += S.c; G.s += S.s
    G.emit("Closet_Clothes")
    # at its foot: a print leaning on the doors, and a pothos that has climbed them
    def lean(S):
        a = math.atan2(0.040, 0.44); S.box((-2.040, 1.092, 0.221), (0.015, 0.243, 0.440), (0.80, 0.76, 0.70, 1.0), 0, 0, -a); 
    _part("Print_Leaning", lean)
    def pothos(S):
        rr = random.Random(12); g = (0.28, 0.36, 0.14, 1.0); px, py = -1.965, 1.330
        S.lathe((px, py, 0.0), [(0.0, 0.0), (0.060, 0.0), (0.080, 0.110), (0.086, 0.112), (0.086, 0.135), (0.072, 0.135), (0.068, 0.118), (0.0, 0.118)], (0.55, 0.42, 0.32, 1.0), 16)
        vines = ([(px, py, 0.12), (-1.99, 1.29, 0.30), (-2.03, 1.21, 0.50), (-2.045, 1.13, 0.66)], [(px, py, 0.12), (-1.99, 1.34, 0.32), (-2.03, 1.33, 0.52), (-2.04, 1.27, 0.64)], [(px, py, 0.12), (-1.95, 1.42, 0.24), (-1.95, 1.50, 0.34), (-1.97, 1.53, 0.20)], [(px, py, 0.12), (-1.90, 1.42, 0.16), (-1.86, 1.52, 0.06), (-1.84, 1.58, 0.02)], [(px, py, 0.12), (-1.90, 1.27, 0.20), (-1.87, 1.33, 0.10), (-1.84, 1.40, 0.02)], [(-2.0, 1.00, 0.05), (-1.98, 0.95, 0.10), (-1.99, 0.90, 0.14), (-2.0, 0.88, 0.06)])
        for v in vines:
            p = R._smoothed(v, 5); S.tube(p, 0.006, (0.34, 0.36, 0.16, 1.0), 5)
            for i, q in enumerate(p[1:]): a = i * 2.4 + rr.uniform(-.4, .4); K._leaf(S, (max(q[0], XW + 0.05), q[1], max(q[2], 0.03)), a if q[0] > -1.98 else 0.9 * math.sin(a), -0.55 + rr.uniform(-.2, .3), rr.uniform(0.09, 0.13), rr, g)
    _part("Pothos", pothos)


def _bag(S, xf, a, b, h, col, *, mouth=0.0, seed=1, e=0.45):
    """a canvas bag standing on the floor: soft square rings from its foot up; mouth > 0 leaves it open, that share of its width"""
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(5)]; m = 40
    def ring(k, z, e=e, w=0.0): return [xf((a * k * math.copysign(abs(math.cos(t)) ** e, math.cos(t)) * (1 + w * math.sin(3 * t + ph[0]) + 0.5 * w * math.sin(7 * t + ph[1])), b * k * math.copysign(abs(math.sin(t)) ** e, math.sin(t)) * (1 + w * math.sin(2 * t + ph[2]) + 0.5 * w * math.sin(5 * t + ph[3])), z + (0.08 * h * math.sin(2 * t + ph[4]) if z > 0.85 * h else 0.0))) for t in [2 * math.pi * i / m for i in range(m)]]
    L = [ring(0.90, 0.0), ring(0.97, 0.05 * h, e, 0.01), ring(1.00, 0.28 * h, e * 1.1, 0.02), ring(0.985, 0.55 * h, e * 1.1, 0.025)]
    if mouth: L += [ring(0.95, 0.80 * h, e * 1.2, 0.03), ring(0.88, 1.00 * h, e * 1.3, 0.04), ring(0.82, 0.99 * h, e * 1.3, 0.04), ring(mouth, 0.82 * h, e * 1.4, 0.03), ring(mouth * 0.96, 0.62 * h, e * 1.4, 0.02)]
    else: L += [ring(0.93, 0.78 * h, 0.55, 0.025), ring(0.78, 0.93 * h, 0.6, 0.02), ring(0.45, 0.99 * h, 0.7, 0.0), ring(0.10, 1.00 * h, 1.0, 0.0)]
    S.loft(L, col)


def build_bags():
    """The open duffel half packed on the rug, its boots at its end; the second bag by the wall, shut, books on it; the rug."""
    f = K.frame_yaw(0.600, 2.710, 0.36); sag = lambda p: f((p[0], p[1], p[2] * (1.0 + 0.10 * p[1] / 0.28)))      # its S end, the one with the pocket, lies lower
    _part("Duffel_Body", lambda S: _bag(S, sag, 0.158, 0.288, 0.205, CANVAS, mouth=0.74, seed=3, e=0.26))
    def shirts(S):                                                        # "Three shirts": one heap, folded and dropped in
        n = 18; P = [[None] * (n + 1) for _ in range(n + 1)]
        for i in range(n + 1):
            for j in range(n + 1): u, v = 2 * i / n - 1, 2 * j / n - 1; k = max(0.0, 1 - u ** 4) * max(0.0, 1 - v ** 4); P[i][j] = sag((0.118 * u, 0.215 * v, 0.105 + 0.088 * k ** 0.5 + 0.014 * k * math.sin(9 * u + 4 * v) + 0.012 * k * math.sin(13 * v - 5 * u)))
        S.sheet(P, 0.012, (0.40, 0.42, 0.52, 1.0))
    _part("Duffel_Shirt_0", shirts)
    for k, (bx, by, ty) in enumerate(((0.765, 2.285, -2.54), (0.862, 2.335, -2.62))):
        _part(f"Duffel_Boot_{k}", lambda S: R.boot(S, bx, by, 0.0, ty, k=0.88, side=1 if k == 0 else -1, slump=0.03 * (1 - 2 * k), laces=False), lambda p: (p[0], p[1], p[2] * 0.62))
    g = K.frame_yaw(1.372, 1.765, -0.12)
    _part("Bag_By_Wall", lambda S: _bag(S, lambda p: g(p), 0.278, 0.280, 0.262, CANVAS, seed=6))
    def books(S):
        for (x, y, z), (w, d, h), c, yaw, tip in (((1.455, 1.830, 0.298), (0.175, 0.250, 0.038), (0.24, 0.28, 0.36, 1.0), -0.10, 0.0), ((1.250, 1.755, 0.277), (0.165, 0.225, 0.032), (0.72, 0.66, 0.56, 1.0), 0.05, 0.04), ((1.345, 1.655, 0.324), (0.185, 0.235, 0.034), (0.42, 0.16, 0.13, 1.0), 0.32, 0.0)):
            S.box((x, y, z), (w - 0.010, d - 0.010, h - 0.010), K.PAPER, 0, yaw, tip); [S.box((x, y, z + s * (h / 2 - 0.0025)), (w, d, 0.005), c, 0.001, yaw, tip) for s in (-1, 1)]; n = (-math.cos(yaw) * (w / 2 - 0.003), -math.sin(yaw) * (w / 2 - 0.003)); S.box((x + n[0], y + n[1], z), (0.006, d, h - 0.002), c, 0.001, yaw, tip)
    _part("Bag_By_Wall_Books", books)
    def cases(S):
        for x, y, w, d, h in ((1.985, 1.762, 0.160, 0.275, 0.235), (1.800, 1.960, 0.150, 0.200, 0.165)):
            S.box((x, y, (h - 0.03) / 2), (w, d, h - 0.03), (0.30, 0.31, 0.27, 1.0), 0.005); S.box((x, y, h - 0.020), (w + 0.010, d + 0.010, 0.036), (0.33, 0.34, 0.30, 1.0), 0.005); S.box((x - w / 2 - 0.006, y, h - 0.045), (0.010, 0.030, 0.050), METAL, 0.002)
    _part("Metal_Cases", cases)
    x0, x1, y0, y1 = -1.850, 0.985, 1.370, 3.225; cols = ((0.30, 0.22, 0.18, 1.0), (0.24, 0.26, 0.28, 1.0), (0.46, 0.36, 0.26, 1.0), (0.36, 0.20, 0.15, 1.0), (0.22, 0.24, 0.27, 1.0), (0.40, 0.32, 0.24, 1.0))
    n = 26; S = K.Solid(); S.sheet([[(x0 + (x1 - x0) * k / n, y, 0.005) for y in (y0, y1)] for k in range(n + 1)], 0.010, cols[0], smooth=False, paint=lambda k, j: cols[(k * 5 + k // 4) % 6]); S.emit("Rug")


def main():
    clear_scene()
    build_shell()
    build_window()
    build_outside()
    build_ceiling()
    build_bed()
    build_desk()
    build_dresser()
    build_closet()
    build_bags()
    R.slim("Closet_Clothes", 0.5)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/diego_bedroom.glb"))
    print(f"\n[build_diego_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
