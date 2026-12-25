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
Draft 8 targets: the REGULAR pair drawn for ch18; one blackout panel pulled
back as he opens it; the bathroom through its door; Deck framing.
"""
import math
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_tube, join_prefix, export_glb
from _props.objects import make_smartphone, make_laptop
from _props.structure import make_floor, make_wall_with_openings
from _props.detail import make_light_switch, make_wall_outlet
from _props import deep_in as K
from _props import deep_ramos as R
from _props.deep_out import make_window_world

ROOM_W = 4.4; ROOM_D = 4.8; CEIL = 2.6   # draft 5 (2026-10-09): was 4.0 x 4.5
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10
PAL_WALL = {"wall": (0.80, 0.78, 0.70, 1.0), "baseboard": (0.86, 0.84, 0.78, 1.0)}   # his grandmother's beige
COL_FLOOR = (0.60, 0.50, 0.38, 1.0); COL_SEAM = (0.46, 0.36, 0.26, 1.0)
COL_WOOD = (0.50, 0.38, 0.26, 1.0); COL_WOOD_DK = (0.40, 0.30, 0.20, 1.0)
COL_WHITE = (0.90, 0.88, 0.84, 1.0)
DOOR = (1.30, 1.04, 0.86, 2.08)
WIN = (0.0, 1.46, 1.60, 1.48)   # 2026-11-10 ("look at windows, if they are too small"): was 1.20 x 1.10, sill 0.95
CLOSET = (1.00, 1.03, 1.20, 2.06)
GROUND = -3.0                    # upstairs


def _part(name, make):
    S = K.Solid(); make(S); return S.emit(name)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4, size_y=ROOM_D + 0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank", plank_w=0.13)
    # painted boards on every wall and square tiles overhead, as an upstairs of that age has them: the grooves are what a bare wall
    # gives a painter to hold on to (nothing may hang on these: "the only decoration in the room besides"). The walls behind the
    # boards stand 1 cm back and darker; the boards' fronts are the room's faces, where they always were
    back = {"wall": (0.52, 0.50, 0.44, 1.0)}
    for nm, anchor, ln, ax, op in (("Wall_W", (-ROOM_W / 2.0 - 0.01, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', [CLOSET]), ("Wall_E", (ROOM_W / 2.0 + 0.01, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', []),
                                   ("Wall_N", (0.0, ROOM_D + 0.01, 0), ROOM_W + 0.4, 'X', [WIN]), ("Wall_S", (0.0, -0.01, 0), ROOM_W + 0.4, 'X', [DOOR])):
        make_wall_with_openings(nm, anchor, length=ln, height=CEIL, axis=ax, palette=back, baseboard_face_sign=0, openings=op, thickness=0.18)
    paint = PAL_WALL["wall"]
    R.make_boards("Wall_W_Painted", 'Y', XW, +1, YS, YN, 0.0, CEIL, openings=[CLOSET], col=paint, seed=1); R.make_boards("Wall_E_Painted", 'Y', XE, -1, YS, YN, 0.0, CEIL, col=paint, seed=2)
    R.make_boards("Wall_N_Painted", 'X', YN, -1, XW, XE, 0.0, CEIL, openings=[WIN], col=paint, seed=3); R.make_boards("Wall_S_Painted", 'X', YS, +1, XW, XE, 0.0, CEIL, openings=[DOOR], col=paint, seed=4)
    R.make_tile_ceiling("Ceil_Tiles", XW - 0.02, XE + 0.02, YS - 0.02, YN + 0.02, CEIL)
    dx, dw, cy, cw = DOOR[0], DOOR[2] / 2.0 + 0.09, CLOSET[0], CLOSET[2] / 2.0 + 0.09
    K.make_skirting("Skirting", [((XW, YS), (dx - dw, YS), '+Y'), ((dx + dw, YS), (XE, YS), '+Y'), ((XE, YS), (XE, YN), '-X'), ((XE, YN), (XW, YN), '-Y'),
                                 ((XW, YN), (XW, cy + cw), '+X'), ((XW, cy - cw), (XW, YS), '+X')], h=0.125, t=0.020, col=COL_WHITE)
    R.make_crown("Crown", [((XW, YS), (XE, YS), '+Y'), ((XE, YS), (XE, YN), '-X'), ((XE, YN), (XW, YN), '-Y'), ((XW, YN), (XW, YS), '+X')], CEIL, COL_WHITE)
    # the door, standing open into the room as he left it, back against the E wall
    K.make_real_door("Bedroom_Door", dx, 0.0, axis='X', hinge=+1, swing=+1, open_deg=97.0, w=DOOR[2], h=DOOR[3], col=COL_WHITE)
    make_light_switch("Switch_Door", (dx - 0.62, 0.0), axis='X', face_sign=1, z=1.20)      # by the knob, where a hand finds it


def build_window():
    """The window over the back yard: the frame, the glass; the REGULAR
    curtains half-drawn on the inner rod, the BLACKOUT pair pushed aside on
    the outer one ("not the blackout ones, those are for the Saturday
    sleep")."""
    wx, wz, ww, wh = WIN
    R.make_sash_window("Window", wx, YN, '-Y', w=ww, h=wh, mid=wz, col=COL_WHITE)
    rod, dark, plain = (0.40, 0.38, 0.34, 1.0), (0.16, 0.18, 0.24, 1.0), (0.86, 0.80, 0.66, 1.0)
    top = wz + wh / 2.0
    # two rods: the blackout pair behind, the regular pair before it, both clear of the stool
    R.make_rod("Curtain_Blackout_Rod", wx, YN, '-Y', half=1.10, z=top + 0.245, off=0.150, col=rod, rings=[s * (0.84 + 0.055 * k) for s in (-1, 1) for k in range(5)])
    R.make_rod("Curtain_Regular_Rod", wx, YN, '-Y', half=1.16, z=top + 0.175, off=0.245, col=rod, rings=[s * (0.52 + 0.095 * k) for s in (-1, 1) for k in range(6)])
    for sgn in (-1, +1):
        R.make_folds(f"Curtain_Blackout_Panel_{sgn:+d}", wx, YN, '-Y', u0=sgn * 1.07, u1=sgn * 0.80, z_top=top + 0.225, z_bot=0.36, off=0.150, col=dark, folds=4, deep=0.028, seed=3 + sgn, flare=.10)
        R.make_folds(f"Curtain_Regular_Panel_{sgn:+d}", wx, YN, '-Y', u0=sgn * 1.10, u1=sgn * 0.44, z_top=top + 0.155, z_bot=0.50, off=0.245, col=plain, folds=8, deep=0.032, tie=(0.98, 0.42) if sgn > 0 else None, seed=7 + sgn)
    # (pass 448, 2026-11-21) THE BLACKOUT PAIR DRAWN, the view `diego_bedroom_blackout`. "The blackout curtains are drawn.
    # The room is dark." (ch16) · "the dark of any room at any hour" (ch10) · "keeping his bedroom in the kind of dark that
    # has no relation to the hour" (ch23). The pushed-aside pair leaves this view by the preset's `strip`
    # (Curtain_Blackout_Panel / _TieBack); the regular pair hangs in front of it as before.
    from _props.view_tags import Views
    V = Views("db", {"b": "diego_bedroom_blackout"})
    for sgn in (-1, +1):
        R.make_folds(f"Curtain_BlackDrawn_{'W' if sgn < 0 else 'E'}" + V.tag("b"), wx, YN, '-Y', u0=sgn * 1.07, u1=sgn * -0.02, z_top=top + 0.225, z_bot=0.36, off=0.150, col=dark, folds=9, deep=0.028, seed=13 + sgn, flare=.10)
    V.check()
    info = make_window_world("View_N", "N", ROOM_D, 0.0, "back", ground_z=GROUND, seed=11, win=(ww, wh, wz), lower_roof=True, skip=("trees",))
    R.make_yard_trees("View_N", info, "N", ground=GROUND); R.make_yard_things("View_N", info, ground=GROUND)


def build_ceiling():
    """"The fan, on the ceiling, clicks on the third rotation." """
    K.make_ceiling_fan("Fan", 0.0, 2.5, CEIL, blades=5, r=0.62, blade_col=COL_WOOD_DK, metal=COL_WHITE, light=True)
    K.make_floor_register("Ceiling_Vent", -1.20, 1.10, along='X', w=0.36, d=0.20, z0=CEIL, wall='ceiling', col=COL_WHITE)
    K.make_smoke_detector("Smoke_Detector", 1.05, 1.05, CEIL)


def build_bed():
    """The twin bed, head to the W wall, the sheets pushed to one side."""
    bx, by = XW + 1.06, 2.95
    K.make_real_bed("Bed", bx, by, '-X', w=1.00, d=2.0, frame='panel', state='made', up='-Y', pillows=1, quilt='duvet', wood=COL_WOOD, footboard=False, top=0.60, head_h=1.06, blanket=False, seed=4)
    import bpy
    for o in [o for o in bpy.data.objects if o.name.startswith("Bed_") and any(k in o.name for k in ("Quilt", "Duvet", "Blanket_", "Topsheet"))]:
        bpy.data.objects.remove(o, do_unlink=True)                     # its covers are ours, below
    for o in bpy.data.objects:                                         # the solver's mattress is 90 cm: the kit's must not stand out past it, or its edge cuts through the blanket
        if o.name in ("Bed_Sheet", "Bed_Mattress"):
            for v in o.data.vertices: v.co.y = by + (v.co.y - by) * 0.915; v.co.z -= 0.012 * (v.co.z > 0.45)
    dz = 0.60 - 0.56
    _part("Bed_Sheet_Pushed", lambda S: R.cloth(S, 'bed_sheet', 0.006, (0.84, 0.86, 0.88, 1.0), (bx + 0.02, by, dz + .004), faces=R.bare('bed_sheet', 'bed_blanket', lift=(0, 0, .006))))
    _part("Bed_Blanket_Pushed", lambda S: R.cloth(S, 'bed_blanket', 0.014, (0.30, 0.36, 0.46, 1.0), (bx + 0.02, by, dz + .010),
                                                      paint=lambda i, m: {0: (0.62, 0.66, 0.70, 1.0), 3: (0.46, 0.52, 0.60, 1.0), 4: (0.16, 0.19, 0.26, 1.0)}.get((i // 45) % 7) or ({0: (0.24, 0.29, 0.38, 1.0)}.get((i % 45) % 9))))
    R.stripe("Bed_Sheet", 1, 0.062, 0.30, (0.84, 0.88, 0.95)); R.stripe("Bed_Pillows", 1, 0.062, 0.30, (0.84, 0.88, 0.95))
    # the nightstand on the far side; its charger's lead is empty, the phone is with him
    ny = by + 0.80
    top = K.make_real_nightstand("Nightstand", XW, ny, '+X', w=0.44, d=0.38, h=0.56, col=COL_WOOD, seed=3)
    K.make_things("Nightstand", XW + 0.19, ny, top, [('tissue', 0.10, -0.06), ('books', -0.10, -0.04)], out='+X', name="Nightstand_Things")
    make_tube("Nightstand_Phone_Charger", [(XW + 0.02, ny + 0.20, 0.33), (XW + 0.03, ny + 0.235, 0.50), (XW + 0.09, ny + 0.215, top + 0.012), (XW + 0.17, ny + 0.17, top + 0.010), (XW + 0.24, ny + 0.10, top + 0.010), (XW + 0.31, ny + 0.12, top + 0.010)], 0.0055, COL_WHITE, segments=6)
    # (pass 96) the phone itself, face up ("His phone, on the nightstand, has not vibrated"): ch10's view and ch22 Sunday's
    for v in ("diego_bedroom_blackout", "diego_bedroom_night"):
        make_smartphone("Nightstand_Phone__" + v if False else "Nightstand_Phone", XW + 0.30, ny - 0.02, top - 0.004, state="lock", along="Y", w=0.075, l=0.150)
        import bpy as _b
        for o in [o for o in _b.data.objects if o.name.startswith("Nightstand_Phone") and "__" not in o.name and "Charger" not in o.name]: o.name = ("Nightstand_PhoneN" if v.endswith("night") else "Nightstand_Phone") + o.name[len("Nightstand_Phone"):].replace(".", "_") + "__" + v
    make_wall_outlet("Outlet_Bed", (-ROOM_W / 2.0, ny + 0.32), axis='Y', face_sign=1)
    # under it: two flat boxes and a pair of shoes
    def under(S):
        for x, y, w, d, h, c in ((bx + 0.30, by - 0.20, 0.62, 0.44, 0.15, (0.70, 0.58, 0.42, 1)), (bx + 0.34, by + 0.26, 0.56, 0.36, 0.17, (0.52, 0.56, 0.62, 1))):
            S.box((x, y, h / 2), (w, d, h), c, 0.008); S.box((x, y, h + 0.012), (w + 0.024, d + 0.024, 0.030), K._tint(c, 1.12), 0.006); S.box((x, y - d / 2 - 0.006, h * 0.55), (0.12, 0.012, 0.045), K._tint(c, 0.7), 0.004)
    _part("Bed_Under_Boxes", under)
    K.make_shoes("Bed_Under_Shoes", bx - 0.32, by - 0.42, 0.25, kind='sneaker', seed=5)


def build_desk():
    """"the small desk that has been his desk since he was nine", on the
    E wall: the laptop, the water glass with a finger of water, the
    textbook for a class he is not taking anymore, the blue pen, the
    letter and its envelope on the corner, a lamp."""
    dx, dy, dz = XE - 0.27, 2.95, 0.72
    K.make_real_desk("Desk", XE, dy, '-X', w=1.00, d=0.54, h=dz, col=COL_WOOD, dark=COL_WOOD_DK, pedestal=1, seed=2)
    # his chair, pushed back and turned a little from the desk, his jacket on it
    cx, cy, cw = dx - 0.60, dy - 0.06, math.radians(-90.0 + 9.0)
    K.make_real_chair("Desk_Chair", cx, cy, cw, col=COL_WOOD, w=0.42, seat_h=0.45, back_h=0.90, cushion=False, seed=2)
    f = K.frame_yaw(cx, cy, cw)
    p = f((0.0, -0.238, 0.0))
    _part("Desk_Chair_Jacket", lambda S: R.cloth(S, 'chair_coat', 0.012, (0.32, 0.36, 0.42, 1.0), (p[0], p[1], 0.905), cw + math.pi))
    # (pass 459) a laptop — keys, trackpad, a lit page — not two dark slabs
    make_laptop("Laptop", dx - 0.04, dy - 0.05, dz, yaw=-1.5708, w=0.30, d=0.22, body=(0.20, 0.20, 0.22, 1.0), screen="doc")
    R.make_textbook("Textbook", dx + 0.03, dy + 0.33, dz, 0.12)
    R.make_tumbler("Water_Glass", dx - 0.16, dy + 0.40, dz)
    # (pass 581) the letter is ch18's ("At three forty-five he writes the letter to his
    # father") and ch23 Sunday's ("He writes the second letter"): the page and its lines are
    # those two views' (db_letter); the envelope is ch18's; the pen stays
    make_box("Letter_Paper__db_letter", (dx - 0.13, dy - 0.32, dz + 0.001), (0.21, 0.28, 0.002), (0.96, 0.96, 0.94, 1.0))
    # "The letter is fourteen lines." — in the blue pen
    for k in range(14):
        ln = 0.15 - 0.05 * ((k * 7) % 3) / 2.0 if k not in (0, 13) else 0.06
        make_box(f"Letter_Line_{k}__db_letter", (dx - 0.13 - (0.15 - ln) / 2.0, dy - 0.40 + k * 0.016, dz + 0.0025), (ln, 0.004, 0.0005), (0.24, 0.30, 0.56, 1.0))
    def pen(S):
        S.lathe((dx - 0.02, dy - 0.39, dz + 0.0065), [(0.0, 0.0), (0.0022, 0.0), (0.0058, 0.014), (0.0062, 0.090), (0.0066, 0.092), (0.0066, 0.138), (0.0, 0.142)], (0.18, 0.26, 0.62, 1.0), 10, 'Y')
        S.box((dx - 0.02, dy - 0.275, dz + 0.0140), (0.0040, 0.036, 0.0035), (0.18, 0.26, 0.62, 1.0))
    _part("Blue_Pen", pen)
    make_box("Letter_Envelope__diego_bedroom_letter", (dx + 0.17, dy - 0.42, dz + 0.0025), (0.22, 0.11, 0.005), (0.94, 0.93, 0.90, 1.0))
    K.make_table_lamp("Lamp", dx + 0.12, dy + 0.12, dz, h=0.42, shade=(0.86, 0.82, 0.70, 1.0), body=(0.30, 0.30, 0.32, 1.0), r=0.125)
    make_wall_outlet("Outlet_Desk", (ROOM_W / 2.0, dy - 0.66), axis='Y', face_sign=-1)
    # the leads: the lamp's and the laptop's over the desk's back edge to a power strip on the floor
    def leads(S):
        g = (0.20, 0.20, 0.22, 1.0); sx, sy = XE - 0.07, dy - 0.38
        S.box((sx, sy, 0.022), (0.055, 0.30, 0.036), COL_WHITE, 0.006)
        for k in range(4): S.box((sx, sy - 0.10 + k * 0.065, 0.042), (0.030, 0.036, 0.006), (0.55, 0.55, 0.56, 1.0), 0.002)
        S.box((sx, sy - 0.10, 0.060), (0.034, 0.034, 0.036), g, 0.006); S.box((sx, sy + 0.030, 0.064), (0.040, 0.050, 0.044), g, 0.008)
        S.tube(R._smoothed([(sx, sy - 0.10, 0.08), (sx - 0.02, sy - 0.05, 0.20), (sx + 0.045, dy - 0.10, 0.50), (sx + 0.050, dy + 0.02, dz + 0.012), (dx + 0.16, dy + 0.06, dz + 0.008)], 5), 0.0055, g, 6)
        S.tube(R._smoothed([(sx, sy + 0.03, 0.09), (sx - 0.05, sy + 0.10, 0.05), (sx - 0.13, sy + 0.22, 0.012), (sx - 0.06, sy + 0.34, 0.03), (sx + 0.044, dy + 0.02, 0.40), (sx + 0.050, dy - 0.06, dz + 0.012), (dx + 0.10, dy - 0.12, dz + 0.008), (dx + 0.02, dy - 0.14, dz + 0.010)], 5), 0.0055, g, 6)
        S.tube(R._smoothed([(sx, sy - 0.15, 0.022), (sx + 0.01, sy - 0.22, 0.012), (sx + 0.03, dy - 0.64, 0.06), (sx + 0.055, dy - 0.66, 0.30)], 5), 0.0060, COL_WHITE, 6)
    _part("Desk_Leads", leads)
    # THE PERIODIC TABLE "he has had since seventh grade", over the desk
    make_box("Periodic_Table", (XE - 0.0018, dy, 1.62), (0.0016, 0.80, 0.50), (0.94, 0.92, 0.86, 1.0))      # its back sheet: what the drawn chart hides
    R.make_elements_chart("Elements_Chart", XE, dy, 1.62, wall=XE)
    # the calendar he stopped updating in March, by the door
    make_box("Calendar_March", (XE - 0.0012, 0.95, 1.55), (0.0012, 0.26, 0.40), (0.94, 0.92, 0.88, 1.0))
    R.make_march_calendar("Wall_Calendar", XE, 0.95, 1.55, wall=XE)


def build_dresser():
    """The dresser on the S wall W of the door: the clock ("three eleven"),
    the mirror with SAM'S PHOTOGRAPH tucked in its corner."""
    ddx, ddy, dz = -0.85, YS + 0.24, 0.84
    K.make_real_dresser("Dresser", ddx, YS, '+Y', w=0.96, d=0.46, h=dz, cols=1, rows=3, col=COL_WOOD, pull='bail', open_=(0, 2, 0.075), spill=True, seed=6)
    def clock(S):
        x, y = ddx + 0.30, ddy + 0.06
        S.prism([(-0.045, 0.0), (0.045, 0.0), (0.040, 0.030), (0.022, 0.088), (-0.040, 0.092)], -0.085, 0.085, (0.16, 0.16, 0.18, 1.0), 'X', (x, y, dz))
        S.box((x, y - 0.004, dz + 0.094), (0.075, 0.020, 0.010), (0.50, 0.50, 0.52, 1.0), 0.003)
        S.tube(R._smoothed([(x - 0.05, y - 0.045, dz + 0.02), (x - 0.10, y - 0.10, dz + 0.008), (x - 0.12, y - 0.20, dz + 0.008), (x - 0.10, y - 0.275, dz + 0.004), (x - 0.10, y - 0.285, dz - 0.2)], 4), 0.005, (0.16, 0.16, 0.18, 1.0), 6)
    _part("Dresser_Clock", clock)
    c, s = math.cos(-0.30), math.sin(-0.30)
    S = K.Solid(lambda p: (ddx + 0.30 + p[0], ddy + 0.0935 + p[1] * c - p[2] * s, 0.900 + p[1] * s + p[2] * c))
    S.box((0, 0, 0), (0.150, 0.004, 0.052), (0.10, 0.08, 0.09, 1.0)); S.emit("Dresser_Clock_Face")
    S = K.Solid(lambda p: (ddx + 0.30 - p[0], ddy + 0.0960 + p[1] * c - p[2] * s, 0.900 + p[1] * s + p[2] * c))      # 3:11, as it reads in the room
    seg = {'a': (0, .017, 1), 'g': (0, 0, 1), 'd': (0, -.017, 1), 'b': (.0095, .0085, 0), 'c': (.0095, -.0085, 0), 'f': (-.0095, .0085, 0), 'e': (-.0095, -.0085, 0)}
    for u, on in ((-0.030, 'abgcd'), (0.012, 'bc'), (0.040, 'bc')):
        for q in on: a, b, h = seg[q]; S.box((u + a, 0, b), (0.016 if h else 0.0040, 0.0030, 0.0040 if h else 0.014), (0.86, 0.26, 0.20, 1.0))
    for b in (-.007, .007): S.box((-0.010, 0, b), (0.0045, 0.0030, 0.0045), (0.86, 0.26, 0.20, 1.0))
    S.emit("Dresser_Clock_Digits")
    def wallet(S):
        S.box((ddx - 0.25, ddy + 0.05, dz + 0.006), (0.112, 0.088, 0.010), (0.24, 0.18, 0.12, 1.0), 0.004); S.box((ddx - 0.25, ddy + 0.052, dz + 0.017), (0.110, 0.086, 0.010), (0.28, 0.21, 0.14, 1.0), 0.004)
        for k, u in enumerate((0.10, 0.125, 0.112)): S.lathe((ddx - 0.25 + u, ddy - 0.03 + 0.03 * k, dz), [(0, 0), (0.012, 0), (0.012, 0.0025), (0, 0.0028)], K.BRASS, 12)
    _part("Dresser_Wallet", wallet)
    K.make_things("Dresser", ddx, ddy - 0.05, dz, [('bottle', -0.36, 0.02), ('jar', -0.10, -0.06), ('brush', 0.02, 0.10)], out='+Y', name="Dresser_Things")
    R.make_dresser_mirror("Mirror", ddx, YS, 1.40, glass=0.030, reflect=R.reflect_window)
    # the photograph of Sam, printed at the Walgreens on Fifth, tucked in the corner: its edges under the frame's lip
    R.make_print("Sam_Photo", ddx + 0.215, YS + 0.0400, 1.703, tilt=-0.035)


def build_closet_duffel():
    """The closet on the W wall's S end, standing open, half its hangers
    empty; the green duffel by the desk — open, half-packed, the broken
    front-pocket zipper — and what a room fills with."""
    cy, cw, ch = CLOSET[0], CLOSET[2], CLOSET[3]
    x0, x1 = -ROOM_W / 2.0 - 0.10, -ROOM_W / 2.0 - 0.72                   # the inside: 0.62 deep, 0.14 wider than its opening each side
    y0, y1 = cy - cw / 2 - 0.14, cy + cw / 2 + 0.14
    wall = (0.86, 0.85, 0.80, 1.0)
    def shell(S):
        S.box(((x0 + x1) / 2, cy, -0.024), (x0 - x1 + 0.1, y1 - y0 + 0.1, 0.04), COL_FLOOR); S.box(((x0 + x1) / 2, cy, 2.44), (x0 - x1 + 0.1, y1 - y0 + 0.1, 0.05), wall)
        S.box((x1 - 0.03, cy, 1.22), (0.06, y1 - y0 + 0.1, 2.44), wall); S.box(((x0 + x1) / 2, y0 - 0.03, 1.22), (x0 - x1, 0.06, 2.44), wall); S.box(((x0 + x1) / 2, y1 + 0.03, 1.22), (x0 - x1, 0.06, 2.44), wall)
        for k in range(6): yy = y0 + (y1 - y0) * (k + 0.5) / 6; S.box((x1 + 0.005, yy, 1.22), (0.010, (y1 - y0) / 6 - 0.008, 2.42), K._tint(wall, 1.05), 0.002)
        for yy, s in ((y0, 1), (y1, -1)):
            for k in range(3): S.box((x1 + (x0 - x1) * (k + 0.5) / 3, yy + s * 0.005, 1.22), ((x0 - x1) / 3 - 0.008, 0.010, 2.42), K._tint(wall, 1.05), 0.002)
    _part("Closet_Inside", shell)
    def trim(S):
        for s in (-1, 1): S.box((-ROOM_W / 2.0, cy + s * (cw / 2 - 0.010), ch / 2), (0.204, 0.020, ch), COL_WHITE)
        S.box((-ROOM_W / 2.0, cy, ch - 0.010), (0.204, cw - 0.04, 0.020), COL_WHITE); S.box((-ROOM_W / 2.0, cy, ch - 0.040), (0.05, cw - 0.04, 0.036), COL_WHITE, 0.004)
        for a, b in ((cy - cw / 2 - 0.045, 1), (cy + cw / 2 + 0.045, -1)): S.box((XW + 0.010, a, ch / 2 + 0.04), (0.020, 0.09, ch + 0.08), COL_WHITE, 0.004); S.box((XW + 0.016, a - b * 0.036, ch / 2 + 0.04), (0.032, 0.018, ch + 0.08), COL_WHITE, 0.004)
        S.box((XW + 0.012, cy, ch + 0.05), (0.024, cw + 0.20, 0.10), COL_WHITE, 0.005); S.box((XW + 0.022, cy, ch + 0.108), (0.044, cw + 0.24, 0.022), COL_WHITE, 0.006)
    _part("Closet_Casing", trim)
    # the four bifold leaves: the S pair folded back flat, the N pair half open
    lw = (cw - 0.05) / 4.0
    leaf = 0
    for e, deg in ((-1, 82.0), (+1, 66.0)):
        a = math.radians(deg); py = cy + e * (cw / 2 - 0.022); px = -ROOM_W / 2.0 + 0.02
        for k in range(2):
            def xf(p, k=k, e=e, a=a, py=py, px=px):
                q = p[0] + lw / 2; n = p[1]                             # q runs from the hinge
                if k == 0: return (px + q * math.sin(a) + n * math.cos(a), py - e * (q * math.cos(a) - n * math.sin(a)), p[2] + 0.014)
                return (px + (lw - q) * math.sin(a) + n * math.cos(a), py - e * (lw * math.cos(a) + q * math.cos(a) + n * math.sin(a)), p[2] + 0.014)
            S = K.Solid(xf); K._panel_leaf(S, lw - 0.006, ch - 0.075, 0.026, COL_WHITE, 'two', 0)
            if k == 0: S.lathe((lw / 2 - 0.045, 0.013, 0.98), [(0.0, 0.0), (0.008, 0.0), (0.017, 0.016), (0.012, 0.026), (0.0, 0.028)], K.BRASS, 10, 'Y')
            S.emit(f"Closet_Door_Leaf_{leaf}"); leaf += 1
    rx, rz = x0 - 0.31, 1.70
    def rail(S):
        S.tube([(rx, y0, rz), (rx, y1, rz)], 0.016, (0.62, 0.62, 0.64, 1.0), 10); S.box((rx - 0.10, cy, rz + 0.10), (0.40, y1 - y0 - 0.004, 0.022), COL_WHITE, 0.003)
        for y in (y0 + 0.012, y1 - 0.012): S.box((rx - 0.10, y, rz + 0.065), (0.40, 0.024, 0.050), COL_WHITE, 0.003)
        S.box((rx, cy, rz + 0.05), (0.03, 0.022, 0.09), COL_WHITE)
    _part("Closet_Rail", rail)
    # fourteen hangers: seven carry something, seven are bare and hang as they were left
    kinds = [('hung_shirt', (0.42, 0.50, 0.60, 1)), ('hung_tee', (0.74, 0.72, 0.66, 1)), ('hung_blouse', (0.34, 0.40, 0.36, 1)), None, None, None, None, None, None, ('hung_tee', (0.60, 0.34, 0.32, 1)),
             ('hung_shirt', (0.30, 0.33, 0.42, 1)), ('hung_shirt', (0.70, 0.70, 0.72, 1)), None, ('hung_tee', (0.50, 0.52, 0.56, 1))]
    y = y0 + 0.085
    G, H = K.Solid(), K.Solid()
    for i, k in enumerate(kinds):
        y += 0.088 if k else 0.078
        tw = (0.10, -0.16, 0.24, -0.06, 0.34, -0.28, 0.08, 0.20, -0.12, -0.36, 0.05, 0.30, -0.10, 0.18)[i]
        c, s = math.cos(tw), math.sin(tw)
        T = K.Solid(lambda p, y=y, c=c, s=s: (rx + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, rz + 0.018 + p[2])); R.make_hanger(T, 0, 0, -0.018, 'X', wood=bool(i % 3 == 0))
        n = len(H.v); H.v += T.v; H.f += [[j + n for j in q] for q in T.f]; H.c += T.c; H.s += T.s
        if k: R.cloth(G, k[0], 0.007, k[1], (rx, y, rz - 0.094), tw)
    H.emit("Closet_Hangers"); G.emit("Closet_Clothes")
    # at the far end a suit in its bag, the one good thing he owns, and a rolled sleeping bag under it
    def suit(S):
        yy = y1 - 0.075; L = [(1.505, 0.10, 0.030), (1.47, 0.21, 0.045), (1.40, 0.255, 0.055), (1.00, 0.262, 0.060), (0.66, 0.268, 0.056), (0.52, 0.262, 0.044), (0.505, 0.245, 0.030)]
        S.loft([[(rx + a * R._p(t, 20, 0.7)[0] + 0.010 * math.sin(z * 9), yy + b * R._p(t, 20, 0.8)[1] * (1 + 0.10 * math.sin(z * 14 + t)), z) for t in range(20)] for z, a, b in L], (0.22, 0.24, 0.30, 1.0))
        S.tube([(rx + 0.02, yy - 0.050, 1.49), (rx + 0.015, yy - 0.066, 1.38), (rx + 0.01, yy - 0.070, 1.00), (rx + 0.01, yy - 0.066, 0.60), (rx + 0.01, yy - 0.050, 0.52)], 0.0055, K.BRASS, 6); S.tube([(rx, yy, 1.50), (rx, yy, 1.665), (rx - 0.012, yy, rz + 0.022)], 0.0045, K.IRON, 6)
    _part("Closet_Suit_Bag", suit)
    def shelf(S):
        import random
        for k, (yy, c, w, d) in enumerate(((y0 + 0.20, (0.36, 0.42, 0.54, 1), 0.28, 0.30), (y0 + 0.53, (0.66, 0.60, 0.50, 1), 0.27, 0.29))):
            z = rz + 0.112
            for j in range(4 - k): R.folded_shirt(S, rx - 0.09, yy, z, -math.pi / 2, K._tint(c, 0.85 + 0.12 * j), w=w, d=d, h=0.045, seed=k * 9 + j, collar=False, layers=2); z += 0.043
        for yy, w, h, c in ((y0 + 0.90, 0.34, 0.14, (0.70, 0.52, 0.36, 1)), (y0 + 0.92, 0.31, 0.12, (0.42, 0.46, 0.52, 1)), (y1 - 0.18, 0.24, 0.26, (0.78, 0.72, 0.60, 1))):
            z = rz + 0.112 + (0.152 if h == 0.12 else 0); S.box((rx - 0.08, yy, z + h / 2 - 0.012), (0.30, w, h - 0.024), c, 0.004); S.box((rx - 0.08, yy, z + h - 0.018), (0.316, w + 0.016, 0.034), K._tint(c, 1.12), 0.004)
    _part("Closet_Shelf_Things", shelf)
    K.make_shoes("Closet_Shoes_A", rx + 0.08, y0 + 0.28, 0.06, kind='sneaker', seed=2); K.make_shoes("Closet_Shoes_B", rx + 0.06, y0 + 0.62, -0.10, kind='boot', seed=3)
    def bin_(S):
        x, yy = rx - 0.02, y1 - 0.26
        S.box((x, yy, 0.16), (0.36, 0.30, 0.31), (0.70, 0.72, 0.74, 1.0), 0.012); S.box((x, yy, 0.325), (0.39, 0.33, 0.030), (0.56, 0.60, 0.66, 1.0), 0.008)
        for k in range(3): S.box((x + 0.184, yy - 0.09 + 0.09 * k, 0.16), (0.010, 0.020, 0.24), (0.60, 0.62, 0.65, 1.0), 0.003)
    _part("Closet_Bin", bin_)

    # ── the duffel
    gx, gy, yaw = 1.26, 1.78, -0.42
    green = (0.26, 0.40, 0.26, 1.0)
    f = R.make_duffel("Duffel", gx, gy, yaw, col=green)
    at = lambda u, v, z: f((u, v, z))
    p, q, r = at(-0.145, 0.005, 0.0), at(0.135, 0.015, 0.0), at(0.06, -0.10, 0.0)
    _part("Duffel_Shirt_0", lambda S: (R.folded_shirt(S, p[0], p[1], 0.100, yaw + 0.08, (0.84, 0.84, 0.82, 1.0), w=0.25, d=0.25, h=0.060, seed=2)))
    _part("Duffel_Shirt_1", lambda S: (R.folded_shirt(S, q[0], q[1], 0.105, yaw - 0.14, (0.30, 0.34, 0.46, 1.0), w=0.24, d=0.24, h=0.055, seed=3, tilt=0.05)))
    # (pass 95) "Three shirts, a phone charger, a pair of boots" — the third, half out of the bag
    _part("Duffel_Shirt_2", lambda S: R.cloth(S, 'bag_shirt', 0.007, (0.62, 0.20, 0.18, 1.0), (gx, gy, 0.0), yaw))
    def charger(S):
        a = at(-0.205, 0.02, 0.0); z = 0.172
        S.box((a[0], a[1], z + 0.018), (0.040, 0.046, 0.034), COL_WHITE, 0.008, yaw + 0.5)
        for s in (-1, 1): S.box((a[0] - 0.027, a[1] + s * 0.007 - 0.012, z + 0.018), (0.018, 0.0025, 0.007), K.BRASS, 0, yaw + 0.5)
        for k in range(3): S.ring((a[0] + 0.060, a[1] + 0.02, z + 0.006 + 0.010 * k), 0.036 - 0.003 * k, 0.0048, COL_WHITE, 20, 6, 'Z', 1.0, 0.8)
        b = [(a[0] + 0.022, a[1] + 0.012, z + 0.018), (a[0] + 0.045, a[1] + 0.045, z + 0.022), (a[0] + 0.03, a[1] - 0.05, z + 0.03), at(-0.215, -0.115, 0.262), at(-0.225, -0.180, 0.235), at(-0.24, -0.212, 0.12), at(-0.25, -0.25, 0.02), at(-0.20, -0.30, 0.008), at(-0.11, -0.285, 0.008)]
        S.tube(R._smoothed(b, 5), 0.0050, COL_WHITE, 6); e = b[-1]; S.box((e[0] + 0.012, e[1] + 0.002, 0.010), (0.024, 0.012, 0.009), COL_WHITE, 0.003); S.box((e[0] + 0.029, e[1] + 0.003, 0.010), (0.010, 0.008, 0.004), K.BRASS)
    _part("Duffel_Charger_Cord", charger)
    for k, (bx, by, ty) in enumerate(((1.800, 1.600, -1.46), (1.945, 1.640, -1.70))):
        _part(f"Duffel_Boot_{k}", lambda S: R.boot(S, bx, by, 0.0, ty, side=1 if k == 0 else -1, slump=0.04 * (1 - 2 * k)))
    R.make_braided_rug("Rug", 0.17, 2.02, 0.74, 0.46, yaw=0.06)

    # ── what is in use: washing, shoes, books, the shelf, hooks
    R.make_laundry_basket("Laundry_Basket", 0.20, 0.44, 0.06)
    K.make_shoes("Shoes_Kicked", 0.30, 3.05, 2.3, kind='sneaker', seed=4, tossed=True)
    _part("Floor_Tee", lambda S: R.cloth(S, 'floor_tee', 0.007, (0.56, 0.60, 0.66, 1.0), (-1.18, 1.62, 0.0), 0.7))
    K.make_real_bookcase("Bookcase", XE, 4.22, '-X', w=0.66, h=1.12, d=0.29, shelves=3, col=COL_WOOD, seed=4, top_things=[('box', -0.18, 0.0), ('jar', 0.05, 0.02), ('globe', 0.20, 0.0)])
    K.make_books_stack("Books_Floor", 1.62, 3.72, n=6, yaw=0.3, seed=7)
    def papers(S):
        import random
        r = random.Random(5)
        for k in range(9): S.box((1.30 + r.uniform(-0.05, 0.05), 3.88 + r.uniform(-0.05, 0.05), 0.003 + 0.0045 * k), (0.215, 0.280, 0.004), K._tint(K.PAPER, 0.93 + 0.07 * r.random()), 0, r.uniform(-0.35, 0.35))
        S.box((1.31, 3.87, 0.050), (0.20, 0.26, 0.014), (0.70, 0.36, 0.32, 1.0), 0.003, 0.22); S.tube([(1.24, 3.80, 0.064), (1.36, 3.86, 0.064)], 0.0050, (0.80, 0.66, 0.30, 1.0), 6)
    _part("Papers_Floor", papers)
    K.make_backpack("Backpack", -1.42, 4.44, math.pi, seed=3)
    K.make_basket("Hamper", -1.86, 4.42, r=0.20, h=0.56, clothes=True, seed=5, full=0.8)
    K.make_wall_shelf("Wall_Shelf", (XW, 2.95, 1.56), '+X', w=1.10, d=0.21, things=[('box', 0.30, 0.0), ('tin', 0.46, 0.0), ('mug', 0.13, 0.01)], seed=5, books=0.44)
    def hooks(S):
        S.box((XW + 0.011, 2.06, 1.70), (0.022, 0.62, 0.095), COL_WOOD, 0.005)
        for k in range(4): yy = 1.84 + 0.147 * k; S.tube([(XW + 0.02, yy, 1.715), (XW + 0.070, yy, 1.705), (XW + 0.088, yy, 1.740)], 0.0085, K.BRASS, 7); S.lathe((XW + 0.088, yy, 1.738), [(0, 0), (0.012, 0.004), (0.012, 0.012), (0, 0.018)], K.BRASS, 8)
        yy = 2.281; b = R._smoothed([(XW + 0.080, yy - 0.012, 1.722), (XW + 0.050, yy - 0.030, 1.50), (XW + 0.040, yy - 0.036, 1.10), (XW + 0.036, yy - 0.030, 0.94)], 5); S.limb(b, (0.019, 0.0045), (0.30, 0.22, 0.15, 1), 8, (1, 0, 0)); c = R._smoothed([(XW + 0.080, yy + 0.010, 1.722), (XW + 0.052, yy + 0.030, 1.55), (XW + 0.046, yy + 0.034, 1.32), (XW + 0.040, yy + 0.030, 1.16)], 5); S.limb(c, (0.019, 0.0045), (0.30, 0.22, 0.15, 1), 8, (1, 0, 0)); S.box((XW + 0.040, yy + 0.030, 1.135), (0.012, 0.046, 0.055), K.BRASS, 0.004)
    _part("Hook_Rail", hooks)
    _part("Hook_Hoodie", lambda S: R.cloth(S, 'hung_shirt', 0.012, (0.42, 0.44, 0.40, 1.0), (XW + 0.115, 1.985, 1.700), math.pi / 2 + 0.05, (0.92, 1.0, 1.0)))
    def cap(S):
        x, yy, z = XW + 0.115, 1.835, 1.690; c = (0.24, 0.28, 0.40, 1)
        S.lathe((x - 0.075, yy, z - 0.03), [(0.088, 0.0), (0.090, 0.020), (0.078, 0.060), (0.050, 0.088), (0.012, 0.100), (0, 0.101)], c, 16, 'X', True)
        S.sheet([[(x - 0.070 + 0.012 * math.cos(3 * v) + 0.004 * u, yy + 0.082 * v * (1 - 0.18 * u * u), z - 0.105 - 0.075 * u * (1 - 0.35 * v * v)) for v in [-1 + 0.2 * j for j in range(11)]] for u in [i / 5.0 for i in range(6)]], 0.006, K._tint(c, 0.85))
    _part("Hook_Cap", cap)
    K.make_floor_register("Return_Air", 0, 0, wall=((XE, 1.55, 0.42), '-X'), w=0.46, d=0.34, col=COL_WHITE)


def main():
    clear_scene()
    build_shell()
    build_window()
    build_ceiling()
    build_bed()
    build_desk()
    build_dresser()
    build_closet_duffel()
    R.make_upper_hall("Hall", -5.70, (-2.4, 2.4), ceil=CEIL, her_door=0.0)
    for name, ratio in (("Closet_Clothes", 0.5), ("Closet_Shelf_Things", 0.6), ("Laundry_Basket_Washing", 0.6), ("Bed_Sheet_Pushed", 0.7), ("Hall_Coat_A", 0.5), ("Hall_Coat_B", 0.5), ("Hook_Hoodie", 0.7)):
        R.slim(name, ratio)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/diego_bedroom.glb"))
    print(f"\n[build_diego_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
