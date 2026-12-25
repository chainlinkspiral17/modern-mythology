"""Cosmic Comics — back office — vol6 placement script.

DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3, 11 placements): turned
desk legs and an apron, the monitor on a foot and neck with a screen,
drawer pulls and labels on the filing cabinets, the bulb as a bulb on
a socket with a chain and a pull, the carafe and the chair seat as
profiles,  the room's first WEAR (entry
paths, the casters' oval, the forearm patch, coffee rings, ink, pin
holes); D3 (a power strip under the desk and cords from everything
that plugs in). The .tscn loses the two fluorescent practicals the
prose's "single overhead with a pull chain" never had.

DRAFT 5 (2026-12-24/25) — BUILT TO BE PAINTED: the angles in
tools/splat/plans/v6_cosmic_back_office.json photograph this room as it stands
behind the shop (the shop's builder runs these functions). An L of two rooms
under one bulb (build_rooms): the office, and through an opening the storage
with its steel racks, pallets and the shut door of the long-box room. Every
piece stands against or on what carries it; the service door is a steel door
in its own opening; the mirror is a pane you look through; the calendar has
its cat.
DRAFT 6 targets: the lit table's own glow; a page or two of the corkboard drawn
instead of barred; a second bulb for the storage if a scene goes in there.

DRAFT 5's targets, as draft 4 set them: the longbox tops as comics at a lean, not a slab;
the light table lit from within (an emissive plane + practical); the
corkboard's pages as pages (a drawn line or two); the office door with
its knob and a hand-worn patch; the service door's threshold and the
alley beyond it when it stands open; Deck: the sheet's establish and
`insert notebook` under the bulb.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, make_prism, make_blob, make_soft_box, make_mesh, export_glb, bpy)
if bpy is not None and not isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple):
    bpy = None      # the audits run this file with a stand-in for Blender
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

ROOM_W = 4.6; ROOM_D = 5.2; CEIL = 2.6
OFFICE_DOOR = (0.0, 1.025, 0.95, 2.05)   # = the shop's back-office doorway (shop x 3.6 on its N wall)   # 2026-09-25: 4.0 × 5.0 read cramped on the sheet (the user: "rooms too cramped")
PAL_WALL = {"wall": (0.78, 0.70, 0.58, 1.0), "baseboard": (0.42, 0.32, 0.22, 1.0)}
COL_FLOOR = (0.62, 0.52, 0.42, 1.0); COL_SEAM = (0.32, 0.22, 0.14, 1.0); COL_WOOD = (0.42, 0.30, 0.20, 1.0)
COL_ACCENT = (0.78, 0.42, 0.22, 1.0)

# ── small tools (the shop's builder runs these functions moved into its own
#    model through _props.plan.shifted, so everything here must be made by this
#    module's own make_* names) ──────────────────────────────────────────────

def bx(name, x0, x1, y0, y1, z0, z1, col, **kw):
    """a box by its six sides"""
    kw.setdefault("chamfer", 0.0)
    return make_box(name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)


def tone(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def rnd(*k):
    """0..1, the same every build"""
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v * 1000) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return ((h * 2654435761) & 0xffffffff) / 4294967296.0


KRAFT, BOARD = (0.70, 0.57, 0.39, 1.0), (0.90, 0.88, 0.82, 1.0)
INKS = [(0.72, 0.24, 0.22, 1.0), (0.26, 0.36, 0.62, 1.0), (0.30, 0.52, 0.34, 1.0), (0.80, 0.62, 0.24, 1.0), (0.52, 0.30, 0.52, 1.0), (0.24, 0.48, 0.56, 1.0), (0.84, 0.50, 0.26, 1.0)]
STEEL = (0.44, 0.46, 0.48, 1.0)


def longbox(N, x, y, z, *, along="Y", L=0.70, w=0.30, h=0.225, col=None, lid=True, seed=0, ends=(-1, 1)):
    """a cardboard longbox lying along X or Y, its ends with a hand hole and a
    label, a lid with a lip, or open with the comics standing in it"""
    col = tone(col or KRAFT, 0.88 + 0.2 * rnd(seed, 3))
    def b(nm, u0, u1, v0, v1, z0, z1, c, **kw):
        if along == "X": bx(nm, x + u0, x + u1, y + v0, y + v1, z + z0, z + z1, c, **kw)
        else: bx(nm, x + v0, x + v1, y + u0, y + u1, z + z0, z + z1, c, **kw)
    S = f"{N}_Card_Stock_"
    t = 0.012
    if lid:
        b(S + "B", -L / 2, L / 2, -w / 2, w / 2, 0.0, h, col, open_faces={'-Z', '+Z'}); b(S + "L", -L / 2 - 0.008, L / 2 + 0.008, -w / 2 - 0.008, w / 2 + 0.008, h - 0.045, h + 0.012, tone(col, 0.88))
    else:
        b(S + "F", -L / 2, L / 2, -w / 2, w / 2, 0.0, 0.012, col)
        for sg in (-1, 1):
            a, c = sorted((sg * L / 2, sg * (L / 2 - t))); b(S + f"E{sg}", a, c, -w / 2, w / 2, 0.012, h, col)
            a, c = sorted((sg * w / 2, sg * (w / 2 - t))); b(S + f"S{sg}", -L / 2 + t, L / 2 - t, a, c, 0.012, h, tone(col, 0.92))
        u, k = -L / 2 + 0.03, 0
        while u < L / 2 - 0.06 - 0.10 * rnd(seed, 1):
            c = INKS[int(rnd(seed, k) * 7) % 7] if rnd(seed, k, 1) > 0.5 else tone(BOARD, 0.86 + 0.14 * rnd(k, seed))
            b(f"{N}_Books_Stock_{k}", u, u + 0.024, -w / 2 + 0.03, w / 2 - 0.03, 0.012, h * (0.96 + 0.18 * rnd(seed, k, 2)), c, open_faces={'-Z'})
            u += 0.029; k += 1
    for sg in ends:
        a, c = sorted((sg * L / 2, sg * (L / 2 + 0.004)))
        b(S + f"H{sg}", a, c, -0.045, 0.045, h * 0.56, h * 0.68, (0.24, 0.18, 0.12, 1.0)); b(S + f"T{sg}", a, c, -0.07, 0.07, h * 0.16, h * 0.44, BOARD)


def carton(N, x, y, z, sx, sy, sz, col, seed=0, wrap=False):
    """a sealed shipping carton: tape over the top, a label on two sides. wrap: a
    bundle of new books in its shrink-wrap, the covers' edges and the bright seams"""
    S = f"{N}_Stock_{seed}"
    if wrap:
        n = max(3, int(sz / 0.045))
        for k in range(n):
            c = INKS[int(rnd(seed, k) * 7) % 7] if k % 2 else BOARD
            d = 0.006 * rnd(seed, k, 2)
            bx(S + f"b{k}", x - sx / 2 + d, x + sx / 2 - d, y - sy / 2 + d, y + sy / 2 - d, z + sz * k / n, z + sz * (k + 1) / n - 0.003, tone(c, 0.95))
        # two bands round it, one each way (white posts at its corners made it a crate)
        band = (0.80, 0.83, 0.85, 1.0)
        bx(S + "wa", x - sx / 2 - 0.004, x + sx / 2 + 0.004, y - 0.011, y + 0.011, z, z + sz + 0.004, band); bx(S + "wb", x - 0.011, x + 0.011, y - sy / 2 - 0.004, y + sy / 2 + 0.004, z, z + sz + 0.005, band)
        return
    make_box(S + "c", (x, y, z + sz / 2), (sx, sy, sz), col, chamfer=0.006)
    bx(S + "t", x - 0.03, x + 0.03, y - sy / 2 - 0.003, y + sy / 2 + 0.003, z + sz * 0.72, z + sz + 0.003, (0.80, 0.70, 0.50, 1.0))
    bx(S + "l", x - sx / 2 - 0.004, x - sx / 2, y - 0.09, y + 0.05, z + sz * 0.30, z + sz * 0.62, BOARD); bx(S + "m", x - sx * 0.36, x - sx * 0.04, y - sy / 2 - 0.004, y - sy / 2, z + sz * 0.30, z + sz * 0.62, BOARD)


# the L's second leg: the storage, west of the office behind the shop's back wall
LEG_X0, LEG_Y0 = -7.0, 2.50
ARCH = (3.42, 4.98, 2.25)                 # the opening between them: y from, y to, height
SERVICE = (0.72, 1.68, 2.08)              # the service door's hole in the N wall
MIRROR = (-2.10, -1.00, 1.275, 2.125)     # the one-way mirror's hole in the S wall


def build_rooms(alone=False):
    """THE BACK ROOM'S SHELL (draft 5): "smaller than she pictured — an L of
    storage and office under one bare bulb with a pull chain" (ch3). It was
    one square room, its corner open to the sky beside the shop's back wall,
    the shop's purple on its south side. Now the office and, through an
    opening in its west wall, the storage leg; every wall closes on the next.
    alone: this file's own model needs the south wall the shop lends it."""
    wall, base = PAL_WALL["wall"], PAL_WALL["baseboard"]
    Wx, Ex, Ny, top = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, ROOM_D - 0.10, CEIL + 0.04
    lx, ly = LEG_X0, LEG_Y0
    bx("Floor", Wx - 0.2, Ex + 0.2, 0.05, Ny + 0.2, -0.04, 0.0, COL_FLOOR); bx("Floor_Leg", lx - 0.2, Wx - 0.2, ly - 0.2, Ny + 0.2, -0.04, 0.0, COL_FLOOR)
    bx("Ceil", Wx - 0.2, Ex + 0.2, 0.08, Ny + 0.2, CEIL, top, (0.70, 0.67, 0.61, 1.0)); bx("Ceil_Leg", lx - 0.2, Wx - 0.2, ly - 0.2, Ny + 0.2, CEIL, top, (0.70, 0.67, 0.61, 1.0))
    # E, W with the arch, N with the service door
    bx("Wall_E", Ex, Ex + 0.2, 0.08, Ny + 0.2, 0.0, top, wall)
    bx("Wall_W_S", Wx - 0.2, Wx, 0.08, ARCH[0], 0.0, top, wall); bx("Wall_W_N", Wx - 0.2, Wx, ARCH[1], Ny, 0.0, top, wall); bx("Wall_W_Over", Wx - 0.2, Wx, ARCH[0], ARCH[1], ARCH[2], top, wall)
    bx("Wall_N_W", lx - 0.2, SERVICE[0], Ny, Ny + 0.2, 0.0, top, wall); bx("Wall_N_E", SERVICE[1], Ex, Ny, Ny + 0.2, 0.0, top, wall); bx("Wall_N_Over", SERVICE[0], SERVICE[1], Ny, Ny + 0.2, SERVICE[2], top, wall)
    bx("Wall_Leg_S", lx - 0.2, Wx - 0.2, ly - 0.2, ly, 0.0, top, wall); bx("Wall_Leg_W", lx - 0.2, lx, ly, Ny, 0.0, top, wall)
    # the south side: the office's own board over the shop's back wall
    y0, y1 = (-0.10, 0.13) if alone else (0.098, 0.13)
    d0, d1, dh = OFFICE_DOOR[0] - OFFICE_DOOR[2] / 2.0, OFFICE_DOOR[0] + OFFICE_DOOR[2] / 2.0, OFFICE_DOOR[3]
    m0, m1, mz0, mz1 = MIRROR
    for nm, a, b_, z0, z1 in (("a", Wx, m0, 0.0, CEIL), ("b", m0, m1, 0.0, mz0), ("c", m0, m1, mz1, CEIL), ("d", m1, d0, 0.0, CEIL), ("e", d0, d1, dh, CEIL), ("f", d1, Ex, 0.0, CEIL)):
        bx(f"Wall_S_{nm}", a, b_, y0, y1, z0, z1, wall)
    # baseboards
    for k, (a, b_, c, d) in enumerate(((Ex - 0.014, Ex, 0.13, Ny), (Wx, Wx + 0.014, 0.13, ARCH[0]), (Wx, SERVICE[0] - 0.09, Ny - 0.014, Ny), (SERVICE[1] + 0.09, Ex, Ny - 0.014, Ny), (Wx, d0 - 0.075, 0.13, 0.144), (d1 + 0.075, Ex, 0.13, 0.144),
                                       (lx, Wx - 0.2, Ny - 0.014, Ny), (lx, Wx - 0.2, ly, ly + 0.014), (lx, lx + 0.014, ly, 3.24), (lx, lx + 0.014, 4.36, Ny))):
        bx(f"Base_Stock_{k}", a, b_, c, d, 0.0, 0.14, base)
    # the arch's lining and the seam of the old wall over it
    lin = tone(COL_WOOD, 1.0)
    for nm, a, b_, z0, z1 in (("S", ARCH[0] - 0.09, ARCH[0] + 0.02, 0.0, ARCH[2] + 0.09), ("N", ARCH[1] - 0.02, ARCH[1] + 0.09, 0.0, ARCH[2] + 0.09), ("T", ARCH[0] + 0.02, ARCH[1] - 0.02, ARCH[2] - 0.02, ARCH[2] + 0.09)):
        bx(f"Arch_{nm}", Wx - 0.225, Wx + 0.025, a, b_, z0, z1, lin)
    build_floor_wear()


WALKED = (([(0.0, 0.1), (0.0, 1.3), (-0.35, 3.3)], 0.55), ([(0.0, 1.1), (-1.2, 1.4)], 0.42), ([(-0.35, 2.9), (-1.2, 3.6), (-2.3, 4.1), (-6.2, 3.85)], 0.50), ([(0.0, 1.6), (0.9, 3.0), (1.2, 4.9)], 0.50))


def build_floor_wear():
    """sheet vinyl in half-metre squares, one mesh, with the lanes people walk
    and the casters' oval worn into it. The wear was flat boards on the floor."""
    c = 0.25
    V, F, C = [], [], []
    A, GREY = COL_FLOOR, (0.44, 0.38, 0.32, 1.0)
    def worn(x, y):
        best = 0.0
        for path, w in WALKED:
            for (ax, ay), (cx, cy) in zip(path, path[1:]):
                dx, dy = cx - ax, cy - ay
                t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
                best = max(best, 1.0 - math.hypot(x - ax - t * dx, y - ay - t * dy) / (w * (0.8 + 0.5 * rnd(round(x * 4), round(y * 4)))))
        best = max(best, 1.25 - math.hypot(x + 0.35, (y - 3.75) * 1.1) / 0.52)
        return max(0.0, min(1.0, best * 1.5))
    for x0, x1, y0, y1 in ((-2.2, 2.2, 0.10, 5.10), (-7.0, -2.2, 2.50, 5.10)):
        nx, ny = int(round((x1 - x0) / c)), int(round((y1 - y0) / c))
        for j in range(ny):
            for i in range(nx):
                p = [(x0 + (x1 - x0) * (i + a) / nx, y0 + (y1 - y0) * (j + b_) / ny) for a, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if x1 < 0 and p[1][0] > -2.4 and not (ARCH[0] <= (p[0][1] + p[2][1]) / 2.0 <= ARCH[1]):
                    continue
                q = len(V); F.append([q, q + 1, q + 2, q + 3])
                ti, tj = int((p[0][0] + 10.0) / 0.5 + 0.01), int(p[0][1] / 0.5 + 0.01)
                k = 0.93 + 0.10 * rnd(ti, tj) + (0.045 if (ti + tj) % 2 else -0.03)
                for x, y in p:
                    V.append((x, y, 0.005)); w = 0.55 * worn(x, y)
                    C.append(tone(tuple(A[n] * (1 - w) + GREY[n] * w for n in range(3)) + (1.0,), k))
    o = make_mesh("Floor_Vinyl", V, F, A)
    if o is not None and bpy is not None:
        me = o.data
        layer = me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes.get("Col")
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                layer.data[li].color = C[vi]


# The desk sits AGAINST the north wall (2026-09-07: "a desk in the
# center of the room, not against a wall like desks normally are"),
# shifted west so it clears the service door at x 0.75..1.65. Every
# desk-anchored prop below is offset by DESK_DX / DESK_DY from its
# original authoring.
DESK_DX, DESK_DY = -0.35, 1.05


def build_desk():
    dx, dy = 0.0 + DESK_DX, ROOM_D-1.5 + DESK_DY
    # draft 5: the top runs from the wall to 4.13. When the room grew by 0.2 m
    # (2026-09-25) the desk went north with the wall and what lies on it did
    # not: the notebook hung 7 cm over its front edge, the coda's folder, map
    # and Polaroid lay on the air in front of it, the drawers stood out of it.
    y0, y1 = 4.13, ROOM_D - 0.115
    ym, dk = (y0 + y1) / 2.0, (0.34, 0.24, 0.16, 1.0)
    make_chamfer_box("Desk_Top", (dx, ym, 0.74), (1.80, y1 - y0, 0.04), COL_WOOD, chamfer=0.01)
    make_box("Desk_Apron_F", (dx, y0 + 0.05, 0.68), (1.66, 0.025, 0.08), dk); bx("Desk_Apron_B", dx - 0.83, dx + 0.83, y1 - 0.06, y1 - 0.035, 0.36, 0.72, dk)
    for sg in (-1, 1): bx(f"Desk_Apron_{sg:+d}", dx + sg * 0.84 - 0.0125, dx + sg * 0.84 + 0.0125, y0 + 0.06, y1 - 0.06, 0.60, 0.72, dk)
    for li in range(4):
        lx, ly = dx+(-0.84,+0.84,-0.84,+0.84)[li], (y0 + 0.06, y0 + 0.06, y1 - 0.06, y1 - 0.06)[li]
        make_lathe(f"Desk_Leg_{li}", (lx, ly, 0.0),
                   [(0.025, 0.0), (0.035, 0.05), (0.022, 0.10), (0.03, 0.22), (0.038, 0.30), (0.026, 0.42), (0.026, 0.65), (0.034, 0.68), (0.034, 0.72)],
                   COL_WOOD, segments=8)
    # Papers in piles, every sheet on the one under it (two of three hung over the desk)
    for pi, (px, py, n) in enumerate(((0.42, 4.80, 5), (-0.79, 4.88, 7), (-1.06, 4.60, 3))):
        for q in range(n):
            make_rot_box(f"Papers_{pi}_Stock_{q}", (px + 0.012 * (rnd(pi, q) - 0.5), py + 0.012 * (rnd(pi, q, 2) - 0.5), 0.766 + q * 0.0125), (0.20, 0.27, 0.012), tone(P.PAPER, 0.90 + 0.10 * rnd(pi, q, 3)) if (pi + q) % 4 else INKS[(pi * 3 + q) % 7], yaw=0.14 * (rnd(pi, q, 4) - 0.5))
    # Monitor + keyboard
    my = 4.86
    make_lathe("Monitor_Foot", (dx, my, 0.76), [(0.0, 0.0), (0.12, 0.0), (0.11, 0.012), (0.04, 0.022), (0.0, 0.022)], (0.14, 0.15, 0.17, 1.0), segments=14)
    make_box("Monitor_Neck", (dx, my + 0.02, 0.85), (0.06, 0.03, 0.16), (0.14, 0.15, 0.17, 1.0))
    make_chamfer_box("Monitor", (dx, my, 1.05), (0.50, 0.04, 0.30), (0.06, 0.08, 0.10, 1.0), chamfer=0.008); make_soft_box("Monitor_Back", (dx, my + 0.035, 1.05), (0.34, 0.05, 0.20), (0.08, 0.10, 0.12, 1.0), round=0.4, rings=6, segments=10)
    make_box("Monitor_Screen", (dx, my - 0.022, 1.05), (0.46, 0.004, 0.26), (0.18, 0.22, 0.28, 1.0))
    make_chamfer_box("Keyboard", (dx, 4.65, 0.771), (0.42, 0.15, 0.022), (0.32, 0.30, 0.32, 1.0), chamfer=0.005)
    for r in range(4):
        bx(f"Keyboard_Keys_Stock_{r}", dx - 0.20, dx + 0.20, 4.590 + r * 0.034, 4.616 + r * 0.034, 0.782, 0.790, (0.56, 0.54, 0.54, 1.0))
    make_soft_box("Mouse", (-0.06, 4.70, 0.776), (0.06, 0.10, 0.032), (0.34, 0.32, 0.34, 1.0), round=0.6, rings=6, segments=8)
    # the book he has been reading for three days, face down (ch2)
    make_prism("Desk_Reading_Book", (0.40, 4.30, 0.762), [(-0.13, 0.0), (0.13, 0.0), (0.02, 0.030), (-0.02, 0.030)], 0.25, (0.74, 0.34, 0.26, 1.0), axis='Y')

# draft 5: the cabinets stood in the room with their backs to it, their drawers
# to the shop's wall, the coffee maker hanging over their side and the toy's
# shelf on nothing. They stand against the W wall now and open to the room.
FILE_X0, FILE_X1, FILE_Y = -2.195, -1.60, (0.72, 1.225, 1.73)


def build_filing():
    x0, x1 = FILE_X0, FILE_X1
    for ci in range(2):
        a, b_ = FILE_Y[ci] + 0.003, FILE_Y[ci + 1] - 0.003
        cy = (a + b_) / 2.0
        grey = (0.62, 0.62, 0.58, 1.0) if ci == 0 else (0.56, 0.58, 0.55, 1.0)
        make_chamfer_box(f"Filing_{ci}", ((x0 + x1) / 2.0, cy, 0.665), (x1 - x0, b_ - a, 1.27), grey, chamfer=0.008); bx(f"Filing_{ci}_Kick", x0 + 0.02, x1 - 0.04, a + 0.01, b_ - 0.01, 0.0, 0.03, (0.20, 0.20, 0.20, 1.0))
        for di in range(4):
            z = 1.145 - di * 0.305
            make_box(f"Filing_{ci}_Drawer_{di}", (x1 + 0.009, cy, z), (0.018, b_ - a - 0.035, 0.285), tone(grey, 1.22), chamfer=0.004)
            make_tube(f"Filing_{ci}_Pull_{di}", [(x1 + 0.018, cy - 0.06, z - 0.02), (x1 + 0.045, cy - 0.055, z - 0.02), (x1 + 0.045, cy + 0.055, z - 0.02), (x1 + 0.018, cy + 0.06, z - 0.02)], 0.010, (0.40, 0.40, 0.38, 1.0), segments=6)
            make_box(f"Filing_{ci}_Label_{di}", (x1 + 0.021, cy, z + 0.065), (0.006, 0.10, 0.045), (0.92, 0.90, 0.84, 1.0))
    # what is stacked on them beside the coffee
    for q in range(4):
        make_rot_box(f"Filing_Top_Stock_{q}", (-1.88, 0.92, 1.316 + q * 0.031), (0.27, 0.21, 0.030), (KRAFT, BOARD, (0.40, 0.46, 0.40, 1.0), BOARD)[q], yaw=0.10 * (rnd(q, 8) - 0.5))

def build_cal():
    # "a calendar of cats from 2022 that nobody has had the heart to take down"
    x, y, z = ROOM_W/2.0-0.10, 2.78, 1.62
    paper = (0.93, 0.90, 0.82, 1.0)
    bx("Calendar", x - 0.012, x, y - 0.20, y + 0.20, z - 0.30, z + 0.30, paper)
    f = x - 0.012
    bx("Calendar_Picture", f - 0.004, f, y - 0.18, y + 0.18, z + 0.02, z + 0.28, (0.52, 0.68, 0.72, 1.0)); bx("Calendar_Sill", f - 0.006, f - 0.004, y - 0.18, y + 0.18, z + 0.02, z + 0.075, (0.70, 0.52, 0.40, 1.0))
    # (named Kitty: the splat tool takes every *_Cat_* for a live animal and leaves it out of the picture)
    cat = (0.88, 0.56, 0.26, 1.0)               # one sitting cat: a shape
    def disc(nm, yy, zz, r, ry, c, d=0.008):
        n = 14
        pts = [(yy + r * math.cos(2 * math.pi * k / n), zz + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
        make_prism(nm, (f - d, y, z), [(a - y, b_ - z) for a, b_ in pts], 0.008, c, axis='X')
    disc("Calendar_Kitty_Stock_b", y, z + 0.115, 0.058, 0.066, cat); disc("Calendar_Kitty_Stock_h", y, z + 0.205, 0.040, 0.034, cat, 0.010)
    for sg in (-1, 1): make_prism(f"Calendar_Kitty_Stock_e{sg}", (f - 0.010, y + sg * 0.026, z + 0.235), [(-0.013, 0.0), (0.013, 0.0), (sg * 0.006, 0.028)], 0.008, cat, axis='X'); disc(f"Calendar_Kitty_Stock_i{sg}", y + sg * 0.015, z + 0.208, 0.006, 0.007, (0.16, 0.18, 0.12, 1.0), 0.016)
    make_tube("Calendar_Kitty_Stock_t", [(f - 0.008, y - 0.020, z + 0.062), (f - 0.008, y - 0.085, z + 0.060), (f - 0.008, y - 0.112, z + 0.078), (f - 0.008, y - 0.115, z + 0.118)], 0.010, cat, segments=6)
    for r in range(5):
        for c in range(7):
            bx(f"Calendar_Days_Stock_{r}{c}", f - 0.003, f, y - 0.175 + c * 0.0505, y - 0.133 + c * 0.0505, z - 0.265 + r * 0.044, z - 0.230 + r * 0.044, (0.80, 0.78, 0.72, 1.0) if (r * 7 + c) % 5 else (0.84, 0.62, 0.56, 1.0))
    bx("Calendar_Band", f - 0.004, f, y - 0.18, y + 0.18, z - 0.035, z + 0.012, (0.62, 0.24, 0.22, 1.0)); make_cyl("Calendar_Nail", (x - 0.012, y, z + 0.312), 0.012, 0.03, (0.40, 0.40, 0.42, 1.0), axis='X', segments=8)

BULB_UP = 0.30       # draft 5: the bulb hung at 1.67 m, in everybody's face; the .tscn's light went up with it


def build_bulb():
    # "lit by a single overhead with a pull chain" — the bulb is the
    # room's only light (fluorescents removed, hero-prop pass)
    # draft 4: the ceiling box, the cord, a socket, a bulb that is a bulb, the chain and its pull
    y, z = ROOM_D/2.0, CEIL + BULB_UP
    make_lathe("Bulb_Ceiling_Box", (0.0, y, CEIL-0.03), [(0.0, 0.0), (0.05, 0.0), (0.05, 0.03), (0.0, 0.03)], P.METAL_BLACK, segments=12)
    make_tube("Bulb_Cord", [(0.0, y, CEIL-0.03), (0.0, y, z-0.66)], 0.012, P.METAL_BLACK, segments=6)
    make_lathe("Bulb_Socket", (0.0, y, z-0.74), [(0.0, 0.0), (0.024, 0.0), (0.026, 0.05), (0.018, 0.08), (0.0, 0.08)], (0.36, 0.30, 0.22, 1.0), segments=10)
    make_lathe("Bulb_Glass", (0.0, y, z-0.93), [(0.0, 0.0), (0.03, 0.008), (0.053, 0.04), (0.058, 0.075), (0.048, 0.115), (0.030, 0.155), (0.022, 0.19), (0.0, 0.19)], (0.96, 0.86, 0.46, 1.0), segments=14)
    make_tube("Bulb_PullChain", [(0.028, y, z-0.70), (0.050, y, z-0.74), (0.052, y, z-1.10)], 0.009, (0.58, 0.58, 0.56, 1.0), segments=6)
    make_lathe("Bulb_Pull", (0.052, y, z-1.15), [(0.0, 0.0), (0.016, 0.006), (0.018, 0.035), (0.010, 0.05), (0.0, 0.05)], (0.44, 0.34, 0.22, 1.0), segments=8)

def build_ceiling_infra():
    make_smoke_detector("Smoke", (0.95, 1.75, CEIL))
    make_hvac_vent("HVAC", (-ROOM_W/4.0, ROOM_D-0.62, CEIL), width=0.80, depth=0.40)
    # draft 5: the conduit the bulb hangs from and a boxed duct down the east
    # side: the ceiling was one grey sheet
    make_tube("Conduit", [(0.0, ROOM_D/2.0, CEIL - 0.02), (-2.17, ROOM_D/2.0, CEIL - 0.02), (-2.185, ROOM_D/2.0, CEIL - 0.06), (-2.185, ROOM_D/2.0, 2.05)], 0.014, (0.60, 0.60, 0.58, 1.0), segments=6)
    for k, x in enumerate((-0.55, -1.15, -1.75)): make_box(f"Conduit_Clip_{k}", (x, ROOM_D/2.0, CEIL - 0.016), (0.03, 0.06, 0.032), (0.50, 0.50, 0.50, 1.0))
    duct = (0.66, 0.67, 0.67, 1.0)
    bx("Duct", 1.72, 2.19, 0.135, ROOM_D - 0.105, CEIL - 0.27, CEIL - 0.002, duct)
    for k in range(5): bx(f"Duct_Seams_Stock_{k}", 1.705, 2.195, 0.55 + k * 1.02, 0.59 + k * 1.02, CEIL - 0.285, CEIL - 0.001, tone(duct, 0.86))
    bx("Duct_Grille", 1.708, 1.72, 1.62, 2.12, CEIL - 0.22, CEIL - 0.06, tone(duct, 0.70))
    for k in range(5): bx(f"Duct_Grille_Slats_Stock_{k}", 1.700, 1.710, 1.64, 2.10, CEIL - 0.21 + k * 0.03, CEIL - 0.196 + k * 0.03, tone(duct, 1.12))
    # the ceiling's own boards: battens over the joints, a stain with a soft edge by the vent
    for k in range(4): bx(f"Ceil_Battens_Stock_x{k}", -2.19, 1.70, 0.95 + k * 1.22, 1.00 + k * 1.22, CEIL - 0.012, CEIL, (0.62, 0.59, 0.53, 1.0))
    for k in range(6): bx(f"Ceil_Battens_Stock_l{k}", -6.95 + k * 0.90, -6.90 + k * 0.90, 2.52, 5.08, CEIL - 0.012, CEIL, (0.62, 0.59, 0.53, 1.0))


def _fig_box(N, x, y, z, w, d, h, c):
    bx(N, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, c)


def build_backoffice_detail():
    """Scene-standard deep pass (2026-07-12). The comic-shop back
    room (43 instances, vol6) was walls + a desk + filing cabinets.
    Adds the working clutter of a comics back office: stacked
    cardboard long-boxes of back issues, a glowing light table for
    inking, an articulated desk lamp, a rolling office chair, a
    corkboard of pinned pages on the north wall, a coffee maker on
    the filing cabinets, taped wall shelving with trade spines, and
    desk clutter (art boards, mug, pen cup).
    Draft 5: every one of them against or on what carries it (the corkboard
    hung 26 cm off its wall, the light table 40 cm, the coffee maker half off
    its cabinet, the book tops lay on closed lids); the longboxes are boxes;
    "stacked with long boxes and cartons of new releases still in their
    shrink-wrap" down the east wall."""
    import math as _m
    # ── the EAST wall: a steel rack of longboxes, then stacks on the floor ──
    rack("Rack_E", 1.70, 2.19, 1.10, 2.24, 1.92, (0.12, 0.62, 1.12), seed=3, facing="W")
    for k in range(3):
        longbox(f"LongBox_1_{k}", 1.90 + 0.02 * (k % 2), 2.58, k * 0.238, L=0.56, w=0.31, along="X", seed=20 + k, col=KRAFT if k % 2 else BOARD, lid=k < 2)
        longbox(f"LongBox_4_{k}", 1.89 - 0.02 * (k % 2), 2.93, k * 0.238, L=0.56, w=0.31, along="X", seed=24 + k, lid=k != 2) if k < 2 else None
    for k in range(2):
        carton("Cartons_E", 1.93, 3.42 + 0.02 * k, k * 0.30, 0.46, 0.42, 0.30, tone(KRAFT, 1.05), seed=k)
    carton("Cartons_E", 1.92, 3.40, 0.605, 0.27, 0.36, 0.20, BOARD, seed=2, wrap=True)
    carton("Bundles_E", 1.42, 3.44, 0.0, 0.29, 0.38, 0.24, BOARD, seed=3, wrap=True); carton("Bundles_E", 1.44, 3.46, 0.245, 0.28, 0.37, 0.17, BOARD, seed=5, wrap=True)
    # ── Light table (glowing inking surface) on the WEST wall ──
    ltx, lty = -1.895, 2.62
    make_chamfer_box("LightTable_Top", (ltx, lty, 0.775), (0.58, 0.82, 0.07), (0.30, 0.32, 0.36, 1.0), chamfer=0.01)
    make_box("LightTable_Glass", (ltx, lty, 0.814), (0.48, 0.72, 0.008), (0.92, 0.94, 0.86, 1.0))
    make_rot_box("LightTable_Page", (ltx + 0.05, lty + 0.05, 0.821), (0.30, 0.40, 0.006), (0.96, 0.95, 0.92, 1.0), yaw=0.08)
    for q, (a, b_, w_, h_) in enumerate(((-0.06, 0.10, 0.11, 0.13), (0.07, 0.10, 0.10, 0.13), (0.0, -0.07, 0.24, 0.15))):
        make_rot_box(f"LightTable_Panels_Stock_{q}", (ltx + 0.05 + a, lty + 0.05 + b_, 0.8255), (w_, h_, 0.003), (0.62, 0.66, 0.72, 1.0), yaw=0.08)
    make_tube("LightTable_Pencil", [(ltx - 0.17, lty - 0.20, 0.827), (ltx - 0.10, lty - 0.05, 0.827)], 0.008, (0.84, 0.62, 0.20, 1.0), segments=6)
    for sgn in (-1, +1):
        make_box(f"LightTable_Leg_{sgn:+d}", (ltx, lty + sgn * 0.36, 0.72), (0.52, 0.04, 0.05), STEEL)
        for e in (-1, 1): make_tube(f"LightTable_Legs_Stock_{sgn}{e}", [(ltx + e * 0.24, lty + sgn * 0.36, 0.0), (ltx + e * 0.24, lty + sgn * 0.36, 0.72)], 0.019, STEEL, segments=8)
    bx("LightTable_Shelf", ltx - 0.25, ltx + 0.25, lty - 0.38, lty + 0.38, 0.22, 0.245, STEEL)
    for q in range(5): make_rot_box(f"LightTable_Boards_Stock_{q}", (ltx, lty + 0.10, 0.256 + q * 0.02), (0.40, 0.46, 0.018), tone(BOARD, 0.86 + 0.05 * (q % 3)), yaw=0.06 * (q - 2))
    make_tube("LightTable_Roll", [(ltx - 0.05, lty - 0.34, 0.29), (ltx + 0.02, lty - 0.20, 0.29)], 0.042, (0.90, 0.88, 0.80, 1.0), segments=10)
    # ── Articulated desk lamp on the desk: a base, two arms with their joints, a shade ──
    # (the .tscn's practical stands at the head: it stays where it was)
    lx, ly = -0.65 + DESK_DX, 3.75 + DESK_DY
    black = (0.20, 0.22, 0.26, 1.0)
    make_lathe("DeskLamp_Base", (lx, ly, 0.76), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.015), (0.03, 0.03), (0.0, 0.03)], black, segments=16)
    make_tube("DeskLamp_Arm1", [(lx, ly, 0.78), (lx + 0.02, ly + 0.03, 1.02)], 0.012, black, segments=6); make_tube("DeskLamp_Arm2", [(lx + 0.02, ly + 0.03, 1.02), (lx + 0.30, ly, 1.19)], 0.012, black, segments=6)
    make_blob("DeskLamp_Joint", (lx + 0.02, ly + 0.03, 1.02), 0.022, black, noise=0.0, rings=5, segments=8, squash=1.0)
    make_lathe("DeskLamp_Head", (lx + 0.33, ly, 1.085), [(0.085, 0.0), (0.078, 0.0), (0.030, 0.085), (0.0, 0.085), (0.0, 0.115), (0.035, 0.11), (0.045, 0.085)], black, segments=16, loop=True)
    make_blob("DeskLamp_Bulb", (lx + 0.33, ly, 1.142), 0.034, (0.98, 0.92, 0.72, 1.0), noise=0.0, rings=6, segments=9, squash=1.0)
    # ── Rolling office chair south of the desk ──
    # The chair faces the desk: its BACK is on the far side from the
    # desk (2026-09-07: it shipped with the back between seat and
    # desk, "facing the wrong direction away from the desk", and the
    # back floated 2 cm above the seat — "exploded"). Two posts now
    # carry the back off the seat.
    ch_x, ch_y = 0.0 + DESK_DX, 2.7 + DESK_DY
    seat = (0.16, 0.16, 0.18, 1.0); arm = (0.12, 0.12, 0.14, 1.0)
    make_cyl("Chair_Column", (ch_x, ch_y, 0.28), 0.03, 0.42, arm, segments=10)
    make_soft_box("Chair_Seat", (ch_x, ch_y, 0.50), (0.48, 0.46, 0.09), seat, round=0.35, puff=0.08, rings=8, segments=14)
    make_soft_box("Chair_Back", (ch_x, ch_y - 0.235, 0.84), (0.43, 0.075, 0.46), seat, round=0.35, rings=8, segments=14)
    make_tube("Chair_BackPost_0", [(ch_x, ch_y - 0.05, 0.45), (ch_x, ch_y - 0.25, 0.47), (ch_x, ch_y - 0.285, 0.60), (ch_x, ch_y - 0.265, 0.86)], 0.020, arm, segments=6)
    for sgn in (-1, +1):
        make_tube(f"Chair_Arm_{sgn:+d}", [(ch_x + sgn * 0.17, ch_y + 0.02, 0.46), (ch_x + sgn * 0.275, ch_y + 0.02, 0.47), (ch_x + sgn * 0.275, ch_y + 0.02, 0.66)], 0.015, arm, segments=6); make_soft_box(f"Chair_ArmPad_{sgn:+d}", (ch_x + sgn * 0.275, ch_y + 0.02, 0.675), (0.06, 0.25, 0.035), seat, round=0.4, rings=6, segments=8)
    # the hub the column and the star arms meet in (2026-09-23: column,
    # arms and casters were three separate floating things)
    make_lathe("Chair_Hub", (ch_x, ch_y, 0.065), [(0.0, 0.0), (0.05, 0.0), (0.05, 0.05), (0.034, 0.08), (0.0, 0.08)], (0.10, 0.10, 0.12, 1.0), segments=12)
    for k in range(5):
        a = k * (2 * _m.pi / 5) + 0.3
        make_tube(f"Chair_Star_Stock_{k}", [(ch_x + _m.cos(a) * 0.03, ch_y + _m.sin(a) * 0.03, 0.105), (ch_x + _m.cos(a) * 0.27, ch_y + _m.sin(a) * 0.27, 0.078)], 0.018, (0.10, 0.10, 0.12, 1.0), segments=6)
        make_cyl(f"Chair_Star_Stock_w{k}", (ch_x + _m.cos(a) * 0.27, ch_y + _m.sin(a) * 0.27, 0.032), 0.032, 0.045, (0.06, 0.06, 0.07, 1.0), segments=10, axis='X')
    # ── Corkboard of pinned pages, ON the NORTH wall ──
    W = ROOM_D - 0.10
    make_box("Corkboard", (0.0, W - 0.012, 1.6), (1.40, 0.024, 0.90), (0.56, 0.42, 0.26, 1.0))
    for nm, x0, x1, z0, z1 in (("L", -0.74, -0.70, 1.11, 2.09), ("R", 0.70, 0.74, 1.11, 2.09), ("B", -0.70, 0.70, 1.11, 1.15), ("T", -0.70, 0.70, 2.05, 2.09)):
        bx(f"Corkboard_Frame_{nm}", x0, x1, W - 0.040, W, z0, z1, (0.30, 0.22, 0.14, 1.0))
    for i, (px, pz, col) in enumerate([(-0.45, 1.8, (0.94, 0.92, 0.86)), (0.1, 1.87, (0.72, 0.78, 0.86)),
                                       (0.5, 1.7, (0.94, 0.92, 0.86)), (-0.2, 1.4, (0.90, 0.82, 0.72)),
                                       (0.4, 1.33, (0.94, 0.92, 0.86)), (-0.55, 1.36, (0.88, 0.90, 0.80)), (0.12, 1.52, (0.94, 0.90, 0.72))]):
        make_box(f"Cork_Page_{i}", (px, W - 0.027, pz), (0.24, 0.006, 0.30), (*col, 1.0))
        for q in range(3):       # panels and lines, nothing to read
            bx(f"Cork_Page_{i}_Ink_Stock_{q}", px - 0.10, px + (0.10 if q != 1 else 0.02), W - 0.0325, W - 0.030, pz + 0.05 - q * 0.075, pz + 0.105 - q * 0.075, tone(INKS[(i + q) % 7], 1.1) if q == i % 3 else (0.56, 0.56, 0.58, 1.0))
        make_cyl(f"Cork_Pin_{i}", (px, W - 0.040, pz + 0.12), 0.012, 0.02,
                 [(0.8,0.2,0.2,1),(0.2,0.4,0.8,1),(0.9,0.8,0.2,1)][i%3], segments=8, axis='Y')
    # ── the Mr. Coffee on the filing cabinets, facing the room ──
    cmx, cmy, ct = -1.87, 1.56, 1.30
    dkc = (0.16, 0.16, 0.18, 1.0)
    make_chamfer_box("CoffeeMaker_Body", (cmx - 0.09, cmy, ct + 0.165), (0.10, 0.21, 0.33), dkc, chamfer=0.012); make_chamfer_box("CoffeeMaker_Head", (cmx + 0.02, cmy, ct + 0.285), (0.19, 0.21, 0.09), dkc, chamfer=0.012)
    make_chamfer_box("CoffeeMaker_Warmer", (cmx + 0.02, cmy, ct + 0.014), (0.20, 0.21, 0.028), (0.10, 0.10, 0.11, 1.0), chamfer=0.006)
    make_lathe("CoffeeMaker_Carafe", (cmx + 0.035, cmy, ct + 0.028), [(0.0, 0.0), (0.058, 0.0), (0.070, 0.03), (0.070, 0.08), (0.048, 0.125), (0.050, 0.145), (0.0, 0.145)], (0.32, 0.21, 0.15, 1.0), segments=14)
    make_tube("CoffeeMaker_Handle", [(cmx + 0.085, cmy, ct + 0.15), (cmx + 0.135, cmy, ct + 0.14), (cmx + 0.135, cmy, ct + 0.07), (cmx + 0.098, cmy, ct + 0.055)], 0.011, dkc, segments=6)
    make_box("CoffeeMaker_Switch", (cmx + 0.117, cmy + 0.06, ct + 0.285), (0.006, 0.03, 0.02), (0.82, 0.24, 0.18, 1.0))
    make_lathe("Coffee_Tin", (-2.06, 1.32, ct), [(0.0, 0.0), (0.055, 0.0), (0.055, 0.15), (0.058, 0.15), (0.058, 0.165), (0.0, 0.165)], (0.56, 0.22, 0.18, 1.0), segments=14)
    # ── wall shelf with trade spines (west wall over the light table) ──
    make_box("WallShelf_Plank", (-2.08, 2.62, 1.7), (0.24, 1.24, 0.03), (0.44, 0.34, 0.24, 1.0))
    for bi_, by_ in enumerate((2.15, 3.09)):
        make_prism(f"WallShelf_Bracket_{bi_}", (-2.20, by_, 1.685), [(0.0, 0.0), (0.0, -0.17), (0.03, -0.17), (0.20, -0.02), (0.20, 0.0)], 0.028, (0.30, 0.28, 0.26, 1.0), axis='Y')
    u, k = 2.03, 0
    while u < 3.18:
        t = 0.028 + 0.030 * rnd(k, 31); h = 0.24 + 0.045 * rnd(k, 32)
        if 2.60 < u < 2.68: u += 0.09
        bx(f"WallShelf_Books_Stock_{k}", -2.19, -2.01 + 0.012 * rnd(k, 33), u, u + t - 0.003, 1.715, 1.715 + h, tone(INKS[int(rnd(k, 34) * 7) % 7], 0.75 + 0.35 * rnd(k, 35)), open_faces={'-Z'}); u += t; k += 1
    # ── Desk clutter: art boards + mug + pen cup ──
    # draft 5: flat on the desk (they lay 5 cm over it, the telephone through them)
    make_rot_box("Desk_ArtBoard_0", (0.02, 4.42, 0.764), (0.32, 0.42, 0.008), (0.94, 0.93, 0.88, 1.0), yaw=0.04); make_rot_box("Desk_ArtBoard_1", (0.05, 4.44, 0.772), (0.30, 0.40, 0.008), (0.90, 0.90, 0.84, 1.0), yaw=-0.10)
    for q, (a, b_, w_, h_) in enumerate(((-0.07, 0.10, 0.10, 0.12), (0.05, 0.10, 0.11, 0.12), (-0.01, -0.06, 0.23, 0.16))):
        make_rot_box(f"Desk_ArtBoard_Ink_Stock_{q}", (0.05 + a, 4.44 + b_, 0.7772), (w_, h_, 0.003), (0.60, 0.62, 0.66, 1.0), yaw=-0.10)
    make_lathe("Desk_Mug", (0.7 + DESK_DX, 4.45, 0.76), [(0.0, 0.0), (0.036, 0.0), (0.041, 0.01), (0.041, 0.095), (0.035, 0.095), (0.033, 0.03), (0.0, 0.03)], (0.30, 0.44, 0.52, 1.0), segments=14); make_cyl("Desk_Mug_Coffee", (0.7 + DESK_DX, 4.45, 0.838), 0.035, 0.006, (0.20, 0.12, 0.08, 1.0), segments=12)
    make_tube("Desk_Mug_Handle", [(0.7 + DESK_DX + 0.036, 4.45, 0.835), (0.7 + DESK_DX + 0.068, 4.45, 0.825), (0.7 + DESK_DX + 0.066, 4.45, 0.795), (0.7 + DESK_DX + 0.036, 4.45, 0.785)], 0.009, (0.30, 0.44, 0.52, 1.0), segments=6)
    px, py = -0.75 + DESK_DX, 4.36
    make_lathe("Desk_PenCup", (px, py, 0.76), [(0.0, 0.0), (0.043, 0.0), (0.045, 0.11), (0.038, 0.11), (0.037, 0.02), (0.0, 0.02)], (0.26, 0.28, 0.34, 1.0), segments=12)
    for k in range(5):
        a = k * 1.257
        make_tube(f"Desk_Pens_Stock_{k}", [(px + 0.010 * _m.cos(a), py + 0.010 * _m.sin(a), 0.785), (px + 0.036 * _m.cos(a), py + 0.036 * _m.sin(a), 0.93 + 0.012 * k)], 0.008, [(0.1,0.1,0.1,1),(0.2,0.3,0.7,1),(0.7,0.2,0.2,1),(0.1,0.5,0.3,1),(0.84,0.62,0.20,1)][k], segments=5)


def rack(N, x0, x1, y0, y1, h, shelves, seed=0, facing="W"):
    """a steel stockroom rack: four punched uprights, braces, shelves with a lip,
    longboxes on them with their ends to the room"""
    for a in (x0, x1 - 0.035):
        for b_ in (y0, y1 - 0.035): bx(f"{N}_Steel_Stock_U{a:.2f}{b_:.2f}", a, a + 0.035, b_, b_ + 0.035, 0.0, h, STEEL)
    along = "Y" if facing in "EW" else "X"
    for k, z in enumerate(shelves):
        bx(f"{N}_Steel_Stock_S{k}", x0, x1, y0, y1, z - 0.025, z, tone(STEEL, 1.15))
        if along == "Y":
            f = (x0 - 0.006, x0 + 0.012) if facing == "W" else (x1 - 0.012, x1 + 0.006); bx(f"{N}_Steel_Stock_L{k}", f[0], f[1], y0, y1, z - 0.045, z + 0.006, tone(STEEL, 0.85))
        else:
            f = (y0 - 0.006, y0 + 0.012) if facing == "S" else (y1 - 0.012, y1 + 0.006); bx(f"{N}_Steel_Stock_L{k}", x0, x1, f[0], f[1], z - 0.045, z + 0.006, tone(STEEL, 0.85))
        gap = (shelves[k + 1] if k + 1 < len(shelves) else h + 0.26) - z - 0.05
        a, e = (y0, y1) if along == "Y" else (x0, x1)
        u = a + 0.05; n = 0
        while u + 0.31 < e - 0.02:
            r = rnd(seed, k, n)
            c = u + 0.155
            P_ = (lambda off: ((x0 + x1) / 2.0 + off, c)) if along == "Y" else (lambda off: (c, (y0 + y1) / 2.0 + off))
            if r < 0.72:
                m = 2 if gap > 0.52 and rnd(seed, k, n, 1) > 0.35 else 1
                for q in range(m):
                    px, py = P_(0.0)
                    longbox(f"{N}_Boxes_Stock_{k}{n}{q}", px, py, z + q * 0.238, ends=((-1,) if facing in "WS" else (1,)), along="X" if along == "Y" else "Y", L=(x1 - x0 if along == "Y" else y1 - y0) - 0.04, w=0.295, seed=seed * 97 + k * 11 + n * 3 + q, col=KRAFT if rnd(seed, k, n, q, 2) > 0.3 else BOARD, lid=not (q == m - 1 and rnd(seed, k, n, 4) > 0.72))
            elif r < 0.90:
                px, py = P_(0.0); carton(f"{N}_Bundles", px, py, z, 0.38 if along == "Y" else 0.28, 0.28 if along == "Y" else 0.38, min(gap - 0.05, 0.16 + 0.16 * rnd(seed, n, k)), BOARD, seed=seed * 50 + k * 10 + n, wrap=True)
            u += 0.325; n += 1


def build_storage_leg():
    """THE STORAGE, the L's long leg (draft 5): "an L of storage and office ...
    stacked with long boxes and cartons of new releases still in their
    shrink-wrap" (ch3). Steel racks of longboxes down its north side, the
    week's cartons and bundles on pallets down its south, a hand truck ("He's
    gonna want to send the strong one out to the truck", ch12), a step
    ladder, and at its far end the door the fifth key opens: the "long-box
    storage room", shut."""
    lx, ly, ny = LEG_X0, LEG_Y0, ROOM_D - 0.10
    rack("Rack_N0", -6.85, -4.95, ny - 0.62, ny - 0.02, 2.05, (0.12, 0.66, 1.18, 1.68), seed=7, facing="S"); rack("Rack_N1", -4.85, -2.95, ny - 0.62, ny - 0.02, 2.05, (0.12, 0.66, 1.18, 1.68), seed=11, facing="S")
    # two pallets on the south side
    for k, x in enumerate((-3.35, -4.72)):
        y = ly + 0.52
        for q in range(5): bx(f"Pallet_{k}_Stock_t{q}", x - 0.55, x + 0.55, y - 0.44 + q * 0.19, y - 0.33 + q * 0.19, 0.095, 0.115, (0.66, 0.54, 0.38, 1.0))
        for q in range(3): bx(f"Pallet_{k}_Stock_b{q}", x - 0.53 + q * 0.48, x - 0.43 + q * 0.48, y - 0.44, y + 0.44, 0.0, 0.095, (0.56, 0.45, 0.31, 1.0))
    n = 0
    for (x, y, z, sx, sy, sz, w_) in ((-3.62, 2.86, .115, .50, .40, .34, False), (-3.08, 2.84, .115, .50, .40, .34, False), (-3.60, 3.25, .115, .50, .34, .26, True), (-3.09, 3.26, .115, .48, .34, .30, True),
                                      (-3.60, 2.87, .455, .48, .40, .32, False), (-3.09, 2.86, .455, .46, .38, .24, True), (-3.58, 3.24, .378, .46, .32, .24, True), (-3.58, 2.88, .775, .46, .38, .30, False),
                                      (-4.99, 2.86, .115, .48, .42, .32, False), (-4.46, 2.86, .115, .48, .42, .32, False), (-4.98, 3.27, .115, .46, .32, .30, True), (-4.45, 3.27, .115, .46, .32, .22, True), (-4.72, 2.86, .435, .50, .40, .34, False)):
        carton("Cartons_Leg", x, y, z, sx, sy, sz, tone(KRAFT, 0.94 + 0.14 * rnd(n, 9)), seed=n, wrap=w_); n += 1
    # stacked longboxes in the corner by the door
    for q in range(4): longbox(f"LongBox_L_{q}", -6.62 + 0.02 * (q % 2), 2.90, q * 0.238, along="Y", L=0.66, w=0.31, seed=60 + q, lid=q < 3)
    for q in range(3): longbox(f"LongBox_M_{q}", -6.26 - 0.015 * (q % 2), 2.92, q * 0.238, along="Y", L=0.66, w=0.31, seed=66 + q, col=BOARD if q == 1 else KRAFT)
    # the hand truck against the south wall
    hx, hy, red = -5.62, ly + 0.10, (0.66, 0.20, 0.16, 1.0)
    for sg in (-1, 1):
        make_tube(f"HandTruck_Rail_{sg:+d}", [(hx + sg * 0.17, hy + 0.215, 0.034), (hx + sg * 0.17, hy + 0.20, 0.12), (hx + sg * 0.17, hy + 0.04, 1.16), (hx + sg * 0.12, hy + 0.05, 1.27)], 0.016, red, segments=8); make_cyl(f"HandTruck_Wheel_{sg:+d}", (hx + sg * 0.23, hy + 0.13, 0.12), 0.12, 0.055, (0.10, 0.10, 0.11, 1.0), axis='X', segments=16)
    make_tube("HandTruck_Handle", [(hx - 0.12, hy + 0.05, 1.27), (hx + 0.12, hy + 0.05, 1.27)], 0.016, red, segments=8); make_tube("HandTruck_Axle", [(hx - 0.23, hy + 0.13, 0.12), (hx + 0.23, hy + 0.13, 0.12)], 0.012, STEEL, segments=6)
    for sg in (-1, 1): make_tube(f"HandTruck_Strut_{sg:+d}", [(hx + sg * 0.17, hy + 0.19, 0.20), (hx + sg * 0.17, hy + 0.13, 0.12)], 0.013, red, segments=6)
    for q, z in enumerate((0.36, 0.62, 0.88)): make_tube(f"HandTruck_Rung_{q}", [(hx - 0.17, hy + 0.20 - (z - 0.10) * 0.151, z), (hx + 0.17, hy + 0.20 - (z - 0.10) * 0.151, z)], 0.013, red, segments=6)
    make_rot_box("HandTruck_Plate", (hx, hy + 0.31, 0.030), (0.42, 0.24, 0.018), STEEL, roll=0.06)
    # the storage room's door, shut, in the end wall
    c, w_, h = 3.80, 0.92, 2.06
    oak = (0.46, 0.36, 0.26, 1.0)
    bx("Store_Door", lx, lx + 0.045, c - w_ / 2, c + w_ / 2, 0.012, h, oak)
    for nm, a, b_, z0, z1 in (("L", c - w_ / 2 - 0.09, c - w_ / 2, 0.0, h + 0.09), ("R", c + w_ / 2, c + w_ / 2 + 0.09, 0.0, h + 0.09), ("T", c - w_ / 2, c + w_ / 2, h, h + 0.09)): bx(f"Store_Door_Frame_{nm}", lx, lx + 0.065, a, b_, z0, z1, tone(COL_WOOD, 0.9))
    for q, (z0, z1) in enumerate(((0.22, 0.92), (1.06, 1.90))): bx(f"Store_Door_Panel_{q}", lx + 0.045, lx + 0.057, c - w_ / 2 + 0.14, c + w_ / 2 - 0.14, z0, z1, tone(oak, 0.86))
    make_cyl("Store_Door_Rose", (lx + 0.052, c + 0.37, 0.99), 0.034, 0.014, (0.70, 0.62, 0.40, 1.0), axis='X', segments=12); make_blob("Store_Door_Knob", (lx + 0.085, c + 0.37, 0.99), 0.030, (0.70, 0.62, 0.40, 1.0), noise=0.0, rings=6, segments=10, squash=1.0); make_cyl("Store_Door_Lock", (lx + 0.052, c + 0.37, 1.14), 0.026, 0.014, (0.74, 0.60, 0.30, 1.0), axis='X', segments=12)
    # a broom and a dust pan by it, a step ladder folded against the racks' end
    make_tube("Broom_Pole", [(lx + 0.22, 4.44, 0.18), (lx + 0.045, 4.44, 1.42)], 0.013, (0.72, 0.56, 0.34, 1.0), segments=6); make_prism("Broom_Head", (lx + 0.225, 4.44, 0.0), [(-0.045, 0.0), (0.05, 0.0), (0.025, 0.20), (-0.02, 0.20)], 0.30, (0.78, 0.64, 0.34, 1.0), axis='Y')
    # above the pallets, a plank shelf of supplies on the south wall
    bx("Leg_Shelf", -5.10, -2.75, ly, ly + 0.30, 1.62, 1.65, (0.44, 0.34, 0.24, 1.0))
    for q, x in enumerate((-4.95, -3.92, -2.90)): make_prism(f"Leg_Shelf_Bracket_{q}", (x, ly, 1.62), [(0.0, 0.0), (0.0, -0.20), (0.03, -0.20), (0.26, -0.02), (0.26, 0.0)], 0.03, (0.30, 0.28, 0.26, 1.0), axis='X')
    u, q = -5.04, 0
    while u < -2.95:
        t = 0.20 + 0.16 * rnd(q, 81); hh = 0.16 + 0.16 * rnd(q, 82)
        if rnd(q, 83) > 0.18: make_box(f"Leg_Supplies_Stock_{q}", (u + t / 2, ly + 0.15, 1.65 + hh / 2), (t - 0.02, 0.24, hh), (KRAFT, BOARD, (0.44, 0.52, 0.56, 1.0), (0.56, 0.40, 0.34, 1.0))[q % 4], chamfer=0.006); bx(f"Leg_Supplies_Stock_{q}l", u + 0.05, u + t - 0.07, ly + 0.27, ly + 0.274, 1.65 + hh * 0.3, 1.65 + hh * 0.7, (0.94, 0.92, 0.86, 1.0))
        u += t; q += 1


def build_hero_props():
    """2026-08-03 hero-prop pass — the props the vol6 office scenes
    revolve around."""
    iron = (0.20, 0.19, 0.20, 1.0)
    # THE SPEAK & SPELL — 1978 original, battered, cracked lower-left
    # corner, on the shelf above the file cabinet. Grille is its own
    # emissive object so the red glow can read (dim ch12, red ch21).
    # draft 5: on the W wall, over the cabinets where they stand now (it hung on
    # nothing in the middle of the wall's corner); the .tscn's toy and its
    # frames moved with it: 0.60 m west, 0.10 m north
    tx, ty = -2.05, 1.10
    make_box("SpeakSpell_Shelf", (-2.045, ty, 1.62), (0.31, 0.62, 0.035), (0.44, 0.32, 0.20, 1.0))
    for k, yy in enumerate((ty - 0.24, ty + 0.24)):
        make_prism(f"SpeakSpell_Shelf_Bracket_{k}", (-2.20, yy, 1.6025), [(0.0, 0.0), (0.0, -0.15), (0.03, -0.15), (0.24, -0.02), (0.24, 0.0)], 0.028, (0.30, 0.28, 0.26, 1.0), axis='Y')
    # (pass 456) the toy itself (_props.objects.make_speak_spell): handle,
    # display, grille, forty keys. It was a red block with a tan patch. The
    # crack in its corner stays.
    from _props.objects import make_speak_spell
    make_speak_spell("SpeakSpell", tx, ty, 1.6375, yaw=-1.5708)
    make_box("SpeakSpell_Crack", (tx - 0.115, ty - 0.085, 1.6745), (0.022, 0.004, 0.0012), (0.30, 0.06, 0.05, 1.0))
    # "walk to the back and unplug it. You know which outlet" (ch12)
    make_tube("SpeakSpell_Cord", [(tx - 0.02, ty + 0.10, 1.647), (tx - 0.08, ty + 0.20, 1.647), (-2.185, ty + 0.24, 1.645), (-2.188, ty + 0.30, 1.52), (-2.178, 1.435, 1.47)], 0.010, (0.14, 0.14, 0.15, 1.0), segments=6)
    # One-way mirror to the sales floor (installed 1983) — WEST of the
    # door (2026-10-09: the shop has it there; the two sets disagreed)
    # draft 5: a pane in a real hole: from this side you see the shop's floor
    m0, m1, z0, z1 = MIRROR
    for nm, a, b_, c, d in (("L", m0 - 0.08, m0 + 0.02, z0 - 0.075, z1 + 0.075), ("R", m1 - 0.02, m1 + 0.08, z0 - 0.075, z1 + 0.075), ("B", m0 + 0.02, m1 - 0.02, z0 - 0.075, z0 + 0.015), ("T", m0 + 0.02, m1 - 0.02, z1 - 0.015, z1 + 0.075)):
        bx(f"OneWay_Mirror_Frame_{nm}", a, b_, 0.10, 0.17, c, d, (0.30, 0.26, 0.22, 1.0))
    bx("OneWay_Mirror", m0, m1, 0.055, 0.063, z0, z1, (0.40, 0.48, 0.52, 0.30))
    # Desk drawer pedestal (top drawer takes the slip; green folder
    # in the second)
    make_chamfer_box("Desk_Pedestal", (0.62 + DESK_DX, 3.52 + DESK_DY, 0.38), (0.52, 0.70, 0.68), (0.40, 0.30, 0.20, 1.0), chamfer=0.008); bx("Desk_Pedestal_Foot", 0.38 + DESK_DX, 0.86 + DESK_DX, 4.27, 4.89, 0.0, 0.045, (0.24, 0.17, 0.11, 1.0))
    for di in range(3):
        make_box(f"Desk_Drawer_{di}", (0.62 + DESK_DX, 3.165 + DESK_DY, 0.62 - di * 0.21), (0.44, 0.02, 0.17), (0.36, 0.26, 0.17, 1.0), chamfer=0.004)
        make_tube(f"Desk_Drawer_{di}_Pull", [(0.62 + DESK_DX - 0.055, 3.155 + DESK_DY, 0.62 - di * 0.21), (0.62 + DESK_DX - 0.05, 3.130 + DESK_DY, 0.62 - di * 0.21), (0.62 + DESK_DX + 0.05, 3.130 + DESK_DY, 0.62 - di * 0.21), (0.62 + DESK_DX + 0.055, 3.155 + DESK_DY, 0.62 - di * 0.21)], 0.010, iron, segments=6)
    # Desk phone (Rick's long calls)
    # (pass 456) a telephone: "The phone rings" (ch12 n71) framed a black box
    from _props.objects import make_desk_phone
    make_desk_phone("Desk_Phone", 0.55 + DESK_DX, 3.72 + DESK_DY, 0.76)   # on the desk, its keys toward the chair (south)
    # Overturned milk crate — Sam's seat, opposite the desk
    # draft 5: a crate, its lattice over a dark inside (a red cube with a lid),
    # and clear of the chair, whose wheels stood in it
    from _props.objects import make_milk_crate
    cx_, cy_, red = -0.86, 2.92, (0.66, 0.24, 0.20, 1.0)
    make_milk_crate("Milk_Crate", cx_, cy_, 0.0, s=0.36, h=0.32, color=red, upside_down=True)
    make_box("Milk_Crate_Inside", (cx_, cy_, 0.158), (0.325, 0.325, 0.296), (0.34, 0.12, 0.11, 1.0), chamfer=0.0)
    for k in range(3): bx(f"Milk_Crate_Top_Stock_{k}", cx_ - 0.165, cx_ + 0.165, cy_ - 0.12 + k * 0.10, cy_ - 0.08 + k * 0.10, 0.306, 0.322, red)
    # Mini-fridge + floor safe (one of the six keys)
    # against the E wall's face (2026-09-25: 27 cm off it since the widening)
    fx, fy, cream = ROOM_W/2.0 - 0.375, 0.75, (0.82, 0.80, 0.76, 1.0)
    make_chamfer_box("Mini_Fridge", (fx + 0.02, fy, 0.45), (0.50, 0.55, 0.80), cream, chamfer=0.012); bx("Mini_Fridge_Feet", fx - 0.20, fx + 0.24, fy - 0.24, fy + 0.24, 0.0, 0.05, (0.20, 0.20, 0.21, 1.0))
    make_chamfer_box("Mini_Fridge_Door", (fx - 0.255, fy, 0.46), (0.045, 0.545, 0.77), tone(cream, 1.05), chamfer=0.012); make_tube("Mini_Fridge_Handle", [(fx - 0.278, fy - 0.20, 0.44), (fx - 0.310, fy - 0.20, 0.46), (fx - 0.310, fy - 0.20, 0.68), (fx - 0.278, fy - 0.20, 0.70)], 0.012, iron, segments=6)
    bx("Mini_Fridge_Badge", fx - 0.2805, fx - 0.2775, fy + 0.10, fy + 0.20, 0.76, 0.79, (0.60, 0.62, 0.64, 1.0))
    for q, (yy, zz) in enumerate(((0.66, 0.60), (0.86, 0.52))): make_rot_box(f"Mini_Fridge_Note_{q}", (fx - 0.281, yy, zz), (0.005, 0.10, 0.13), ((0.96, 0.90, 0.52, 1.0), BOARD)[q])
    # on it: a microwave, a paper bag folded over
    make_chamfer_box("Fridge_Microwave", (fx + 0.03, fy, 0.985), (0.36, 0.48, 0.25), (0.20, 0.20, 0.22, 1.0), chamfer=0.01); bx("Fridge_Microwave_Door", fx - 0.158, fx - 0.150, fy - 0.10, fy + 0.22, 0.885, 1.085, (0.10, 0.11, 0.12, 1.0)); bx("Fridge_Microwave_Keys", fx - 0.156, fx - 0.150, fy - 0.215, fy - 0.125, 0.885, 1.085, (0.44, 0.45, 0.47, 1.0))
    # in the NE corner, east of the service door's swing (x 0.75..1.65) — 2026-09-25: it stood in it
    sx_, sy_, grn = 1.92, 4.40, (0.24, 0.25, 0.28, 1.0)
    make_chamfer_box("Office_Safe", (sx_, sy_, 0.31), (0.50, 0.50, 0.54), grn, chamfer=0.015); bx("Office_Safe_Foot", sx_ - 0.21, sx_ + 0.21, sy_ - 0.21, sy_ + 0.21, 0.0, 0.045, tone(grn, 0.6))
    make_chamfer_box("Office_Safe_Door", (sx_, sy_ - 0.257, 0.31), (0.42, 0.025, 0.46), tone(grn, 1.25), chamfer=0.006)
    make_cyl("Safe_Dial", (sx_ - 0.05, sy_ - 0.285, 0.35), 0.050, 0.035, (0.60, 0.62, 0.64, 1.0), axis='Y', segments=18); make_cyl("Safe_Lock", (sx_ - 0.05, sy_ - 0.275, 0.24), 0.018, 0.012, (0.74, 0.60, 0.30, 1.0), axis='Y', segments=10)
    make_tube("Safe_Handle", [(sx_ + 0.09, sy_ - 0.27, 0.35), (sx_ + 0.09, sy_ - 0.30, 0.35), (sx_ + 0.15, sy_ - 0.30, 0.31)], 0.012, (0.60, 0.62, 0.64, 1.0), segments=6)
    for q in range(2): make_cyl(f"Safe_Hinge_{q}", (sx_ + 0.222, sy_ - 0.262, 0.17 + 0.28 * q), 0.016, 0.07, (0.50, 0.51, 0.53, 1.0), segments=8)
    for q in range(6): make_rot_box(f"Safe_Top_Stock_{q}", (sx_ - 0.02, sy_ + 0.02, 0.588 + q * 0.016), (0.32, 0.24, 0.015), INKS[(q * 3) % 7] if q % 2 else BOARD, yaw=0.12 * (rnd(q, 6) - 0.5))
    # The office door, standing open 90 degrees against the E side of the
    # jamb (as the shop sees it), the slide bolt Sam did not realize was there
    oak = (0.40, 0.30, 0.20, 1.0)
    make_box("Office_Door_Leaf", (0.45, 0.585, 1.025), (0.04, 0.87, 2.01), oak, chamfer=0.003)
    for sg, nm in ((-1, "W"), (1, "E")):
        for q, (z0, z1) in enumerate(((0.20, 0.90), (1.06, 1.88))):
            bx(f"Office_Door_Panels_Stock_{nm}{q}", 0.45 + (sg * 0.02 if sg > 0 else -0.030), 0.45 + (0.030 if sg > 0 else -0.02), 0.29, 0.88, z0, z1, tone(oak, 0.84)); bx(f"Office_Door_Panels_Stock_{nm}{q}f", 0.45 + (0.028 if sg > 0 else -0.036), 0.45 + (0.036 if sg > 0 else -0.028), 0.35, 0.82, z0 + 0.07, z1 - 0.07, tone(oak, 1.06))
        make_cyl(f"Office_Door_Rose_{nm}", (0.45 + sg * 0.026, 0.945, 0.98), 0.032, 0.012, (0.70, 0.62, 0.40, 1.0), axis='X', segments=12)
    make_blob("Office_Door_Knob", (0.392, 0.945, 0.98), 0.030, (0.70, 0.62, 0.40, 1.0), noise=0.0, rings=6, segments=10, squash=1.0); make_blob("Office_Door_Knob_E", (0.508, 0.945, 0.98), 0.030, (0.70, 0.62, 0.40, 1.0), noise=0.0, rings=6, segments=10, squash=1.0)
    for q, z in enumerate((0.25, 1.05, 1.82)): make_cyl(f"Office_Door_Hinge_{q}", (0.462, 0.147, z), 0.013, 0.10, (0.56, 0.50, 0.36, 1.0), segments=8)
    # two clipboards on nails on the E wall, over the cartons
    for q, (yy, zz) in enumerate(((3.36, 1.52), (3.66, 1.46))):
        X = ROOM_W/2.0 - 0.10
        bx(f"Clipboard_{q}", X - 0.016, X, yy - 0.115, yy + 0.115, zz - 0.16, zz + 0.16, (0.50, 0.36, 0.22, 1.0)); bx(f"Clipboard_{q}_Sheet", X - 0.024, X - 0.016, yy - 0.10, yy + 0.10, zz - 0.145, zz + 0.115, (0.94, 0.93, 0.88, 1.0)); bx(f"Clipboard_{q}_Clip", X - 0.034, X - 0.016, yy - 0.05, yy + 0.05, zz + 0.115, zz + 0.150, STEEL)
        for k in range(6): bx(f"Clipboard_{q}_Lines_Stock_{k}", X - 0.026, X - 0.024, yy - 0.085 + 0.05 * (k % 3), yy + 0.085, zz - 0.125 + k * 0.037, zz - 0.117 + k * 0.037, (0.48, 0.48, 0.52, 1.0))
    # the bolt, on the leaf's free stile where it meets the jamb when shut
    make_box("Office_Bolt_Plate", (0.425, 0.93, 1.20), (0.012, 0.15, 0.06), iron)
    make_tube("Office_Door_Bolt_Barrel", [(0.408, 0.87, 1.20), (0.408, 0.995, 1.20)], 0.012, (0.60, 0.62, 0.64, 1.0), segments=8); make_tube("Office_Door_Bolt_Knob", [(0.408, 0.915, 1.20), (0.380, 0.915, 1.20)], 0.010, (0.60, 0.62, 0.64, 1.0), segments=6)
    # Service/back door in the N wall, with its deadbolt
    # draft 5: a steel door IN its opening. It was a grey board on a solid
    # wall and its deadbolt was inside the wall behind it. Rick checks this
    # bolt (ch1); Sam comes in by this door (ch3); Maya locks it, tests the
    # deadbolt, and tests it again (ch12). Every part that belongs to the
    # leaf begins Service_Door: strip that prefix and the door stands open on
    # the alley (build_alley_2026_12 in the shop's builder).
    x0, x1, h = SERVICE
    Ny = ROOM_D - 0.10
    steel, dkf = (0.44, 0.45, 0.44, 1.0), (0.30, 0.27, 0.25, 1.0)
    for nm, a, b_, z0, z1 in (("L", x0 - 0.08, x0 + 0.03, 0.0, h + 0.08), ("R", x1 - 0.03, x1 + 0.08, 0.0, h + 0.08), ("T", x0 + 0.03, x1 - 0.03, h - 0.03, h + 0.08)): bx(f"Service_Frame_{nm}", a, b_, Ny - 0.022, Ny + 0.19, z0, z1, dkf)
    bx("Service_Sill", x0 + 0.03, x1 - 0.03, Ny - 0.02, Ny + 0.19, 0.0, 0.016, (0.52, 0.52, 0.50, 1.0))
    a, b_ = x0 + 0.032, x1 - 0.032
    bx("Service_Door", a, b_, Ny + 0.030, Ny + 0.080, 0.018, h - 0.032, steel); bx("Service_Door_Kick", a + 0.03, b_ - 0.03, Ny + 0.024, Ny + 0.030, 0.05, 0.32, (0.60, 0.61, 0.62, 1.0))
    for q, (z0, z1) in enumerate(((0.42, 0.94), (1.24, 1.92))):       # a pressed panel's edges
        for nm, p, r, zz0, zz1 in (("l", a + 0.12, a + 0.145, z0, z1), ("r", b_ - 0.145, b_ - 0.12, z0, z1), ("b", a + 0.145, b_ - 0.145, z0, z0 + 0.025), ("t", a + 0.145, b_ - 0.145, z1 - 0.025, z1)): bx(f"Service_Door_Press_Stock_{q}{nm}", p, r, Ny + 0.022, Ny + 0.030, zz0, zz1, tone(steel, 0.84))
    lx_ = b_ - 0.075                                                 # the latch stile (E), the hinges W
    make_cyl("Service_Door_Rose", (lx_, Ny + 0.022, 0.98), 0.034, 0.016, (0.66, 0.66, 0.64, 1.0), axis='Y', segments=14); make_tube("Service_Door_Lever", [(lx_, Ny + 0.016, 0.98), (lx_, Ny - 0.030, 0.98), (lx_ - 0.115, Ny - 0.034, 0.985)], 0.012, (0.66, 0.66, 0.64, 1.0), segments=8)
    make_cyl("Service_Door_Deadbolt_Rose", (lx_, Ny + 0.020, 1.14), 0.040, 0.020, (0.74, 0.60, 0.30, 1.0), axis='Y', segments=16); make_box("Service_Deadbolt", (lx_, Ny - 0.004, 1.14), (0.022, 0.030, 0.062), (0.78, 0.64, 0.32, 1.0), chamfer=0.004)
    make_box("Service_Bolt_Plate", (b_ - 0.10, Ny + 0.026, 1.46), (0.17, 0.010, 0.070), iron); make_tube("Service_Bolt_Barrel", [(b_ - 0.20, Ny + 0.006, 1.46), (b_ + 0.012, Ny + 0.006, 1.46)], 0.014, (0.60, 0.62, 0.64, 1.0), segments=8); make_tube("Service_Bolt_Knob", [(b_ - 0.13, Ny + 0.006, 1.46), (b_ - 0.13, Ny - 0.026, 1.45)], 0.011, (0.60, 0.62, 0.64, 1.0), segments=6)
    make_cyl("Service_Door_Peephole", ((a + b_) / 2.0, Ny + 0.026, 1.52), 0.014, 0.012, (0.70, 0.66, 0.50, 1.0), axis='Y', segments=10)
    for q, z in enumerate((0.26, 1.04, 1.84)): make_cyl(f"Service_Hinge_{q}", (a + 0.004, Ny + 0.016, z), 0.014, 0.11, (0.52, 0.52, 0.50, 1.0), segments=8)
    make_box("Service_Closer", ((a + b_) / 2.0 - 0.18, Ny - 0.006, h - 0.10), (0.26, 0.055, 0.055), (0.40, 0.40, 0.40, 1.0), chamfer=0.008); make_tube("Service_Closer_Arm", [((a + b_) / 2.0 - 0.08, Ny - 0.036, h - 0.075), ((a + b_) / 2.0 + 0.10, Ny - 0.10, h - 0.02), ((a + b_) / 2.0 + 0.02, Ny - 0.022, h + 0.03)], 0.011, (0.40, 0.40, 0.40, 1.0), segments=6)
    # the south wall east of the shop door: the breaker box, a coat on its hooks
    bx("Breaker_Box", 1.02, 1.38, 0.13, 0.20, 1.18, 1.72, (0.56, 0.58, 0.58, 1.0)); bx("Breaker_Door", 1.035, 1.365, 0.20, 0.212, 1.20, 1.70, (0.62, 0.64, 0.64, 1.0)); make_box("Breaker_Latch", (1.33, 0.218, 1.45), (0.03, 0.014, 0.05), iron)
    make_tube("Breaker_Conduit", [(1.20, 0.155, 1.72), (1.20, 0.155, CEIL)], 0.020, (0.60, 0.60, 0.58, 1.0), segments=8)
    bx("Coat_Rail", 0.62, 0.94, 0.13, 0.152, 1.62, 1.70, tone(COL_WOOD, 1.1))
    for q, x in enumerate((0.69, 0.87)): make_tube(f"Coat_Hook_{q}", [(x, 0.152, 1.67), (x, 0.200, 1.655), (x, 0.205, 1.69)], 0.010, iron, segments=6)
    make_soft_box("Coat_Apron", (0.87, 0.185, 1.32), (0.24, 0.07, 0.70), (0.30, 0.34, 0.44, 1.0), round=0.35, rings=8, segments=10)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Three cues; the Speak & Spell on its shelf exists (marker
    only). Built: RICK'S NOTEBOOK ("the spiral notebook he had been
    keeping for her since Sunday. The notebook is open.") — open on
    the desk, its note page showing (the page carries the "note"
    cue: the list on its standard page).
    """
    make_box("Desk_Notebook", (-0.25 + DESK_DX, 3.35 + DESK_DY, 0.766), (0.18, 0.24, 0.012), (0.30, 0.44, 0.58, 1.0))
    make_box("Desk_Notebook_Wire", (-0.25 + DESK_DX, 3.476 + DESK_DY, 0.767), (0.18, 0.010, 0.014), (0.55, 0.56, 0.58, 1.0))
    make_box("Notebook_Note_Page", (-0.25 + DESK_DX, 3.34 + DESK_DY, 0.7735), (0.16, 0.21, 0.003), (0.94, 0.93, 0.88, 1.0))
    make_box("Note_Page_List_Lines", (-0.25 + DESK_DX, 3.36 + DESK_DY, 0.7755), (0.10, 0.12, 0.001), (0.36, 0.36, 0.40, 1.0))
    # ── 2026-09-03 · vol6 ch3_coda (re-homed off the street): "a small
    # folder in front of him. The folder contains three things." The
    # hand-drawn map with a single building circled in red ink; the 1974
    # Polaroid of Thomas in front of the Graustark storefront; F.T.'s
    # note, which goes back in its envelope, which goes in "the small
    # fireproof box under the desk — the one the store was sold with
    # in 1984". Open on the desk edge in front of the chair.
    # (pass 587) THE FOLDER IS TUESDAY NIGHT'S. "The folder contains the contents of the envelope
    # Maya delivered on Monday" (ch3_coda n9): the map, the Polaroid, the envelope lay open on
    # this desk in all six chapters of the back office, a 2052 interlude among them. He puts
    # them in the fireproof box at n21. The coda's view only.
    make_box("Folder__cosmic_comics_back_office_coda", (0.0 + DESK_DX, 3.21 + DESK_DY, 0.763), (0.30, 0.18, 0.006), (0.62, 0.56, 0.42, 1.0))
    make_box("Folder_Tab__cosmic_comics_back_office_coda", (0.13 + DESK_DX, 3.305 + DESK_DY, 0.7635), (0.06, 0.012, 0.005), (0.58, 0.52, 0.38, 1.0))
    make_box("Map__cosmic_comics_back_office_coda", (-0.02 + DESK_DX, 3.21 + DESK_DY, 0.767), (0.20, 0.14, 0.002), (0.94, 0.92, 0.84, 1.0))
    for mi, (mx, my, mw, md) in enumerate(((-0.09, 3.21, 0.004, 0.11), (-0.04, 3.24, 0.09, 0.003),
                                           (0.01, 3.19, 0.004, 0.09), (0.03, 3.16, 0.10, 0.003))):
        make_box(f"Map_Street_{mi}__cosmic_comics_back_office_coda", (mx + DESK_DX, my + DESK_DY, 0.7685), (mw, md, 0.001), (0.30, 0.30, 0.34, 1.0))
    make_cyl("Map_Red_Circle__cosmic_comics_back_office_coda", (0.045 + DESK_DX, 3.235 + DESK_DY, 0.7685), 0.016, 0.001, (0.82, 0.14, 0.10, 1.0), segments=12)
    make_box("Polaroid__cosmic_comics_back_office_coda", (0.06 + DESK_DX, 3.17 + DESK_DY, 0.769), (0.088, 0.107, 0.002), (0.96, 0.95, 0.92, 1.0))
    make_box("Polaroid_Image__cosmic_comics_back_office_coda", (0.06 + DESK_DX, 3.178 + DESK_DY, 0.7705), (0.076, 0.076, 0.001), (0.52, 0.48, 0.40, 1.0))
    make_box("Polaroid_Figure__cosmic_comics_back_office_coda", (0.058 + DESK_DX, 3.170 + DESK_DY, 0.7715), (0.016, 0.040, 0.0005), (0.30, 0.34, 0.46, 1.0))
    make_box("Envelope__cosmic_comics_back_office_coda", (-0.06 + DESK_DX, 3.265 + DESK_DY, 0.769), (0.16, 0.09, 0.003), (0.90, 0.86, 0.76, 1.0))
    make_box("Envelope_Flap_Line__cosmic_comics_back_office_coda", (-0.06 + DESK_DX, 3.28 + DESK_DY, 0.7708), (0.14, 0.001, 0.0005), (0.60, 0.54, 0.44, 1.0))
    make_box("Fireproof_Box", (-0.45 + DESK_DX, 3.55 + DESK_DY, 0.12), (0.36, 0.28, 0.24), (0.28, 0.28, 0.30, 1.0))
    make_box("Fireproof_Box_Lid_Seam", (-0.45 + DESK_DX, 3.409 + DESK_DY, 0.19), (0.34, 0.002, 0.004), (0.14, 0.14, 0.15, 1.0))
    make_box("Fireproof_Box_Latch", (-0.45 + DESK_DX, 3.405 + DESK_DY, 0.14), (0.05, 0.008, 0.06), (0.64, 0.62, 0.56, 1.0))
    make_box("Fireproof_Box_Handle", (-0.45 + DESK_DX, 3.55 + DESK_DY, 0.255), (0.14, 0.02, 0.03), (0.20, 0.20, 0.22, 1.0))


def build_draft4_2026_09():
    """DRAFT 4 (2026-09-18): the forearm patch at Rick's place, coffee rings,
    ink, pin holes; D3, what everything is plugged into. Draft 5 put the
    walked lanes and the casters' oval into the floor itself
    (build_floor_wear) and led each cord along what carries it."""
    from _props.detail import make_scuff_band, make_wall_outlet, make_cord_run
    dx, dy = 0.0 + DESK_DX, ROOM_D-1.5 + DESK_DY
    dkc = (0.16, 0.16, 0.18, 1.0)
    # ── WEAR ──
    make_box("Wear_Forearm", (dx - 0.02, 4.20, 0.7615), (0.40, 0.09, 0.003), (0.52, 0.40, 0.28, 1.0))
    for ri, (rx, ry) in enumerate(((-1.72, 1.35), (-1.68, 1.46), (-1.75, 1.12))):
        make_cyl(f"Wear_Ring_W_{ri}", (rx, ry, 1.3012), 0.040, 0.0024, (0.42, 0.34, 0.26, 1.0), segments=14)
    make_box("Wear_Ink_Spot", (-1.895 + 0.21, 2.62 - 0.30, 0.8185), (0.05, 0.04, 0.002), (0.12, 0.12, 0.16, 1.0))
    for hi, (hx, hz) in enumerate(((-0.62, 1.95), (-0.35, 1.62), (0.30, 1.98), (0.62, 1.30), (0.05, 1.25))):
        make_cyl(f"Wear_PinHole_{hi}", (hx, ROOM_D - 0.126, hz), 0.006, 0.004, (0.30, 0.22, 0.14, 1.0), axis='Y', segments=6)
    # ── D3 ──
    make_box("Power_Strip", (dx - 0.20, dy + 0.27, 0.025), (0.30, 0.06, 0.05), (0.86, 0.86, 0.82, 1.0))
    for si in range(4):
        make_box(f"Power_Strip_Socket_{si}", (dx - 0.31 + si * 0.07, dy + 0.27, 0.052), (0.03, 0.03, 0.006), (0.30, 0.30, 0.30, 1.0))
    make_wall_outlet("Outlet_N_1", (dx - 0.20, ROOM_D), axis='X', face_sign=-1, z=0.30, aged=True)
    make_tube("Cord_1", [(dx - 0.06, dy + 0.29, 0.03), (dx - 0.03, ROOM_D - 0.125, 0.05), (dx - 0.12, ROOM_D - 0.122, 0.20), (dx - 0.20, ROOM_D - 0.125, 0.29)], 0.011, dkc, segments=6)
    make_tube("Cord_2", [(dx + 0.05, 5.075, 0.35), (dx + 0.02, 5.03, 0.14), (dx - 0.10, dy + 0.27, 0.058)], 0.011, dkc, segments=6)
    make_tube("Cord_3", [(-0.65 + DESK_DX, 5.075, 0.35), (-0.62 + DESK_DX, 5.03, 0.12), (dx - 0.31, dy + 0.27, 0.058)], 0.011, dkc, segments=6)
    # the coffee maker's and the toy's outlet on the W wall
    make_wall_outlet("Outlet_W_1", (-ROOM_W/2.0, 1.44), axis='Y', face_sign=1, z=1.45, aged=True)
    make_tube("Cord_4", [(-1.985, 1.60, 1.34), (-2.12, 1.60, 1.33), (-2.180, 1.50, 1.37), (-2.180, 1.45, 1.43)], 0.011, dkc, segments=6)
    make_wall_outlet("Outlet_W_2", (-ROOM_W/2.0, 3.20), axis='Y', face_sign=1, z=0.30, aged=True)
    make_tube("Cord_5", [(-2.14, 2.99, 0.74), (-2.175, 3.06, 0.62), (-2.183, 3.17, 0.40), (-2.180, 3.20, 0.32)], 0.011, dkc, segments=6)
    make_wall_outlet("Outlet_E_1", (ROOM_W/2.0, 1.06), axis='Y', face_sign=-1, z=0.30, aged=True)


def main():
    clear_scene()
    build_rooms(alone=True)
    build_desk()
    build_filing()
    build_cal()
    build_bulb()
    build_ceiling_infra()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cosmic_comics_back_office.glb"))
    print(f"\n[build_cosmic_comics_back_office] exporting to {out}")
    build_backoffice_detail()
    build_storage_leg()
    build_hero_props()
    build_hero_props_2026_09()
    build_draft4_2026_09()
    export_glb(out)

if __name__ == "__main__":
    main()
