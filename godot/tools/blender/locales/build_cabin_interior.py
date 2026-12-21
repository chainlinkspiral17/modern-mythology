"""cabin_interior — Tem's off-grid cabin, vol7's home base (29
scenes). Rebuilt 2026-08-03 hero-prop pass from the prose:

"The main room held the wood stove, the small wooden table beside
the kerosene lamp, two armchairs, a daybed where Kai had slept."
Plus: the sleeping loft above the kitchen with its ladder (Marina,
ch15), the thermometer above the door nailed there in 1979, the
writing desk in the east room with the cedar shelf ("the reader was
on the shelf where it had been since '46"), the black rotary phone
on a small table by the kitchen window, the side table by the wood
stove (the stick lives there in ch11), the cedar chest the wool
blankets come out of, the firewood basket, the copper kettle with
the dent, the coffee CONE (not a percolator), and a table that can
seat seven ("The seven stayed at the table").

No electricity: kerosene and candlelight only — the hanging oil
lamp over the table and the hurricane lantern are the practicals.

DETAIL DRAFT 5 (2026-09-17, the visual program's first background
pass — lore/_VISUAL_PROGRAM.md §3, cabin_interior is the game's
most-seen room at 31 placements): the primitive upgrade. The stove
is one turned potbelly on cast legs with an elbowed pipe into a wall
thimble; the kettle, oil lamp, hurricane lantern, basin, pitcher,
firewood basket, side-table pedestal and mason jars are lathe
profiles; the east bed and the desk come from the furniture kit
(turned legs, aprons, a made bed); the armchairs are chamfered
upholstery with rolled arms on turned feet; the cedar chest has its
straps and hasp; the vigil chair is a kit chair. Kerosene
INFRASTRUCTURE (D3 for a room with no wires): the fuel can and funnel
by the door, the match tin, the lamp's tin shade, the stovepipe
thimble. The .tscn loses the two fluorescent practicals a template
gave a cabin with no electricity and gains the lamp, lantern and
stove-door glow.

DRAFT 6 targets: the loft (deck, rail, mattress are still boxes —
turned balusters, a rope-lashed ladder); the kitchen counter's face
(a plank door, a drawer, the coffee cone as a lathe); the daybed's
blanket draped over the edge (a rot_box fold); the crow's window sill
and the Sitka trunks as lathes with bark taper; the table's SEVEN
chairs told apart (one with a cushion, one mended); Deck: the
contact sheet's establish + `insert bowls` under candlelight_low.

THE OUTSIDE + TEM'S PORCH · draft 1 (2026-10-08): twelve vol 7 porch
scenes were shot on the Millers' Texas back porch. The cabin grew a
building's outside (gable roof, foundation, siding, the stovepipe up
past the eave, the yard and the clearing's Sitkas) and the porch on its
south wall (deck, step, four posts, shed roof, rails with the coffee,
the cedar hand, the smokers' tin and the crow on them; the bench, a
chair, boots, firewood, the rain barrel, the chopping block). The
`cabin_porch` preset (Background3D) shoots it from the turnaround; its
markers are suffixed __cabin_porch. SAME DAY (the user: "The cabin
looks too small on the outside"): the roof went to a loft's pitch (ridge
~6.4 m) and the cabin grew OLAF'S SHOP, a west wing under its own lower
gable (build_shop_wing_2026_10); the truck parks in front of it.
INTERIOR DRAFT 7 (2026-10-09): the room is 8 x 8 (THE BIGGER ROOM, at
the constants). Its draft 8 targets: the table's seven chairs told apart;
the loft's balusters turned; a second rug by the daybed; the wider floor
needs its middle — a braided runner from the door, the wood box moved to
the stove's new side; and the east room's door (it is an opening).
PORCH DRAFT 2 targets: the shop's door (on its west gable) and a path
to it; the outside
is lit by the interior's rig (dim under morning_bright) — a per-preset
exterior light; the gravel road out of the clearing to the SW (cabin_
road's track); the crowns are single lathes (tiers with droop, a second
tone); the window's "square of yellow on the porch boards" at night (a
spot through the south window); moss on the roof and the step's edge;
the siding as boards with a shadow line rather than seams on a slab.

Coordinate frame: Blender Z-up, y=0 south wall with the door, +Y
into the cabin, x=±3.0, back wall y=6.0, ceiling 3.4 (raised for
the loft). glTF export remaps to Godot (x, z, -y).
"""
import os, sys
import math as _m
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.furniture import make_chair, make_table, make_bed
from _props.charred_wood import make_hexagon, make_charred_pieces
from _props import palette as P
from _props.decor import make_hanging_coat   # (2026-12-20)
from _props.geometry import join_named   # (2026-12-20)
from _props.geometry import (make_taper_cyl, clear_scene, make_box, make_cyl, make_lathe,
                             make_chamfer_box, make_tube, make_rot_box, make_prism, make_heightfield, make_blob, export_glb)
from _props.structure import make_floor, make_wall, make_ceiling, make_window
from _props.food_service import make_coffee_pots  # noqa: F401 (unused, kept for parity)

ROOM_W = 8.0; ROOM_D = 8.0; CEIL = 3.4
# THE BIGGER ROOM (2026-10-09, CLAUDE.md rule 5 + the user, 2026-10-08:
# "The cabin looks too small"). The room was 6 x 6 m for a table that seats
# seven, a daybed, two armchairs at the stove, a kitchen under a loft and an
# east room. It is 8 x 8 now. The furniture groups were authored against
# the 6 x 6 walls; each is MOVED RIGIDLY to its corner of the new plan by
# `_shift(dx, dy)` (below), which also hands the group the old wall
# constants, so a group's wall-hugging pieces land on the new walls:
#   kitchen + loft + crow window (-1, +2) · stove corner (+1, +2)
#   table + everything on it (0, +1) · daybed (-1, +0.6)
#   east room: the bed wall (+1, 0), the desk wall (+0.25, 0), partition 1.4
OLD_W = 6.0; OLD_D = 6.0
# THE ARCHITECTURE (interior draft 10, 2026-10-11, the user: "Cabin needs more
# windows, more consideration to the space, a better architecture. Not a
# box."): the flat ceiling is gone — the room is open to the roof (the
# planked underside of the gable, eight rafter pairs, a ridge beam, four
# collar ties) with three TIE BEAMS across at the eave height CEIL (the lamp
# hangs from the middle one); the loft is a real mezzanine over the kitchen
# on two turned posts, LOFT_Z its deck; the east room, "a small annex
# Eddvard added in '85", keeps a low cedar ceiling of its own; windows in
# both gables, a west window north of the shop, a second north window by
# the stove, the south-west window widened to a pair.
LOFT_Z = 2.30      # the loft deck's underside — "the cedar ceiling above the kitchen"
ANNEX_CEIL = 2.60  # the east room's ceiling
PAL_WALL = {"wall": (0.52, 0.42, 0.33, 1.0), "baseboard": (0.32, 0.22, 0.14, 1.0)}   # (pass 347) aged cedar ("the cedar wall of the cabin"); 0.62/0.46/0.32 read as orange paint
COL_FLOOR = (0.42, 0.30, 0.20, 1.0); COL_SEAM = (0.22, 0.14, 0.10, 1.0)
COL_WOOD = (0.42, 0.30, 0.18, 1.0)
COL_WOOD_DK = (0.34, 0.24, 0.15, 1.0)
COL_IRON = (0.14, 0.14, 0.16, 1.0)
COL_IRON_WM = (0.20, 0.19, 0.20, 1.0)
COL_COPPER = (0.72, 0.42, 0.22, 1.0)
COL_GLASS = (0.42, 0.52, 0.55, 0.6)
COL_WOOL = (0.42, 0.46, 0.55, 1.0)
GRAVEL = (0.35, 0.33, 0.27, 1.0)   # a tone off the yard's dirt, not a pale slab (2026-10-08: it read as a raised block)
YARD_Z = -0.40   # the ground round the cabin: the floor stands on a 0.40 m foundation (2026-10-08)


import contextlib as _ctx


@_ctx.contextmanager
def _shift(dx, dy):
    """Move every part built inside the block by (dx, dy), and give the
    block the OLD room constants (see THE BIGGER ROOM above). Wraps the
    builder's own geometry names and the two helper modules imported inside
    functions (creatures.make_crow, detail's floor wear)."""
    import _props.creatures as _C
    import _props.detail as _D
    g = globals()
    def c3(f):
        def w(name, center, *a, **k):
            return f(name, (center[0] + dx, center[1] + dy) + tuple(center[2:]), *a, **k)
        return w
    def xy(f):
        def w(name, x, y, *a, **k):
            return f(name, x + dx, y + dy, *a, **k)
        return w
    def path(f):
        def w(name, pts, *a, **k):
            return f(name, [(q[0] + dx, q[1] + dy) + tuple(q[2:]) for q in pts], *a, **k)
        return w
    saved_g, saved_m = {}, []
    for n in ("make_box", "make_cyl", "make_lathe", "make_chamfer_box", "make_rot_box", "make_taper_cyl",
              "make_prism", "make_blob", "make_wall", "make_window", "make_frame_ring"):
        saved_g[n] = g[n]; g[n] = c3(g[n])
    for n in ("make_chair", "make_table", "make_bed"):
        saved_g[n] = g[n]; g[n] = xy(g[n])
    for n in ("make_tube",):
        saved_g[n] = g[n]; g[n] = path(g[n])
    for mod, n, wrap in ((_C, "make_crow", xy), (_D, "make_traffic_wear", path),
                         (_D, "make_floor_stain", c3), (_D, "make_scuff_band", c3)):
        saved_m.append((mod, n, getattr(mod, n))); setattr(mod, n, wrap(getattr(mod, n)))
    saved_g["ROOM_W"], saved_g["ROOM_D"] = g["ROOM_W"], g["ROOM_D"]
    g["ROOM_W"], g["ROOM_D"] = OLD_W, OLD_D
    try:
        yield
    finally:
        g.update(saved_g)
        for mod, n, f in saved_m:
            setattr(mod, n, f)


def _sitka(prefix, x, y, r, h, trunk, crown):
    """A Sitka spruce on the yard: a tapered trunk under a tiered,
    drooping crown that starts a quarter of the way up."""
    make_taper_cyl(f"{prefix}_Trunk", (x, y, YARD_Z + h / 2.0), r, r * 0.35, h, trunk, segments=8)
    # (draft 5, 2026-10-08) four drooping TIERS in two greens, each skirt
    # flaring out under the one above — one cone lit khaki in the sun
    R, H = min(2.0, r * 6.5), h * 0.80
    z0 = YARD_Z + h * 0.25
    dark = (crown[0] * 0.70, crown[1] * 0.74, crown[2] * 0.72, 1.0)
    for ti, (zb, zt, rb) in enumerate(((0.00, 0.40, 1.00), (0.22, 0.62, 0.80), (0.44, 0.82, 0.58), (0.64, 1.00, 0.36))):
        rr, t = R * rb, (zt - zb) * H
        # a SKIRT: the underside rises from the drooping rim to the trunk
        # (the first try flared from a ring and read as stacked bells)
        make_lathe(f"{prefix}_Crown_T{ti}", (x, y, z0 + zb * H),
                   [(0.0, 0.16 * t), (rr, 0.0), (rr * 0.88, 0.08 * t), (rr * 0.40, 0.70 * t), (0.0, t)],
                   crown if ti % 2 == 0 else dark, segments=10)


from _props.structure import make_wall_with_openings   # (2026-10-07)

from _props.structure import make_frame_ring   # (2026-10-07: the frame boards → rings)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    # (2026-10-07, window_backing_audit) the loop unrolled: Wall_E is cut
    # (draft 10) a window in the W wall NORTH of Olaf's shop (the shop abuts y 0.4..6.1)
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(7.10, 1.625, 1.20, 1.15)])
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1, openings=[(1.450, 1.650, 1.460, 1.400), (6.200, 1.650, 1.400, 1.400)])   # (draft 14: the bed window a third larger)   # (2026-10-09) the main room's E window with the stove corner (+2)
    # the N wall built round a REAL opening for the kitchen window
    # (2026-09-23: the wall was solid, so the crow "seen through the
    # glass" on the outside sill was never in any frame)
    kw_x0, kw_x1, kw_z0, kw_z1 = -3.40, -1.80, 1.005, 2.205   # (draft 14: a pair, 1.60) (2026-10-09) with the kitchen, -1 m
    wn_x0, wn_x1 = -(ROOM_W + 0.2) / 2.0, (ROOM_W + 0.4) / 2.0   # west end flush with Wall_W's outer face: Olaf's shop abuts it (2026-10-08)
    wcol = PAL_WALL["wall"]
    # (draft 10) the N wall east of the kitchen window is cut for a SECOND window
    # by the stove (x 1.40..2.50, z 1.30..2.30), between the antlers and the pipe
    ne_x0, ne_x1, ne_z0, ne_z1 = 1.40, 2.50, 1.05, 2.30   # 2026-11-10: sill 1.05 (was 1.30)
    make_box("Wall_N", ((kw_x1 + ne_x0) / 2.0, ROOM_D, CEIL / 2.0), (ne_x0 - kw_x1, 0.20, CEIL), wcol)
    make_box("Wall_N_E", ((ne_x1 + wn_x1) / 2.0, ROOM_D, CEIL / 2.0), (wn_x1 - ne_x1, 0.20, CEIL), wcol)
    make_box("Wall_N_E_Sill", ((ne_x0 + ne_x1) / 2.0, ROOM_D, ne_z0 / 2.0), (ne_x1 - ne_x0, 0.20, ne_z0), wcol)
    make_box("Wall_N_E_Head", ((ne_x0 + ne_x1) / 2.0, ROOM_D, (ne_z1 + CEIL) / 2.0), (ne_x1 - ne_x0, 0.20, CEIL - ne_z1), wcol)
    make_box("Wall_N_W", ((wn_x0 + kw_x0) / 2.0, ROOM_D, CEIL / 2.0), (kw_x0 - wn_x0, 0.20, CEIL), wcol)
    make_box("Wall_N_Sill", ((kw_x0 + kw_x1) / 2.0, ROOM_D, kw_z0 / 2.0), (kw_x1 - kw_x0, 0.20, kw_z0), wcol)
    # (draft 12) the head over the kitchen window is cut for the LOFT'S window
    # (x -3.0..-2.2, z 2.55..3.15): from the mattress, the lean-to and the creek
    lw_x0, lw_x1, lw_z0, lw_z1 = -3.00, -2.20, 2.55, 3.15
    make_box("Wall_N_Head", ((kw_x0 + kw_x1) / 2.0, ROOM_D, (kw_z1 + lw_z0) / 2.0), (kw_x1 - kw_x0, 0.20, lw_z0 - kw_z1), wcol)
    make_box("Wall_N_Head_Top", ((kw_x0 + kw_x1) / 2.0, ROOM_D, (lw_z1 + CEIL) / 2.0), (kw_x1 - kw_x0, 0.20, CEIL - lw_z1), wcol)
    make_box("Wall_N_Head_Pier_W", ((kw_x0 + lw_x0) / 2.0, ROOM_D, (lw_z0 + lw_z1) / 2.0), (lw_x0 - kw_x0, 0.20, lw_z1 - lw_z0), wcol)
    make_box("Wall_N_Head_Pier_E", ((lw_x1 + kw_x1) / 2.0, ROOM_D, (lw_z0 + lw_z1) / 2.0), (kw_x1 - lw_x1, 0.20, lw_z1 - lw_z0), wcol)
    make_box("Wall_N_Base", (0.0, ROOM_D - 0.106, 0.08), (ROOM_W + 0.4, 0.012, 0.16), PAL_WALL["baseboard"])
    # the outside sill the crow stands on
    make_box("Kitchen_Window_OutSill", ((kw_x0 + kw_x1) / 2.0, ROOM_D + 0.275, 1.04), (1.70, 0.35, 0.04), wcol)
    make_wall_with_openings("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-2.000, 1.550, 1.700, 1.500)])   # (draft 10: a pair, 1.70) cut 2026-10-07 (window_backing_audit): the window was a pane on a solid wall
    make_wall_with_openings("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(2.250, 1.450, 0.950, 0.950)])   # (2026-10-09: with the east room's desk, +0.25) cut 2026-10-07 (window_backing_audit): the window was a pane on a solid wall
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.45), (2.0, 0.20, 0.90), PAL_WALL["wall"])
    # (draft 10) no flat ceiling: the room is open to the roof — see
    # build_architecture_2026_10(). The eave walls get a plate that meets the
    # roof's underside (it rises 0.24 m across the wall's thickness).
    for e, nm in ((0.0, "S"), (ROOM_D, "N")):
        make_box(f"Wall_{nm}_Eave_Plate", (0.0, e, CEIL + 0.13), (ROOM_W + 0.4, 0.22, 0.26), PAL_WALL["wall"])   # (an eave member: it meets the roof)
    # The thermometer above the door, nailed there in 1979
    make_box("Thermometer_Back", (0.0, 0.12, 2.60), (0.10, 0.03, 0.26), (0.82, 0.78, 0.68, 1.0))
    make_box("Thermometer_Tube", (0.0, 0.13, 2.60), (0.02, 0.02, 0.20), (0.72, 0.24, 0.20, 1.0))
    # The front door itself
    make_box("Front_Door", (0.0, 0.06, 1.05), (0.95, 0.05, 2.10), COL_WOOD_DK)
    # the door's head, up to the wall above it (2026-10-08: a 0.40 m slot
    # over the door showed the thermometer from the porch)
    make_box("Wall_S_DoorHead", (0.0, 0.0, 2.30), (0.951, 0.20, 0.40), PAL_WALL["wall"])
    make_cyl("Door_Latch", (0.36, 0.10, 1.02), 0.025, 0.04, COL_IRON, axis='Y', segments=8)
    # (pass 409) the knob on it: "The doorknob was the cedar knob Eddvard had
    # carved in '11. The knob was warm" (ch20_door n32) — turned cedar on the
    # iron rose, into the room
    make_cyl("Door_Knob_Stem", (0.36, 0.13, 1.02), 0.011, 0.022, (0.62, 0.43, 0.26, 1.0), axis='Y', segments=10)
    make_blob("Door_Knob", (0.36, 0.163, 1.02), 0.026, (0.72, 0.52, 0.32, 1.0), noise=0.04, seed=11, rings=6, segments=12, squash=0.85)
    # its OUTSIDE (2026-10-08, the porch): a board-and-batten door — four
    # boards with their seams, the Z-brace, two strap hinges and the
    # thumb-latch's handle. A flat dark slab under the porch sun was one
    # field the paint pass blotched into a disc.
    dy = 0.035 - 0.004
    for bi, bx in enumerate((-0.2375, 0.0, 0.2375)):
        make_box(f"Front_Door_Out_Seam_{bi}", (bx, dy, 1.05), (0.012, 0.008, 2.06), (0.22, 0.15, 0.10, 1.0))
    for ri, rz in enumerate((0.28, 1.82)):
        make_box(f"Front_Door_Out_Batten_{ri}", (0.0, dy - 0.012, rz), (0.86, 0.024, 0.14), (0.40, 0.29, 0.19, 1.0))
    make_prism("Front_Door_Out_Brace", (0.0, dy - 0.012, 0.0),
               [(-0.40, 0.36), (-0.27, 0.36), (0.40, 1.74), (0.27, 1.74)], 0.024, (0.40, 0.29, 0.19, 1.0), axis="Y")
    for hi, hz in enumerate((0.28, 1.82)):
        make_box(f"Front_Door_Out_Hinge_{hi}", (-0.25, dy - 0.027, hz), (0.42, 0.006, 0.05), COL_IRON)
    make_tube("Front_Door_Out_Handle", [(0.36, dy, 1.10), (0.36, dy - 0.06, 1.07), (0.36, dy - 0.06, 0.95), (0.36, dy, 0.92)],
              0.012, COL_IRON, segments=5)
    # Bedroom partition: the east room (Tem/Lena's) behind x=+1.4 (2026-10-09: was 1.0 — the east room is 2.4 m wide now)
    make_wall("East_Part", (1.4, 1.45, 0), length=2.9, height=CEIL, axis='Y', palette=PAL_WALL)
    # the east room's north wall and its door (interior draft 8): it was an
    # alcove open to the main room — "Tem's room", "the east room" in the
    # prose has a door Lena closes. The door near the partition, the plank
    # leaf standing open into the room at ~70 degrees.
    make_wall_with_openings("East_Room_Wall_N", ((1.5 + ROOM_W / 2.0 - 0.1) / 2.0, 2.90, 0), length=ROOM_W / 2.0 - 0.1 - 1.5,
                            height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=-1,
                            openings=[(1.975, 1.025, 0.85, 2.05)])
    hx, hy, ang = 1.56, 2.79, -1.22
    make_rot_box("East_Room_Door", (hx + 0.41 * _m.cos(ang), hy + 0.41 * _m.sin(ang), 1.02), (0.82, 0.04, 2.02), COL_WOOD_DK, yaw=ang)
    make_rot_box("East_Room_Door_Batten", (hx + 0.41 * _m.cos(ang) + 0.025 * _m.sin(ang), hy + 0.41 * _m.sin(ang) - 0.025 * _m.cos(ang), 1.60),
                 (0.74, 0.012, 0.12), (0.40, 0.29, 0.19, 1.0), yaw=ang)


def build_kitchen():
    """W-wall kitchenette: counter (pulled off the N wall — the old
    anchor buried its own jars inside the wall), pot rack, coffee
    CONE + carafe, mason jars, the rotary phone by the kitchen
    window."""
    # Counter, y 3.4..5.8 along the W wall
    make_box("Counter_Body", (-1.90, 4.60, 0.46), (0.70, 2.40, 0.92), (0.50, 0.38, 0.25, 1.0))   # (2026-10-09: was a flat yellow box)
    # its face (interior draft 8): three plank doors, a drawer over each,
    # turned knobs, the dark toe-kick — Olaf built it, so it is plank, not panel
    face_x = -1.55 - 0.006
    door_c, drawer_c = (0.56, 0.42, 0.27, 1.0), (0.60, 0.45, 0.29, 1.0)
    for di in range(3):
        dy = 3.40 + 0.40 + di * 0.80
        make_box(f"Counter_Door_{di}", (face_x, dy, 0.38), (0.012, 0.74, 0.56), door_c)
        for pi2 in (-1, 0, 1):
            make_box(f"Counter_Door_{di}_Seam_{pi2 + 1}", (face_x - 0.007, dy + pi2 * 0.185, 0.38), (0.002, 0.008, 0.54), (0.30, 0.22, 0.14, 1.0))
        make_cyl(f"Counter_Door_{di}_Knob", (face_x - 0.02, dy + 0.28, 0.52), 0.016, 0.03, COL_WOOD_DK, axis='X', segments=8)
        make_box(f"Counter_Drawer_{di}", (face_x, dy, 0.79), (0.012, 0.74, 0.17), drawer_c)
        make_box(f"Counter_Drawer_{di}_Pull", (face_x - 0.014, dy, 0.80), (0.016, 0.14, 0.022), COL_WOOD_DK)
    make_box("Counter_Kick", (face_x, 4.60, 0.045), (0.012, 2.40, 0.09), (0.22, 0.16, 0.10, 1.0))
    make_box("Counter_Top", (-1.90, 4.60, 0.945), (0.74, 2.46, 0.05), (0.32, 0.22, 0.14, 1.0))
    # Pour-over cone + carafe ("She had made coffee in the cabin's
    # cone… the run of the water through the grounds")
    make_cyl("Counter_Carafe", (-1.85, 4.10, 1.06), 0.075, 0.18, COL_GLASS, segments=10)
    # (pass 576) "Tem made coffee on a small camp stove with a metal cone
    # filter that had been the cabin's coffee setup since 2031 ... Tem's
    # grandfather had bought the cone at an estate sale" (ch1_morning n54).
    # The cone was a beige cylinder and there was no camp stove: a steel
    # cone on the carafe, and a single-burner stove beside it (one mesh).
    steel = (0.70, 0.71, 0.72, 1.0)
    make_lathe("Counter_Cone", (-1.85, 4.10, 1.15),
               [(0.016, 0.0), (0.030, 0.004), (0.076, 0.084), (0.082, 0.090), (0.070, 0.088), (0.024, 0.012), (0.0, 0.012)],
               steel, segments=14)
    csx, csy, csz = -1.92, 4.50, 0.97
    make_lathe("Counter_Camp_Stove_Tank", (csx, csy, csz),
               [(0.060, 0.0), (0.078, 0.008), (0.080, 0.050), (0.066, 0.066), (0.022, 0.072), (0.0, 0.072)],
               (0.22, 0.36, 0.27, 1.0), segments=14)
    make_cyl("Counter_Camp_Stove_Stem", (csx, csy, csz + 0.092), 0.014, 0.04, (0.62, 0.50, 0.26, 1.0), segments=8)
    make_cyl("Counter_Camp_Stove_Burner", (csx, csy, csz + 0.121), 0.040, 0.018, (0.20, 0.20, 0.21, 1.0), segments=12)
    for ki in range(3):
        a_ = ki * 2.0 * _m.pi / 3.0 + 0.5
        make_rot_box(f"Counter_Camp_Stove_Support_{ki}", (csx + 0.052 * _m.cos(a_), csy + 0.052 * _m.sin(a_), csz + 0.137),
                     (0.105, 0.008, 0.014), steel, yaw=a_)
    make_cyl("Counter_Camp_Stove_Valve", (csx + 0.030, csy - 0.034, csz + 0.092), 0.006, 0.060, (0.62, 0.50, 0.26, 1.0), axis='X', segments=6)
    make_cyl("Counter_Camp_Stove_Valve_Knob", (csx + 0.066, csy - 0.034, csz + 0.092), 0.016, 0.012, (0.14, 0.14, 0.15, 1.0), axis='X', segments=8)
    make_cyl("Counter_Camp_Stove_Pump", (csx - 0.052, csy + 0.040, csz + 0.040), 0.007, 0.050, (0.62, 0.50, 0.26, 1.0), axis='Y', segments=6)
    from _props.geometry import join_prefix as _jp_stove
    _jp_stove("Counter_Camp_Stove")
    # Mason jars, capped inside the room now
    # Mason jars: the shoulder, the threaded neck, the ring lid — and
    # what is in them, at four different levels (draft 5: lathes)
    for i, (fill, fcol) in enumerate(((0.16, (0.62, 0.48, 0.26, 1.0)), (0.09, (0.86, 0.80, 0.62, 1.0)),
                                      (0.13, (0.40, 0.28, 0.18, 1.0)), (0.05, (0.90, 0.88, 0.80, 1.0)))):
        jy = 4.95 + i * 0.22
        make_lathe(f"Counter_Jar_{i}", (-1.80, jy, 0.97),
                   [(0.05, 0.0), (0.055, 0.01), (0.055, 0.16), (0.045, 0.19), (0.042, 0.215)],
                   (0.80, 0.82, 0.72, 0.85), segments=10)
        make_cyl(f"Counter_Jar_{i}_Contents", (-1.80, jy, 0.975 + fill / 2.0), 0.049, fill, fcol, segments=10)
        make_lathe(f"Counter_Jar_{i}_Lid", (-1.80, jy, 1.185),
                   [(0.045, 0.0), (0.056, 0.005), (0.056, 0.03), (0.0, 0.03)], COL_IRON, segments=10)
    # Hanging pot rack over the counter
    make_box("PotRack_Bar", (-1.7, 4.6, 2.0), (0.04, 1.4, 0.04), COL_IRON)
    for si, sy in enumerate((4.0, 5.2)):   # (2026-09-22: straps to the ceiling — the bar hung on nothing)
        make_box(f"PotRack_Strap_{si}", (-1.7, sy, (2.02 + LOFT_Z) / 2.0), (0.03, 0.03, LOFT_Z - 2.02), COL_IRON)   # (draft 10: to the loft deck)
    for i, (py, r, h, col) in enumerate([(4.2, 0.11, 0.14, COL_IRON), (4.6, 0.13, 0.16, (0.55, 0.35, 0.18, 1.0)),
                                         (5.0, 0.10, 0.12, COL_IRON)]):
        make_cyl(f"PotRack_Hook_{i}", (-1.7, py, 1.9), 0.006, 0.16, COL_IRON_WM, segments=4)
        make_cyl(f"PotRack_Pot_{i}", (-1.7, py, 1.82 - h / 2.0 + 0.01), r, h, col, segments=10)   # hangs from its hook
    # The kitchen window (N wall over the counter's end)…
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    # see_through (2026-09-24): the crow on the OUTSIDE sill is the reason
    # this window exists, and the glass + warm pane render opaque — the
    # crow insert was filming a grey pane
    make_window("Kitchen_Window", (-1.6, ROOM_D - 0.10, 1.605), width=1.60, height=1.20,   # 2026-11-10: 1.20 tall, to the loft deck (was 0.95)
                warm_pane=False)   # the north wall: no sun through it
    # 2026-12-20: glass again (was see_through). LocaleGlass makes the pane
    # glass since 2026-10-02, and with no glass part LocaleRain had no pane to
    # rain on — the Machine: "windows still aren't using the rain effect in spots".
    # …and the black rotary phone on a small table beside it
    make_box("Phone_Table", (-2.60, 5.35, 0.30), (0.45, 0.45, 0.60), COL_WOOD)
    # (pass 457) the telephone itself (make_rotary_phone): "the cabin's
    # landline rang ... Eddvard had run a copper line up from town" (ch21)
    from _props.objects import make_rotary_phone
    make_rotary_phone("Phone", -2.60, 5.35, 0.60)


def build_loft():
    """The sleeping loft above the kitchen + its ladder ("Marina
    woke at four-twenty in the loft above the kitchen. She came down
    the loft ladder."). INTERIOR DRAFT 16 (2026-10-11, the user, three
    times: "I don't want loft pillars going through furniture or furniture
    arranged strangely around them … The island." / "More loft space."):
    NO POSTS. The mezzanine is x -4.0..-0.5 by y 4.6..8.0 (3.5 x 3.4 m,
    was 3 x 2.7), its deck LOFT_Z — "the cedar ceiling above the kitchen
    was the cedar Eddvard had milled in '79" is its underside. It sits on
    LEDGERS on its two walls and HANGS from the roof on 22 mm steel rods:
    a steel strongback bolted across the rafters' undersides at the front
    edge carries three rods to the front beam; the east beam hangs on two
    from the rafter above it. Turnbuckles at the deck, plates at the roof.
    Nothing stands on the kitchen floor. Rails on the two open sides with
    turned balusters, a gap at the ladder; Eddvard's mattress at the north
    end under the roof's low side; a reading end to the east (a cushion,
    a low table, the battery lantern the solar roof charges, a rag rug);
    a low shelf of books under the gable window.
    Draft 17 targets: the rods' sway-brace pair; the strongback's bolt
    heads; a second cushion; the lantern as a night practical."""
    X0, X1, Y0, Y1 = -4.0, -0.5, 4.60, ROOM_D
    cedar, cedar_dk = (0.64, 0.48, 0.31, 1.0), COL_WOOD_DK
    steel, steel_dk = (0.46, 0.47, 0.50, 1.0), (0.26, 0.27, 0.30, 1.0)
    make_box("Loft_Deck", ((X0 + X1) / 2.0, (Y0 + Y1) / 2.0, LOFT_Z + 0.05), (X1 - X0, Y1 - Y0, 0.10), cedar)
    # the deck's plank lines on its underside — the cedar ceiling, seen from the kitchen
    for pi_, px in enumerate([X0 + 0.25 + 0.25 * i for i in range(13)]):
        make_box(f"Loft_Deck_Seam_{pi_}", (px, (Y0 + Y1) / 2.0, LOFT_Z - 0.004), (0.008, Y1 - Y0 - 0.02, 0.008), (0.36, 0.26, 0.16, 1.0))
    # the beams: the front (y Y0) and the east (x X1), and the ledgers on the W and N walls
    make_box("Loft_Beam", ((X0 + X1) / 2.0 + 0.1, Y0, LOFT_Z - 0.11), (X1 - X0 + 0.2, 0.14, 0.22), cedar_dk)
    make_box("Loft_Beam_E", (X1, (Y0 + Y1) / 2.0, LOFT_Z - 0.11), (0.14, Y1 - Y0, 0.22), cedar_dk)
    make_box("Loft_Ledger_W", (-ROOM_W / 2.0 + 0.10 + 0.06, (Y0 + Y1) / 2.0, LOFT_Z - 0.09), (0.12, Y1 - Y0 - 0.1, 0.18), cedar_dk)
    make_box("Loft_Ledger_N", ((X0 + X1) / 2.0, ROOM_D - 0.10 - 0.06, LOFT_Z - 0.09), (X1 - X0 - 0.1, 0.12, 0.18), cedar_dk)
    # ── THE HANGERS (draft 16): no post touches the floor ──
    pitch = 0.80
    ridge_z = CEIL + pitch * (ROOM_D / 2.0 + 0.20)
    under_n = lambda y: ridge_z - pitch * (y - ROOM_D / 2.0)
    rafter_bot = lambda y: under_n(y) - 0.21
    # the strongback: a steel channel across the rafters' undersides at the front edge
    sb_z = rafter_bot(Y0) - 0.04
    make_box("Roof_Hanger_Strongback", ((X0 + X1) / 2.0 + 0.05, Y0, sb_z), (X1 - X0 + 0.3, 0.10, 0.08), steel_dk)
    for bi, bx in enumerate((-3.5, -2.5, -1.5, -0.5)):   # the bolts up into each rafter
        make_cyl(f"Roof_Hanger_Strongback_Bolt_{bi}", (bx, Y0, sb_z + 0.045), 0.012, 0.012, steel, segments=6)
    def rod(name, x, y, top_z):
        bot = LOFT_Z + 0.10 + 0.06        # the turnbuckle's top sits on the deck plate
        make_cyl(f"{name}", (x, y, (bot + top_z) / 2.0), 0.011, top_z - bot, steel, segments=8)
        make_cyl(f"{name}_Plate", (x, y, LOFT_Z + 0.10 + 0.01), 0.06, 0.02, steel_dk, segments=10)
        make_lathe(f"{name}_Turnbuckle", (x, y, LOFT_Z + 0.10 + 0.02),
                   [(0.012, 0.0), (0.022, 0.02), (0.022, 0.12), (0.012, 0.14)], steel_dk, segments=8)
    for ri, rx in enumerate((-3.0, -1.85, -0.72)):   # the east one just inside the corner newel
        rod(f"Roof_Hanger_Rod_F{ri}", rx, Y0, sb_z - 0.04)
    for ri, ry in enumerate((6.1, 7.4)):   # from the rafter at x -0.5, through a plate on its underside
        make_box(f"Roof_Hanger_Rafter_Plate_{ri}", (X1, ry, rafter_bot(ry) - 0.012), (0.12, 0.16, 0.024), steel_dk)
        rod(f"Roof_Hanger_Rod_E{ri}", X1, ry, rafter_bot(ry) - 0.024)
    # (draft 17) THE SWAY BRACES: a V of 16 mm rods between the three front hangers,
    # clamped to them above the rail (the loft cannot swing on five pins)
    for bi, (xa, xb) in enumerate(((-3.0, -1.85), (-0.72, -1.85))):
        make_tube(f"Roof_Hanger_Sway_{bi}", [(xa, Y0, 3.40), (xb, Y0, 5.60)], 0.008, steel, segments=6)   # from above the newels' caps (3.28)
        for ci, (cxx, czz) in enumerate(((xa, 3.40), (xb, 5.60))):
            make_cyl(f"Roof_Hanger_Sway_{bi}_Clamp_{ci}", (cxx, Y0, czz), 0.022, 0.05, steel_dk, segments=8)
    # the strongback's nuts, a hex each (the bolt heads are in the rafters)
    for bi, bx in enumerate((-3.5, -2.5, -1.5, -0.5)):
        make_cyl(f"Roof_Hanger_Strongback_Nut_{bi}", (bx, Y0, sb_z - 0.045), 0.016, 0.012, steel_dk, segments=6)
    # the rails: along the front (a gap at the ladder, x -3.65..-2.95) and down the east edge
    rail_z = LOFT_Z + 0.10 + 0.46
    make_box("Loft_Rail_F_E", ((-2.95 + X1) / 2.0, Y0, rail_z), (X1 + 2.95, 0.05, 0.06), cedar_dk)
    # (2026-12-18, the Deck: "lines and geometry running all the way across a
    # scene, or through walls") the stub west of the ladder gap, wall face
    # (X0 + 0.10) to the gap (-3.65): its length was written 3.65 - X0 - 0.10
    # = 7.55 m, so the rail ran from mid-room through the west wall into the shop
    make_box("Loft_Rail_F_W", ((X0 + 0.10 - 3.65) / 2.0, Y0, rail_z), (-3.65 - (X0 + 0.10), 0.05, 0.06), cedar_dk)
    make_box("Loft_Rail_E", (X1, (Y0 + Y1) / 2.0, rail_z), (0.05, Y1 - Y0, 0.06), cedar_dk)
    bal = [(0.024, 0.0), (0.024, 0.03), (0.014, 0.06), (0.022, 0.16), (0.012, 0.28), (0.020, 0.38), (0.024, 0.43)]
    for bi, bx in enumerate([-2.80 + 0.30 * i for i in range(8)]):
        make_lathe(f"Loft_Rail_Bal_{bi}", (bx, Y0, LOFT_Z + 0.10), bal, cedar_dk, segments=8)
    for bi, by in enumerate([Y0 + 0.30 + 0.30 * i for i in range(11)]):
        make_lathe(f"Loft_Rail_E_Bal_{bi}", (X1, by, LOFT_Z + 0.10), bal, cedar_dk, segments=8)
    # the newel at the ladder gap's east side (the west one, with Olaf's crow, is in build_nature_let_in)
    make_lathe("Loft_Newel_Gap", (-2.95, Y0, LOFT_Z + 0.10),
               [(0.05, 0.0), (0.05, 0.05), (0.034, 0.08), (0.046, 0.30), (0.030, 0.50), (0.044, 0.62), (0.036, 0.70), (0.058, 0.76), (0.058, 0.80), (0.03, 0.86), (0.0, 0.88)],
               cedar_dk, segments=10)
    # Eddvard's mattress at the north end, the head under the eave
    make_chamfer_box("Loft_Mattress", (-3.25, 7.00, LOFT_Z + 0.10 + 0.09), (1.30, 1.90, 0.18), (0.88, 0.84, 0.76, 1.0), chamfer=0.04)
    # (2026-12-21, fit: its foot ran 6 cm into the loft shelf at the mattress's
    # foot corner; 1.10->1.02 long, the head end kept at y 7.20)
    make_chamfer_box("Loft_Blanket", (-3.25, 6.69, LOFT_Z + 0.10 + 0.21), (1.26, 1.02, 0.06), COL_WOOL, chamfer=0.02)
    make_chamfer_box("Loft_Pillow", (-3.25, 7.70, LOFT_Z + 0.10 + 0.22), (0.60, 0.34, 0.08), (0.94, 0.90, 0.84, 1.0), chamfer=0.03)
    # Marina's things at the loft's foot: a folded sweater and the
    # flashlight she came down the ladder with
    make_chamfer_box("Loft_Sweater", (-2.1, 5.55, LOFT_Z + 0.10 + 0.03), (0.30, 0.24, 0.06), (0.46, 0.26, 0.24, 1.0), chamfer=0.015)
    make_cyl("Loft_Flashlight", (-1.7, 5.7, LOFT_Z + 0.10 + 0.02), 0.02, 0.18, (0.16, 0.16, 0.18, 1.0), axis='Y', segments=8)
    # ── the reading end (draft 16, "more loft space"): a rag rug, a floor
    # cushion against the east rail, a low table with the battery lantern
    make_box("Loft_Rug", (-1.45, 6.70, LOFT_Z + 0.10 + 0.006), (1.50, 1.60, 0.012), (0.48, 0.32, 0.26, 1.0))
    for si, sy in enumerate((6.10, 6.50, 6.90, 7.30)):
        make_box(f"Loft_Rug_Stripe_{si}", (-1.45, sy, LOFT_Z + 0.10 + 0.013), (1.46, 0.10, 0.004), (0.30, 0.36, 0.42, 1.0))
    make_chamfer_box("Loft_Cushion", (-0.95, 7.10, LOFT_Z + 0.10 + 0.08), (0.60, 0.60, 0.16), (0.40, 0.44, 0.34, 1.0), chamfer=0.05)
    make_chamfer_box("Loft_Cushion_Back", (-0.72, 7.10, LOFT_Z + 0.10 + 0.30), (0.14, 0.56, 0.36), (0.36, 0.40, 0.30, 1.0), chamfer=0.04)
    # (draft 17) the second cushion, against the rail beside the first, a different wool
    make_chamfer_box("Loft_Cushion_2", (-0.95, 6.35, LOFT_Z + 0.10 + 0.08), (0.60, 0.60, 0.16), (0.52, 0.40, 0.30, 1.0), chamfer=0.05)
    make_chamfer_box("Loft_Cushion_2_Back", (-0.72, 6.35, LOFT_Z + 0.10 + 0.30), (0.14, 0.56, 0.36), (0.46, 0.34, 0.26, 1.0), chamfer=0.04)
    make_chamfer_box("Loft_LowTable", (-1.75, 7.25, LOFT_Z + 0.10 + 0.30), (0.50, 0.40, 0.03), COL_WOOD, chamfer=0.01)
    for li, (lx, ly) in enumerate(((-1.95, 7.08), (-1.55, 7.08), (-1.95, 7.42), (-1.55, 7.42))):
        make_box(f"Loft_LowTable_Leg_{li}", (lx, ly, LOFT_Z + 0.10 + 0.14), (0.03, 0.03, 0.28), COL_WOOD_DK)
    # the battery lantern — the solar roof's one lamp up here (a flat LED
    # panel in a cedar frame; the oil lamps stay downstairs)
    make_box("Loft_Lantern_Base", (-1.75, 7.25, LOFT_Z + 0.10 + 0.33), (0.14, 0.14, 0.03), cedar_dk)
    make_box("Loft_Lantern_Stem", (-1.75, 7.25, LOFT_Z + 0.10 + 0.43), (0.02, 0.02, 0.18), steel_dk)
    make_box("Loft_Lantern_Panel", (-1.75, 7.25, LOFT_Z + 0.10 + 0.54), (0.16, 0.02, 0.10), (0.96, 0.94, 0.86, 1.0))
    # (draft 18) a paper shade round the LED panel — the cool light warmed for a reader
    make_lathe("Loft_Lantern_Shade", (-1.75, 7.25, LOFT_Z + 0.10 + 0.46),
               [(0.07, 0.0), (0.075, 0.04), (0.075, 0.14), (0.06, 0.18)], (0.94, 0.86, 0.70, 0.9), segments=12)
    make_chamfer_box("Loft_Book_Open", (-1.62, 7.30, LOFT_Z + 0.10 + 0.33), (0.22, 0.16, 0.02), (0.90, 0.88, 0.80, 1.0), chamfer=0.004)
    # the low shelf under the gable window, along the W wall: Eddvard's books
    make_box("Loft_Shelf", (-ROOM_W / 2.0 + 0.10 + 0.16, 5.60, LOFT_Z + 0.10 + 0.36), (0.28, 1.20, 0.72), cedar_dk)
    make_box("Loft_Shelf_Board", (-ROOM_W / 2.0 + 0.10 + 0.16, 5.60, LOFT_Z + 0.10 + 0.38), (0.26, 1.14, 0.02), cedar)
    for bi, (by, bh, bc) in enumerate(((5.12, 0.26, (0.50, 0.24, 0.18, 1.0)), (5.20, 0.22, (0.24, 0.30, 0.42, 1.0)), (5.27, 0.28, (0.62, 0.56, 0.40, 1.0)),
                                       (5.34, 0.24, (0.36, 0.40, 0.30, 1.0)), (5.42, 0.30, (0.56, 0.30, 0.24, 1.0)), (5.50, 0.26, (0.30, 0.26, 0.24, 1.0)),
                                       (5.58, 0.22, (0.70, 0.62, 0.48, 1.0)), (5.66, 0.28, (0.28, 0.34, 0.46, 1.0)))):
        make_box(f"Loft_Shelf_Book_{bi}", (-ROOM_W / 2.0 + 0.10 + 0.16, by, LOFT_Z + 0.10 + 0.39 + bh / 2.0), (0.20, 0.06, bh), bc)
    make_rot_box("Loft_Shelf_Book_Leaning", (-ROOM_W / 2.0 + 0.10 + 0.16, 5.80, LOFT_Z + 0.10 + 0.39 + 0.12), (0.20, 0.05, 0.26), (0.48, 0.44, 0.30, 1.0), roll=0.35)
    # the ladder at the loft's west end, against the front beam, hooked over it
    for rx in (-3.45, -3.15):
        make_box(f"Ladder_Rail_{rx:.2f}", (rx, Y0 - 0.08, 1.10), (0.05, 0.05, 2.20), COL_WOOD)
        make_box(f"Ladder_Hook_{rx:.2f}", (rx, Y0 + 0.02, LOFT_Z + 0.125), (0.05, 0.24, 0.05), COL_WOOD_DK)
    for st in range(6):
        make_box(f"Ladder_Rung_{st}", (-3.30, Y0 - 0.08, 0.30 + st * 0.36), (0.34, 0.04, 0.04), COL_WOOD_DK)


def build_stove_corner():
    """Potbelly stove NE + copper kettle + firewood basket + the
    side table where the stick and the reader sit + two armchairs
    pulled to the stove ("Cale and Per in the chairs by the
    stove")."""
    sx, sy = 2.3, 5.4
    # DETAIL DRAFT 5 (2026-09-17): the potbelly is ONE turned profile
    # — ash lip, the belly's swell, the waist, the cooking plate — on
    # four cast legs; the pipe rises, elbows, and enters the north
    # wall through its thimble. Three stacked cylinders read as a
    # water heater.
    for li, (lx, ly) in enumerate(((sx - 0.24, sy - 0.24), (sx + 0.24, sy - 0.24),
                                   (sx - 0.24, sy + 0.24), (sx + 0.24, sy + 0.24))):
        make_lathe(f"Stove_Leg_{li}", (lx, ly, 0.0),
                   [(0.05, 0.0), (0.035, 0.02), (0.03, 0.14), (0.045, 0.19), (0.045, 0.22)],
                   COL_IRON, segments=8)
    make_lathe("Stove_Body", (sx, sy, 0.20),
               [(0.30, 0.0), (0.34, 0.04), (0.36, 0.20), (0.35, 0.42), (0.31, 0.58),
                (0.27, 0.68), (0.26, 0.74), (0.30, 0.78), (0.32, 0.86), (0.31, 0.90),
                (0.24, 0.905), (0.0, 0.905)],
               COL_IRON, segments=16)
    make_lathe("Stove_Plate_Ring", (sx, sy, 1.10), [(0.16, 0.0), (0.17, 0.012), (0.10, 0.012), (0.0, 0.012)],
               COL_IRON_WM, segments=14)
    make_box("Stove_Door", (sx - 0.34, sy, 0.5), (0.04, 0.26, 0.30), COL_IRON_WM)
    make_box("Stove_Door_Hinge", (sx - 0.355, sy - 0.15, 0.5), (0.015, 0.02, 0.26), COL_IRON)
    make_cyl("Stove_Door_Latch", (sx - 0.365, sy + 0.11, 0.50), 0.012, 0.05, COL_IRON, axis='X', segments=6)
    make_box("Stove_EmberGlow", (sx - 0.355, sy, 0.5), (0.02, 0.16, 0.18), (0.95, 0.45, 0.15, 1.0))
    make_cyl("Stove_Pipe", (sx, sy, 1.62), 0.09, 1.02, COL_IRON_WM, segments=10)
    make_tube("Stove_Pipe_Elbow", [(sx, sy, 2.10), (sx, sy, 2.36), (sx, sy + 0.08, 2.44),
                                   (sx, sy + 0.18, 2.48), (sx, ROOM_D - 0.10, 2.48)],
              0.09, COL_IRON_WM, segments=10)
    make_cyl("Stove_Pipe_Thimble", (sx, ROOM_D - 0.10, 2.48), 0.15, 0.03, COL_IRON, axis='Y', segments=12)
    # THE COPPER KETTLE with the small dent in its side — a turned
    # body with a shoulder, the lid's knob, a spout that rises, a
    # bail handle over the top.
    kx, ky, kz = sx - 0.20, sy + 0.05, 1.12
    make_lathe("Copper_Kettle", (kx, ky, kz),
               [(0.07, 0.0), (0.11, 0.02), (0.12, 0.08), (0.10, 0.14), (0.06, 0.165),
                (0.065, 0.18), (0.02, 0.195), (0.02, 0.215), (0.0, 0.215)],
               COL_COPPER, segments=12)
    make_box("Copper_Kettle_Dent", (kx + 0.11, ky, kz + 0.07), (0.03, 0.06, 0.06), (0.58, 0.32, 0.18, 1.0))
    make_tube("Copper_Kettle_Spout", [(kx - 0.10, ky, kz + 0.06), (kx - 0.15, ky, kz + 0.10), (kx - 0.18, ky, kz + 0.15)],
              0.014, COL_COPPER, segments=6)
    make_tube("Copper_Kettle_Bail", [(kx - 0.08, ky, kz + 0.16), (kx - 0.07, ky, kz + 0.25), (kx, ky, kz + 0.29),
                              (kx + 0.07, ky, kz + 0.25), (kx + 0.08, ky, kz + 0.16)],
              0.008, COL_IRON, segments=5)
    # Firewood: the stack and the cedar BASKET beside the stove
    for r in range(3):
        for c in range(4):
            fy = 4.4 + c * 0.16
            fz = 0.12 + r * 0.16 + (0.0 if c % 2 == 0 else 0.02)
            make_cyl(f"Firewood_{r}_{c}", (2.7, fy, fz), 0.075, 0.5,
                     COL_WOOD if (r + c) % 2 else COL_WOOD_DK, segments=6, axis='X')
    # The firewood basket: a splayed weave, a rolled rim, the cedar
    # kindling standing in it (draft 5: a lathe, not two tins)
    # (2026-12-20, fit: (1.68, 5.70)→(1.62, 5.59) — it ran 0.11 into the N
    # wall's sill under the stove window and 0.05 into the stove's belly;
    # now off the wall face and just west of the stove door)
    bkx, bky = 1.62, 5.59
    make_lathe("Wood_Basket", (bkx, bky, 0.0),
               [(0.20, 0.0), (0.22, 0.02), (0.29, 0.36), (0.31, 0.40), (0.29, 0.42), (0.27, 0.40), (0.0, 0.40)],
               (0.56, 0.42, 0.26, 1.0), segments=12)
    for ki, (kdx, kdy) in enumerate(((-0.08, 0.02), (0.05, -0.07), (0.02, 0.09), (0.10, 0.04))):
        make_rot_box(f"Wood_Basket_Kindling_{ki}", (bkx + kdx, bky + kdy, 0.42),
                     (0.035, 0.035, 0.46), COL_WOOD_DK if ki % 2 else COL_WOOD,
                     yaw=0.4 * ki, pitch=0.12 + 0.05 * ki)
    # The side table by the wood stove ("She put the stick down on
    # the side table by the wood stove") — a turned pedestal on a foot
    make_chamfer_box("Stove_SideTable_Top", (1.60, 4.95, 0.54), (0.42, 0.42, 0.04), COL_WOOD, chamfer=0.01)
    make_lathe("Stove_SideTable_Post", (1.60, 4.95, 0.0),
               [(0.15, 0.0), (0.13, 0.03), (0.06, 0.05), (0.045, 0.16), (0.06, 0.24), (0.04, 0.34), (0.05, 0.48), (0.07, 0.52)],
               COL_WOOD, segments=10)
    # A tin of matches on the side table, by the stick's spot
    # (2026-10-27) the front-right corner: the back half of the table is the
    # reader's ("the side table where the stick and the reader sit" — the
    # HeroProp stick_reader in cabin_interior.tscn)
    make_box("MatchTin", (1.72, 4.83, 0.57), (0.06, 0.04, 0.02), (0.62, 0.58, 0.44, 1.0))
    # The two armchairs, at the stove where the prose puts them —
    # upholstered: a chamfered cushion on a plinth, rolled arms, the
    # back's crest a soft edge, four turned feet under it all.
    upholstery = (0.44, 0.36, 0.28, 1.0)
    upholstery_dk = (0.40, 0.32, 0.25, 1.0)
    for ci, (cx, cy, tag) in enumerate(((1.35, 4.35, "A"), (0.85, 5.35, "B"))):
        for fi, (fx, fy) in enumerate(((cx - 0.28, cy - 0.28), (cx + 0.28, cy - 0.28),
                                       (cx - 0.28, cy + 0.28), (cx + 0.28, cy + 0.28))):
            make_lathe(f"Armchair_{tag}_Foot_{fi}", (fx, fy, 0.0),
                       [(0.03, 0.0), (0.035, 0.03), (0.025, 0.06), (0.03, 0.10)], COL_WOOD_DK, segments=8)
        make_chamfer_box(f"Armchair_{tag}_Base", (cx, cy, 0.27), (0.66, 0.66, 0.34), upholstery, chamfer=0.03)
        make_chamfer_box(f"Armchair_{tag}_Cushion", (cx - 0.04, cy, 0.475), (0.50, 0.44, 0.07), upholstery, chamfer=0.025)
        make_chamfer_box(f"Armchair_{tag}_Back", (cx + 0.28, cy, 0.66), (0.14, 0.66, 0.60), upholstery_dk, chamfer=0.04)
        for ay in (cy - 0.31, cy + 0.31):
            make_chamfer_box(f"Armchair_{tag}_Arm_{ay:.2f}", (cx, ay, 0.50), (0.62, 0.12, 0.30), upholstery_dk, chamfer=0.03)
            make_cyl(f"Armchair_{tag}_ArmRoll_{ay:.2f}", (cx - 0.05, ay, 0.66), 0.062, 0.52, upholstery_dk, axis='X', segments=10)
    # The wool blanket draped over armchair A
    # (2026-12-21, fit: a 0.30 m slab standing inside the y 4.04 arm (10 cm);
    # now folded ON that arm's roll (top z 0.719): (1.35, 4.05, 0.62) 0.60x0.10x0.30
    # -> (1.30, 4.04, 0.735) 0.52x0.16x0.05)
    make_chamfer_box("Armchair_Blanket", (1.30, 4.04, 0.735), (0.52, 0.16, 0.05), COL_WOOL, chamfer=0.02)
    # Cedar chest (the wool blankets live in it): chamfered box, a
    # lid with a lip, two iron straps over the top, the hasp at the front
    make_chamfer_box("Cedar_Chest", (2.55, 3.55, 0.26), (0.60, 1.05, 0.52), (0.56, 0.40, 0.24, 1.0), chamfer=0.012)
    make_chamfer_box("Cedar_Chest_Lid", (2.55, 3.55, 0.545), (0.64, 1.09, 0.05), (0.50, 0.36, 0.22, 1.0), chamfer=0.012)
    for si, syy in enumerate((3.20, 3.90)):
        make_box(f"Cedar_Chest_Strap_{si}", (2.55, syy, 0.572), (0.66, 0.04, 0.006), COL_IRON)
        make_box(f"Cedar_Chest_StrapDown_{si}", (2.24, syy, 0.40), (0.006, 0.04, 0.30), COL_IRON)
    make_box("Cedar_Chest_Hasp", (2.235, 3.55, 0.50), (0.008, 0.06, 0.09), COL_IRON)


def build_table():
    """The table seats SEVEN ("The seven stayed at the table") — a
    wide round top, seven simple chairs with backs and legs, the
    hurricane lantern on it, the braided rug beneath."""
    tx, ty = 0.0, 2.9
    make_cyl("Table_Top", (tx, ty, 0.76), 0.85, 0.05, COL_WOOD, segments=18)
    # DETAIL DRAFT 4 (2026-09-06): a turned pedestal on its foot, seven kit chairs
    make_lathe("Table_Pedestal", (tx, ty, 0.10), [(0.16, 0.0), (0.10, 0.06), (0.08, 0.20), (0.11, 0.36), (0.07, 0.50), (0.09, 0.62), (0.13, 0.635)], COL_WOOD, segments=12)
    make_lathe("Table_Foot", (tx, ty, 0.0), [(0.42, 0.0), (0.40, 0.06), (0.22, 0.09), (0.16, 0.10)], COL_WOOD_DK, segments=14)
    # seven chairs, the ring open toward the east partition (nobody sits
    # with their back in the wall)
    # interior draft 8: SEVEN chairs gathered over forty years, not a set —
    # one carries a wool cushion, one is newer and pale, one is the odd
    # green-painted kitchen chair from somewhere else
    woods = {4: (0.58, 0.44, 0.28, 1.0), 5: (0.30, 0.38, 0.32, 1.0)}
    for ci, ang in enumerate((0.30, 1.05, 1.80, 2.55, 3.30, 4.05, 4.80)):
        cx, cy = tx + _m.cos(ang) * 1.22, ty + _m.sin(ang) * 1.22
        make_chair(f"Chair_{ci}", cx, cy, yaw=ang + 1.5708, wood=woods.get(ci, COL_WOOD), w=0.43 if ci == 5 else 0.40)
        if ci == 2:
            make_chamfer_box("Chair_2_Cushion", (cx, cy, 0.475), (0.34, 0.34, 0.05), COL_WOOL, chamfer=0.015, yaw=ang + 1.5708)
    # ── OLAF'S TWO BOWLS · the hero prop of vol 7 ──────────────
    # (2026-08-12) The volume's central image — cued 21 times as
    # [shot:insert bowls] / [shot:insert bowl] across 46 chapters —
    # and it had never been modeled: every one of those inserts
    # zoomed into an empty table. "The two bowls had been carved by
    # one hand… the grain on the cedar was the same grain on both.
    # The depth of the spiral on the outside was the same depth.
    # The flame-mark pressed into the base with a heated iron was
    # on both — Olaf's mark for the family." Marit's bowl and the
    # substrate's bowl, side by side under the lamp.
    cedar_lt = (0.72, 0.52, 0.32, 1.0)   # planed cedar heartwood
    cedar_md = (0.62, 0.43, 0.26, 1.0)   # the turned outside
    cedar_dk = (0.44, 0.29, 0.18, 1.0)   # shadowed inside
    char = (0.20, 0.13, 0.09, 1.0)       # the heated-iron flame-mark
    top_z = 0.785
    # (pass 404) THE BOWLS BY COUNT. The text adds and takes them chapter by
    # chapter (node-cited reading, lore note in the roadmap):
    #   ch11_per: Marit's alone, out of Per's box (+ the box)        cab_marit
    #     (pass 408; the substrate-bowl comes out of Kai's shirt
    #     pocket in ch11_bowl n22)
    #   ch11-ch13: Marit's and the substrate-bowl (+ Per's box)      cab_bowls
    #   ch13 night: + Marina's grandfather's ("a rough triangle … Marit's
    #     bowl in the middle. The substrate-bowl to the left. Marina's
    #     grandfather's bowl now to the right") (+ Marina's box)     cab_third
    #   ch14-ch17: the three; ch19-ch20: + Roy's (Olaus's), the cedar
    #     bell-piece "beside the four bowls" and Brandon's notebook "beside
    #     the cedar" (+ Roy's box)                                     cab_ch19
    #   ch21 on: "The two remaining bowls — Lindholm-Marina's and
    #     Eddvard's-by-Tem" and the bell-piece                         cab_late
    #   Eddvard's small bowl, the rest of the time, on "the shelf above the
    #     kerosene lamp" (ch4_finn n132) — on the table ch4's night  cab_shelf
    # Each is cedar, "the size of two cupped hands", the spiral on the
    # outside and the flame-mark on the base — but the substrate-bowl is "the
    # size of his palm" (it stood here at Marit's size). The water in it was
    # invented (no line puts water in a bowl).
    def olaf_bowl(pfx, bx, by, tag, s=1.0, mark=True, slicker=False, phase=None):
        # (pass 454) the bowl itself lives in _props/cedar_bowls (Hans's bakery
        # stands the same four on its table); this passes the cabin's own
        # (shifted) geometry helpers and its cedar.
        from _props.cedar_bowls import make_olaf_bowl, _KIT
        g = globals()
        make_olaf_bowl(pfx, bx, by, top_z, tag, s=s, mark=mark, slicker=slicker, phase=phase,
                       colors=(cedar_dk, cedar_md, cedar_lt, char), kit={n: g[n] for n in _KIT})

    def eddvard_bowl(pfx, ex, ey, tag, z0=None):
        # Eddvard's: "the small cedar bowl" — smaller and plainer than Olaf's
        z0 = top_z if z0 is None else z0
        make_cyl("%s_Foot__%s" % (pfx, tag), (ex, ey, z0 + 0.008), 0.036, 0.016, cedar_dk, segments=12)
        make_taper_cyl("%s_Body__%s" % (pfx, tag), (ex, ey, z0 + 0.044), 0.042, 0.078, 0.056, cedar_md, segments=14)
        make_lathe("%s_Rim__%s" % (pfx, tag), (ex, ey, z0 + 0.072),
                   [(0.068, 0.0), (0.080, 0.0), (0.080, 0.012), (0.068, 0.012), (0.068, 0.0)], cedar_lt, segments=14)
        make_cyl("%s_Hollow__%s" % (pfx, tag), (ex, ey, z0 + 0.073), 0.068, 0.002, cedar_dk, segments=14)

    # From the room's camera, as the text lays them: "Marit's bowl on the
    # right. The substrate-bowl on the left" (ch13); then "Marit's bowl in the
    # middle. The substrate-bowl to the left. Marina's grandfather's bowl now
    # to the right" — Marit's at the apex of the triangle; Roy's in front.
    olaf_bowl("Bowl_Marit", tx, ty + 0.16, "cab_marit")     # (pass 408) alone in ch11_per
    # (its hooded woman turned to the substrate-bowl frame, south-west of it)
    olaf_bowl("Bowl_Substrate", tx - 0.24, ty - 0.06, "cab_bowls", s=0.62, slicker=True, phase=1.43)
    olaf_bowl("Bowl_Third", tx + 0.24, ty - 0.06, "cab_third")
    olaf_bowl("Bowl_Olaus", tx, ty - 0.32, "cab_ch19")
    # ch21 on: the two that stay, on the two front places
    olaf_bowl("Bowl_Third_Late", tx + 0.24, ty - 0.06, "cab_late")
    eddvard_bowl("Bowl_Eddvard_Late", tx - 0.24, ty - 0.06, "cab_late")
    # (pass 402) EDDVARD'S BOWL, ch4's night only: "She took down the small
    # cedar bowl from the shelf above the kerosene lamp and set it on the
    # table where the wood had been" (the package's place, south-west).
    eddvard_bowl("Bowl_Eddvard", tx - 0.45, ty - 0.55, "cabin_interior_eddvard")
    # (pass 408) …and where it lives: "the shelf above the kerosene lamp"
    # (ch4_finn n132; "You're looking at the shelf above the lamp", n43),
    # "where Eddvard's bowl has been since '11" (ch17_aria n118). The lamp
    # stands on the table, so the shelf is the bare stretch of N wall that
    # shows above it from the room's lens (between the framed print and the
    # antlers; this block is built 1.0 m south of where it lands). It holds
    # the bowl in every chapter but ch4's night and ch21 on (cab_shelf).
    shx, shy, shz = 0.06, 6.81, 1.55
    make_box("Cedar_Wall_Shelf", (shx, shy, shz), (0.44, 0.18, 0.03), cedar_md)
    for bk, bxo in enumerate((-0.16, 0.16)):   # L-brackets on the wall: a plate up the logs, an arm under the board
        make_box("Cedar_Wall_Shelf_Bracket_%d" % bk, (shx + bxo, shy + 0.0825, shz - 0.085), (0.022, 0.015, 0.14), cedar_dk)
        make_box("Cedar_Wall_Shelf_Bracket_%d_Arm" % bk, (shx + bxo, shy + 0.01, shz - 0.022), (0.022, 0.13, 0.014), cedar_dk)
    eddvard_bowl("Bowl_Eddvard_Shelf", shx, shy, "cab_shelf", z0=shz + 0.015)
    # THE BELL-PIECE: "The size of his thumb. Cedar" — an open hand, "The
    # palm was up", holding "a bell the size of a thimble" (ch18); "beside
    # the four bowls" (ch19), "beside the two bowls" (ch21). cab_bell
    bpx, bpy = tx + 0.30, ty + 0.22
    # (pass 455) it was five boxes 3 cm across — nobody could name it. The
    # carved hand with the bell standing in its palm (_props/cedar_bowls).
    from _props.cedar_bowls import make_cedar_hand, _KIT as _CK
    _g = globals()
    _kit = {n: _g[n] for n in _CK}; _kit["make_box"] = _g["make_box"]
    make_cedar_hand("Cedar_Bell", bpx, bpy, top_z, "cab_bell", bell=True,
                    colors=(cedar_dk, cedar_md, cedar_lt, char), kit=_kit)
    # BRANDON'S NOTEBOOK: "leather-bound, palm-sized", with its pencil,
    # "beside the cedar" (ch19-20; Cale keeps it in ch21). cab_ch19
    make_box("Brandon_Notebook__cab_ch19", (tx + 0.40, ty + 0.40, top_z + 0.009), (0.090, 0.130, 0.018), (0.30, 0.20, 0.13, 1.0))
    make_box("Brandon_Notebook_Band__cab_ch19", (tx + 0.40, ty + 0.40, top_z + 0.0185), (0.091, 0.008, 0.001), (0.18, 0.12, 0.08, 1.0))
    make_cyl("Brandon_Notebook_Pencil__cab_ch19", (tx + 0.46, ty + 0.40, top_z + 0.004), 0.0035, 0.15, (0.80, 0.62, 0.20, 1.0), axis='Y', segments=6)
    # THE BOXES the bowls came in: Per's "about a foot long and six inches
    # deep, with a hinged lid … a spiral carved into" it, "A pale stripe down
    # one side" (ch10); Marina's "the size of Per's wooden box" (ch13); Roy's
    # "the size of Per's box … a spiral carved into the lid" (ch17). Per's at
    # his elbow at the head (ch13: "Per at the head, with the wooden box at
    # his elbow"); each on its own chapters, in the same place. (pass 408:
    # Per's from ch10_cabin n99, "Per set the wooden box on the table" —
    # cab_box; the cabin's `shot_insert_wooden_box` frames the place.)
    for bxn, btag, stripe in (("Box_Per", "cab_box", True), ("Box_Third", "cabin_interior_hexagon", False),
                              ("Box_Olaus", "cab_ch19", False)):
        cx_, cy_ = tx - 0.52, ty + 0.30
        # (pass 604) A BOX THE BOWL FITS IN: 30 x 16 x 13 cm beside a bowl 24 cm across
        # that came out of it. A foot long, six inches deep, as wide as the bowl needs.
        make_box("%s_Body__%s" % (bxn, btag), (cx_, cy_, top_z + 0.0775), (0.305, 0.27, 0.155), cedar_md)
        make_box("%s_Lid__%s" % (bxn, btag), (cx_, cy_, top_z + 0.164), (0.315, 0.28, 0.018), cedar_lt)
        make_cyl("%s_Lid_Spiral__%s" % (bxn, btag), (cx_, cy_, top_z + 0.1735), 0.060, 0.001, cedar_dk, segments=14)
        if stripe:
            make_box("%s_Stripe__%s" % (bxn, btag), (cx_, cy_ - 0.1355, top_z + 0.0775), (0.305, 0.001, 0.022), (0.84, 0.70, 0.52, 1.0))

    # Braided oval rug under the table
    for i, (rr, col) in enumerate([(1.6, (0.46, 0.30, 0.24, 1.0)),
                                   (1.2, (0.54, 0.40, 0.28, 1.0)),
                                   (0.8, (0.40, 0.28, 0.22, 1.0))]):
        make_cyl(f"Rug_Ring_{i}", (tx, ty, 0.008 + i * 0.002), rr, 0.006, col, segments=16)
    # Hurricane lantern on the table — the font, the globe's swell,
    # the vented cap, the wire bail (draft 5: turned, not stacked)
    make_lathe("Lantern_Base", (0.35, 2.6, 0.785),
               [(0.055, 0.0), (0.06, 0.01), (0.05, 0.03), (0.055, 0.07), (0.035, 0.085), (0.03, 0.09)],
               COL_IRON, segments=10)
    # (pass 575) LIT BY NIGHT, NOT BY DAY: "She crossed the room and sat at
    # the small wooden table beside the kerosene lamp. The lamp was not lit;
    # the gray light through the south-facing window was enough" (ch1_morning
    # n30) — it burned amber in every view. The globe is clear glass; its
    # amber glow and the flame belong to the night views (`cab_night`: "The
    # lamp was lit against the rain-darkened light", ch11_per; "stayed lit at
    # the low setting", ch19), and so does its light in the .tscn.
    make_lathe("Lantern_Glass", (0.35, 2.6, 0.875),
               [(0.03, 0.0), (0.045, 0.02), (0.052, 0.07), (0.045, 0.12), (0.03, 0.145)],
               (0.80, 0.85, 0.84, 0.40), segments=10)
    make_lathe("Lantern_Glow__cab_night", (0.35, 2.6, 0.877),
               [(0.026, 0.0), (0.041, 0.02), (0.048, 0.07), (0.041, 0.118), (0.026, 0.141)],
               (0.98, 0.84, 0.48, 0.85), segments=10)
    make_cyl("Lantern_Flame__cab_night", (0.35, 2.6, 0.94), 0.010, 0.05, (1.0, 0.7, 0.2, 1.0), segments=5)
    make_cyl("Lantern_Wick", (0.35, 2.6, 0.890), 0.006, 0.03, (0.20, 0.18, 0.16, 1.0), segments=5)
    make_lathe("Lantern_Cap", (0.35, 2.6, 1.02),
               [(0.03, 0.0), (0.05, 0.015), (0.045, 0.035), (0.025, 0.05), (0.02, 0.06), (0.0, 0.06)],
               COL_IRON, segments=10)
    make_tube("Lantern_Bail", [(0.30, 2.6, 1.03), (0.29, 2.6, 1.10), (0.35, 2.6, 1.14), (0.41, 2.6, 1.10), (0.40, 2.6, 1.03)],
              0.005, COL_IRON, segments=5)


def build_daybed():
    """The daybed against the W wall where Kai slept."""
    with _shift(-1.0, 0.6):   # the daybed against the new W wall
        # draft 5: the frame stands on four turned feet, the mattress and
        # blanket have soft edges, the bolster is the roll it is
        for fi, (fx, fy) in enumerate(((-2.84, 0.96), (-2.00, 0.96), (-2.84, 2.84), (-2.00, 2.84))):
            make_lathe(f"Daybed_Foot_{fi}", (fx, fy, 0.0),
                       [(0.03, 0.0), (0.04, 0.02), (0.03, 0.05), (0.035, 0.08)], COL_WOOD_DK, segments=8)
        make_chamfer_box("Daybed_Frame", (-2.42, 1.9, 0.21), (0.92, 2.00, 0.26), COL_WOOD_DK, chamfer=0.012)
        make_chamfer_box("Daybed_Mattress", (-2.42, 1.9, 0.44), (0.86, 1.92, 0.16), (0.90, 0.86, 0.78, 1.0), chamfer=0.03)
        make_cyl("Daybed_Bolster", (-2.78, 1.9, 0.62), 0.11, 1.85, COL_WOOL, axis='Y', segments=10)
        make_chamfer_box("Daybed_Blanket", (-2.33, 1.5, 0.545), (0.74, 0.95, 0.06), (0.56, 0.40, 0.30, 1.0), chamfer=0.015)   # clear of the bolster (2026-09-07)
        # draped over the room-side edge, down the frame (interior draft 9)
        make_chamfer_box("Daybed_Blanket_Drape", (-1.95, 1.5, 0.40), (0.02, 0.95, 0.29), (0.52, 0.37, 0.28, 1.0), chamfer=0.006)
    # Chair by the SOUTH window, main room ("The chair by the south
    # window" / "Finn on the floor by the south window")
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("South_Window_W", (-2.0, 0.10, 1.55), width=1.70, height=1.50, room_dir=+1)   # 2026-11-10 ("look at windows, if they are too small"): 1.50 tall, sill 0.80 (was 1.00)   # (draft 10: a pair, was 1.10)
    make_box("South_Window_W_Mullion", (-2.0, 0.155, 1.55), (0.06, 0.07, 1.50), COL_WOOD_DK)
    make_chair("SWChair", -1.70, 0.95, yaw=3.1416, wood=COL_WOOD, w=0.44)


def build_east_room():
    """The east room behind the partition: the bed with its window
    above ("the window above the bed gave her the gray-green of
    cedars"), the writing desk with the cedar shelf ("the reader
    was on the shelf where it had been since '46"), the basin with
    the mirror over it."""
    with _shift(1.0, 0.0):   # the bed wall: the E wall moved +1
        # Bed along the E wall — the furniture kit's frame bed (draft 5):
        # legs, rails, a deck, the mattress, a made bed with its blanket
        # turned down and the pillows at the head (+Y, where they were)
        make_bed("EBed", 2.10, 1.75, head="+Y", w=1.45, d=1.90, style="frame",
                 frame_col=COL_WOOD_DK, mattress_col=(0.90, 0.86, 0.78, 1.0),
                 blanket_col=COL_WOOL, pillow_col=(0.96, 0.92, 0.86, 1.0), pillows=2,
                 made=True, headboard=False)   # no headboard: shot_insert_chest looks past the bed's head at the chest
        # The window above the bed (E wall) — cedars beyond
        # on the wall's room face, glass in front of the frame (2026-09-24: frame and glass
        # were offset from the wall's CENTRE line — inside the wall, never visible)
        # (2026-11-10: 1.40 tall, sill 0.95 over the bed — it was 1.02 with its sill at 1.24)
        make_frame_ring("EBed_Win_Frame", (2.88, 1.45, 1.65), (0.04, 1.60, 1.53), COL_WOOD_DK,
                        trim={"room_dir": -1, "face_off": 0.02, "stool_out": 0.10})   # (pass 816) stool, casing, apron: the dish's sill is the stool
        # "the window above the bed gave her the gray-green of cedars" (ch1):
        # the glass was a dark solid pane with nothing behind it (sheet 42) —
        # it is the cedars' grey-green now, with a cross of glazing bars
        make_box("EBed_Win_Glass", (2.85, 1.45, 1.65), (0.02, 1.46, 1.40), (0.50, 0.58, 0.52, 0.30))   # 2026-12-20: alpha 0.30 (was 1.0, an opaque green slab LocaleRain skipped)
        make_box("EBed_Win_Muntin_V", (2.835, 1.45, 1.65), (0.01, 0.04, 1.40), COL_WOOD_DK)
        make_box("EBed_Win_Muntin_H", (2.835, 1.45, 1.65), (0.01, 1.46, 0.04), COL_WOOD_DK)
        # (pass 473) "The cabin smelled like cedar smoke and kerosene and the
        # rosemary Tem had been burning in a clay dish on the windowsill since
        # Saturday" (vol7 ch1_morning n17): the window had no sill and there
        # was no dish — the close-up found beams. A sill board under the
        # window, the clay dish on it, the burnt rosemary sprig and its ash.
        clay = (0.66, 0.36, 0.24, 1.0)
        make_lathe("Clay_Dish_Bowl", (2.775, 1.12, 0.9450), [(0.0, 0.0), (0.034, 0.0), (0.048, 0.018), (0.050, 0.024), (0.0, 0.024)], clay, segments=14)
        make_cyl("Clay_Dish_Ash", (2.775, 1.12, 0.9695), 0.040, 0.001, (0.56, 0.54, 0.50, 1.0), segments=12)
        make_tube("Rosemary_Sprig", [(2.765, 1.07, 0.9710), (2.775, 1.11, 0.9730), (2.787, 1.15, 0.9740), (2.795, 1.18, 0.9750)], 0.0025, (0.30, 0.36, 0.22, 1.0), segments=5)
        for ni in range(7):
            ny = 1.085 + ni * 0.013
            for sd in (-1, 1):
                make_box(f"Rosemary_Needle_{ni}_{'L' if sd < 0 else 'R'}", (2.775 + ni * 0.003 + sd * 0.006, ny, 0.9745), (0.012, 0.0025, 0.002), (0.26, 0.40, 0.26, 1.0))
        make_tube("Rosemary_Burnt_Tip", [(2.763, 1.065, 0.9710), (2.759, 1.052, 0.9710)], 0.003, (0.12, 0.10, 0.09, 1.0), segments=5)
        # one mesh each (perf_gate: 19 parts put the cabin 75 draw calls over its cap)
        from _props.geometry import join_prefix
        join_prefix("Rosemary")
        join_prefix("Clay_Dish")
    with _shift(0.25, 0.0):   # the desk under its S window (+0.25)
        # Writing desk against the S wall + the south window over it —
        # the kit table: turned legs, an apron, a stretcher (draft 5)
        # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
        make_window("South_Window_E", (2.0, 0.10, 1.45), width=0.95, height=0.95, room_dir=+1)
        make_table("Desk", 1.75, 0.55, w=0.95, d=0.60, h=0.75, wood=COL_WOOD, top_col=COL_WOOD)
        make_box("Desk_Notebook", (1.72, 0.52, 0.7575), (0.26, 0.20, 0.015), (0.30, 0.26, 0.22, 1.0))
        make_cyl("Desk_Pen", (1.90, 0.44, 0.754), 0.004, 0.14, (0.16, 0.16, 0.18, 1.0), axis='X', segments=5)
        # The cedar shelf above the desk — player, books, notebooks
        make_box("Cedar_Shelf", (1.75, 0.16, 1.55), (1.10, 0.24, 0.04), (0.56, 0.40, 0.24, 1.0))
        make_box("Shelf_Player_Body", (1.45, 0.16, 1.63), (0.24, 0.16, 0.10), (0.20, 0.20, 0.22, 1.0))
        # (pass 474) "The player sat on the shelf in its case ... She took the
        # player down" (epilogue_morning n15-17): a black box. Its face: the
        # disc slot, the small display, the three buttons, the power light.
        make_box("Shelf_Player_Slot", (1.45, 0.2405, 1.655), (0.16, 0.002, 0.006), (0.06, 0.06, 0.07, 1.0))
        make_box("Shelf_Player_Display", (1.39, 0.2405, 1.615), (0.07, 0.002, 0.025), (0.22, 0.34, 0.30, 1.0))
        for bi_, bx_ in enumerate((1.48, 1.51, 1.54)):
            make_cyl(f"Shelf_Player_Button_{bi_}", (bx_, 0.2425, 1.612), 0.007, 0.005, (0.66, 0.66, 0.68, 1.0), axis='Y', segments=8)
        make_box("Shelf_Player_Power_Light", (1.555, 0.2405, 1.648), (0.006, 0.002, 0.006), (0.30, 0.90, 0.40, 1.0))
        from _props.geometry import join_prefix as _jp_player
        _jp_player("Shelf_Player")     # one mesh named Shelf_Player, as before (perf_gate)
        for bi in range(4):
            make_box(f"Shelf_Book_{bi}", (1.80 + bi * 0.10, 0.16, 1.66),
                     (0.07, 0.16, 0.20), [(0.48, 0.20, 0.16, 1.0), (0.22, 0.30, 0.24, 1.0),
                                          (0.60, 0.52, 0.36, 1.0), (0.30, 0.26, 0.34, 1.0)][bi])
    # Basin + mirror on the partition side — the enamel bowl is a
    # bowl (draft 5), with the pitcher beside it
    # east of the front door's swing (2026-09-24, the user: "doorways obstructed")
    make_chamfer_box("Basin_Stand", (0.75, 0.35, 0.42), (0.44, 0.36, 0.84), COL_WOOD, chamfer=0.01)
    make_lathe("Basin_Bowl", (0.75, 0.35, 0.84),
               [(0.08, 0.0), (0.13, 0.02), (0.165, 0.07), (0.175, 0.09), (0.16, 0.09), (0.0, 0.085)],
               (0.86, 0.86, 0.84, 1.0), segments=14)
    make_lathe("Basin_Pitcher", (0.62, 0.24, 0.84),
               [(0.045, 0.0), (0.06, 0.03), (0.065, 0.12), (0.045, 0.19), (0.05, 0.22), (0.0, 0.22)],
               (0.86, 0.86, 0.84, 1.0), segments=10)
    # over the basin on the S wall (2026-10-09: it stood INSIDE the partition, never seen)
    make_box("Basin_Mirror_Frame", (0.75, 0.115, 1.45), (0.42, 0.03, 0.56), COL_WOOD_DK)
    make_box("Basin_Mirror", (0.75, 0.133, 1.45), (0.34, 0.006, 0.48), (0.68, 0.74, 0.78, 1.0))


def build_wall_dressing():
    """North-wall art + antlers — now actually ON the wall (the old
    coords floated them 0.18 m outside the building)."""
    with _shift(0.0, 2.0):   # on the N wall
        make_box("NorthWall_Frame", (-0.6, ROOM_D-0.12, 1.9), (0.5, 0.03, 0.4), COL_WOOD_DK)
        make_box("NorthWall_Frame_Art", (-0.6, ROOM_D-0.13, 1.9), (0.42, 0.02, 0.32), (0.46, 0.52, 0.44, 1.0))
        for sgn in (-1, +1):
            make_cyl("Antler_%+d" % sgn, (0.8 + sgn * 0.18, ROOM_D-0.12, 2.1), 0.02, 0.4,
                     (0.78, 0.74, 0.62, 1.0), segments=5)
            make_cyl("Antler_%+d_Tine" % sgn, (0.8 + sgn * 0.30, ROOM_D-0.12, 2.25), 0.015, 0.2,
                     (0.78, 0.74, 0.62, 1.0), segments=4)
    with _shift(0.0, 1.0):   # over the table
        # The hanging oil lamp over the table — the cabin's practical
        # (no fluorescents in an off-grid kerosene cabin)
        # (draft 5: the font is a brass lathe with a burner collar, the
        # chimney flares, a tin reflector-shade hangs over it, three chains)
        for ci, ang in enumerate((0.0, 2.094, 4.189)):
            # from the ceiling itself (2026-09-23: 1.4 cm under it — the whole lamp hung on nothing)
            make_tube(f"OilLamp_Chain_{ci}", [(0.0, 2.9, CEIL - 0.01), (0.11 * _m.cos(ang), 2.9 + 0.11 * _m.sin(ang), CEIL - 0.50)],
                      0.006, COL_IRON, segments=4)
        make_lathe("OilLamp_Shade", (0.0, 2.9, CEIL - 0.56),
                   [(0.0, 0.06), (0.06, 0.06), (0.16, 0.0), (0.17, 0.0), (0.07, 0.065), (0.0, 0.065)],
                   (0.72, 0.68, 0.60, 1.0), segments=12)
        make_lathe("OilLamp_Font", (0.0, 2.9, CEIL - 0.72),
                   [(0.04, 0.0), (0.09, 0.02), (0.10, 0.07), (0.08, 0.11), (0.05, 0.125), (0.05, 0.14), (0.035, 0.15)],
                   (0.66, 0.52, 0.24, 1.0), segments=12)
        make_lathe("OilLamp_Chimney", (0.0, 2.9, CEIL - 0.57),
                   [(0.035, 0.0), (0.05, 0.03), (0.045, 0.10), (0.03, 0.17), (0.028, 0.19)],
                   (0.96, 0.86, 0.55, 0.8), segments=10)
        make_cyl("OilLamp_Flame", (0.0, 2.9, CEIL - 0.54), 0.010, 0.04, (1.0, 0.72, 0.24, 1.0), segments=5)
    with _shift(1.0, 2.0):   # the main room's E window, by the stove
        # Curtained E window in the main… now inside the east room wall
        # segment north of the partition (main room's east outlook)
        # (2026-11-10: 1.40 x 1.40 — it was 1.24 x 0.94)
        make_frame_ring("Window_E_Frame", (2.88, 4.2, 1.65), (0.04, 1.56, 1.56), COL_WOOD_DK, bar=0.08,
                        trim={"room_dir": -1, "face_off": 0.02})   # (pass 816) it had no sill at all
        make_box("Window_E_Glass", (2.85, 4.2, 1.65), (0.02, 1.40, 1.40), COL_GLASS)
        for sgn in (-1, +1):
            make_box("Window_E_Curtain_%+d" % sgn, (2.815, 4.2 + sgn * 0.63, 1.65),
                     (0.05, 0.34, 1.60), (0.60, 0.28, 0.24, 1.0))


def build_runner_2026_10():
    """The braided runner (interior draft 8, in the 8 x 8 plan's own
    coordinates): from inside the door toward the table, the floor's
    widened middle. Oval rounds of rag braid, outer to inner."""
    for ri, (sx2, sy2, col) in enumerate(((1.00, 1.70, (0.42, 0.30, 0.24, 1.0)), (0.84, 1.52, (0.56, 0.44, 0.30, 1.0)),
                                          (0.66, 1.32, (0.36, 0.40, 0.44, 1.0)), (0.46, 1.10, (0.50, 0.36, 0.28, 1.0)))):
        make_chamfer_box(f"Runner_Rug_Round_{ri}", (0.0, 1.75, 0.003 + ri * 0.002), (sx2, sy2, 0.006), col, chamfer=0.002)


def build_cabin_draft9_2026_10():
    """Interior draft 9 (2026-10-09, the 8 x 8 plan's own coordinates).

    - THE STOVE'S SHELF: on the N wall between the antlers and the stove
      pipe, on two iron brackets — the tins a cabin with no store for
      twenty miles keeps (coffee, tea, sugar, matches), two jars, the
      grinder.
    - THE PEGS by the east room's door: a peg rail on the east room's
      north wall, Tem's wool coat and a cap on it, the rain jacket — the
      main room's south-east corner was bare floor and plaster.
    """
    # the shelf
    # (2026-11-09) a WINDOW shelf: the second north window (opening x 1.40..
    # 2.50) is behind it, and its back edge stood in the glass and the
    # muntins. 6 cm off the glass now, as wide as the window's frame so the
    # brackets bear on the jambs; the tins and jars against the daylight
    # (the jar of beans no longer stands inside the grinder)
    # (2026-12-20, pass 815) OFF the window. The user, of the cabin: "shelves
    # running across undressed windows looks weird." It hangs on WALL now, under
    # the antlers (x 0.5..1.1 at 2.1 m) and east of the north-wall picture: the
    # second north window (x 1.40..2.50) is clear daylight again.
    # x 0.42..1.32 at 1.45 m: clear of the cedar shelf above the lamp (x -0.16..0.28,
    # 1.55 m; the overlap gate caught Eddvard's bowl in a tin) and of the window
    sx0, sx1, sy, sz = 0.42, 1.32, ROOM_D - 0.10 - 0.12, 1.45
    make_box("Stove_Shelf", ((sx0 + sx1) / 2.0, sy, sz), (sx1 - sx0, 0.22, 0.03), COL_WOOD)
    for bi, bx in enumerate((sx0 + 0.07, sx1 - 0.07)):
        make_box(f"Stove_Shelf_Bracket_{bi}", (bx, ROOM_D - 0.10 - 0.08, sz - 0.10), (0.03, 0.16, 0.17), COL_IRON)
    tins = ((0.50, 0.18, 0.14, 0.16), (0.24, 0.32, 0.40, 0.13), (0.70, 0.64, 0.50, 0.11), (0.36, 0.20, 0.16, 0.09))
    for ti, (r, g, b, h) in enumerate(tins):
        tx = sx0 + 0.09 + ti * 0.125
        make_lathe(f"Stove_Shelf_Tin_{ti}", (tx, sy, sz + 0.015),
                   [(0.055, 0.0), (0.055, h), (0.058, h + 0.005), (0.058, h + 0.02), (0.0, h + 0.02)], (r, g, b, 1.0), segments=12)
    for ji in range(2):
        jx = sx0 + 0.56 + ji * 0.10
        make_lathe(f"Stove_Shelf_Jar_{ji}", (jx, sy, sz + 0.015),
                   [(0.04, 0.0), (0.045, 0.01), (0.045, 0.12), (0.035, 0.145), (0.033, 0.16)], (0.80, 0.82, 0.72, 0.85), segments=10)
        make_cyl(f"Stove_Shelf_Jar_{ji}_Beans", (jx, sy, sz + 0.065), 0.042, 0.10, (0.38, 0.22, 0.14, 1.0), segments=10)
    # the grinder, a box mill with its crank, at the shelf's end
    make_box("Stove_Shelf_Grinder", (sx1 - 0.10, sy, sz + 0.075), (0.11, 0.11, 0.12), COL_WOOD_DK)
    make_cyl("Stove_Shelf_Grinder_Hopper", (sx1 - 0.10, sy, sz + 0.150), 0.04, 0.03, COL_IRON, segments=8)
    make_box("Stove_Shelf_Grinder_Crank", (sx1 - 0.10, sy, sz + 0.172), (0.10, 0.012, 0.012), COL_IRON)
    # (pass 815) the goods joined: two meshes, not fourteen — moved off the
    # window into the room's middle lights, the separate parts cost ~180 draws
    join_named("Stove_Shelf", ["Stove_Shelf", "Stove_Shelf_Grinder"])
    join_named("Stove_Shelf_Tin_Iron", [f"Stove_Shelf_Tin_{i}" for i in range(4)]
               + [f"Stove_Shelf_Bracket_{i}" for i in range(2)]
               + [f"Stove_Shelf_Jar_{i}_Beans" for i in range(2)]
               + ["Stove_Shelf_Grinder_Hopper", "Stove_Shelf_Grinder_Crank"])
    # the pegs on the east room's north wall (its north face at y 3.0)
    py, pz = 3.0 + 0.012, 1.68
    make_box("Coat_Peg_Rail", (3.05, py, pz), (1.10, 0.024, 0.09), COL_WOOD)
    for pi, px in enumerate((2.65, 3.05, 3.45)):
        make_cyl(f"Coat_Peg_{pi}", (px, py + 0.05, pz), 0.012, 0.08, COL_WOOD_DK, axis='Y', segments=6)
    # Tem's wool coat, the cap over it, the rain jacket on the third peg
    # (2026-12-20) hung coats, not slabs: the Machine read the flat 0.44 x 0.86
    # boxes as "shadow like rectangles that suggest a window through a wall"
    make_hanging_coat("Coat_Wool", (2.65, py + 0.05, pz), (0.0, 1.0), (0.30, 0.30, 0.34, 1.0),
                      length=0.86, width=0.46, seed=1)
    make_lathe("Coat_Cap", (3.05, py + 0.10, pz - 0.10), [(0.09, 0.0), (0.09, 0.06), (0.06, 0.10), (0.0, 0.11)], (0.62, 0.30, 0.28, 1.0), segments=10)
    make_hanging_coat("Coat_Rain_Jacket", (3.45, py + 0.05, pz), (0.0, 1.0), (0.24, 0.34, 0.26, 1.0),
                      length=0.74, width=0.42, depth=0.11, hood=True, seed=2)
    # a boot tray under them, the shape of a wet day
    make_box("Coat_Boot_Tray", (3.05, 3.30, 0.012), (1.00, 0.40, 0.024), (0.20, 0.20, 0.20, 1.0))
    for bi, bx in enumerate((2.80, 2.95)):
        make_chamfer_box(f"Coat_Boot_{bi}_Foot", (bx, 3.32, 0.064), (0.10, 0.26, 0.08), (0.30, 0.22, 0.14, 1.0), chamfer=0.02)
        make_cyl(f"Coat_Boot_{bi}_Shaft", (bx, 3.38, 0.24), 0.05, 0.27, (0.30, 0.22, 0.14, 1.0), segments=10)


def build_architecture_2026_10():
    """INTERIOR DRAFT 10 · THE ARCHITECTURE (2026-10-11, the user: "Cabin
    needs more windows, more consideration to the space, a better
    architecture. Not a box."). The room is open to its roof: the planked
    underside of the two slabs, eight rafter pairs 1 m apart, the ridge
    beam, four collar ties at 4.9; three TIE BEAMS span the room at the
    eave height CEIL (the oil lamp hangs from the middle one over the
    table). Windows in both gables under the ridge, a west window north of
    the shop, a second north window by the stove (their frames and glass;
    the openings are cut in build_shell / the exterior). The east room —
    "a small annex Eddvard had added in '85" — gets its own low cedar
    ceiling on two joists, so the main room's height is read against it.
    Draft 11 targets: the posts' plinths; a pegged knee brace at each tie
    beam's end; the gable windows' outside casing; the W window's view
    (the lean-to is NW — a stump and the creek's bend); the loft's
    footboard; a second lamp off the north tie beam over the stove."""
    pitch = 0.80
    under_s = lambda y: CEIL + pitch * (y + 0.20)
    ridge_y = ROOM_D / 2.0
    ridge_z = under_s(ridge_y)
    under_n = lambda y: ridge_z - pitch * (y - ridge_y)
    plank, timber = (0.50, 0.40, 0.31, 1.0), (0.38, 0.27, 0.17, 1.0)   # (pass 347) aged cedar, with the walls
    # the roof's underside, planked (a hair under the slabs so it does not fight them)
    def plank_piece(name, ya, yb, under, x0, x1):
        _prism_ccw(name, ((x0 + x1) / 2.0, 0.0, 0.0),
                   [(ya, under(ya) - 0.035), (yb, under(yb) - 0.035), (yb, under(yb) - 0.005), (ya, under(ya) - 0.005)],
                   x1 - x0, plank)
    plank_piece("Roof_Plank_N", ridge_y, ROOM_D + 0.10, under_n, -ROOM_W / 2.0, ROOM_W / 2.0)
    # (draft 14) the S planking in four round the skylight (x -0.9..0.9, y 1.6..2.8)
    plank_piece("Roof_Plank_S", -0.10, 1.6, under_s, -ROOM_W / 2.0, ROOM_W / 2.0)
    plank_piece("Roof_Plank_S_Hi", 2.8, ridge_y, under_s, -ROOM_W / 2.0, ROOM_W / 2.0)
    plank_piece("Roof_Plank_S_Mid_W", 1.6, 2.8, under_s, -ROOM_W / 2.0, -0.9)
    plank_piece("Roof_Plank_S_Mid_E", 1.6, 2.8, under_s, 0.9, ROOM_W / 2.0)
    # the ridge beam, and the rafters down each side of it
    make_box("Ridge_Beam", (0.0, ridge_y, ridge_z - 0.17), (ROOM_W + 0.2, 0.14, 0.26), timber)
    for ri, rx in enumerate([-3.5 + 1.0 * i for i in range(8)]):
        for nm, ya, yb, under in (("S", 0.12, ridge_y - 0.07, under_s), ("N", ridge_y + 0.07, ROOM_D - 0.12, under_n)):
            _prism_ccw(f"Roof_Rafter_{ri}_{nm}", (rx, 0.0, 0.0),
                       [(ya, under(ya) - 0.21), (yb, under(yb) - 0.21), (yb, under(yb) - 0.04), (ya, under(ya) - 0.04)],
                       0.08, timber)
    # collar ties at 4.9 m on every other rafter
    tie_y0 = (4.90 - CEIL) / pitch - 0.20
    for ti, tx in enumerate((-2.5, -0.5, 1.5, 3.5)):
        make_box(f"Roof_Collar_Tie_{ti}", (tx, ridge_y, 4.82), (0.08, ROOM_D - 2.0 * tie_y0, 0.16), timber)
    # the three tie beams at the eave height, wall to wall (the lamp's chains
    # start at CEIL - 0.01: inside the middle one)
    for bi, by in enumerate((1.50, 3.90, 6.30)):
        make_box(f"Tie_Beam_{bi}", (0.0, by, CEIL - 0.11), (ROOM_W + 0.2, 0.16, 0.22), timber)
    # ── the windows' frames and glass on the room faces ──
    glass = COL_GLASS
    # the gables: frame and pane on the inside face (x -3.9 / +3.9)
    for e, nm in ((-1, "W"), (1, "E")):
        fx = e * (ROOM_W / 2.0 - 0.12)
        make_frame_ring(f"Gable_{nm}_Win_Frame", (fx, 4.0, 4.75), (0.04, 1.30, 1.00), COL_WOOD_DK)
        make_box(f"Gable_{nm}_Win_Glass", (fx - e * 0.03, 4.0, 4.75), (0.02, 1.16, 0.86), glass)
        make_box(f"Gable_{nm}_Win_Muntin_V", (fx - e * 0.015, 4.0, 4.75), (0.01, 0.04, 0.86), COL_WOOD_DK)
        make_box(f"Gable_{nm}_Win_Muntin_H", (fx - e * 0.015, 4.0, 4.75), (0.01, 1.16, 0.04), COL_WOOD_DK)
    # the west window north of the shop (opening y 6.60..7.60, z 1.05..2.05)
    # (2026-11-10: 1.20 x 1.15 over the counter, to the loft ledger — it was 1.00 x 1.00)
    make_frame_ring("West_Window_Frame", (-ROOM_W / 2.0 + 0.12, 7.10, 1.625), (0.04, 1.30, 1.25), COL_WOOD_DK,
                    trim={"room_dir": 1, "face": -ROOM_W / 2.0 + 0.10})   # (pass 816) stool/casing/apron, was a loose sill + end blocks
    make_box("West_Window_Glass", (-ROOM_W / 2.0 + 0.15, 7.10, 1.625), (0.02, 1.16, 1.11), glass)
    make_box("West_Window_Muntin_V", (-ROOM_W / 2.0 + 0.135, 7.10, 1.625), (0.01, 0.04, 1.11), COL_WOOD_DK)
    make_box("West_Window_Muntin_H", (-ROOM_W / 2.0 + 0.135, 7.10, 1.625), (0.01, 1.16, 0.04), COL_WOOD_DK)
    # the second north window, by the stove (opening x 1.40..2.50, z 1.30..2.30)
    make_frame_ring("North_Window_E_Frame", (1.95, ROOM_D - 0.12, 1.675), (1.20, 0.04, 1.35), COL_WOOD_DK,
                    trim={"room_dir": -1, "face": ROOM_D - 0.10})   # (pass 816)
    make_box("North_Window_E_Glass", (1.95, ROOM_D - 0.15, 1.675), (1.06, 0.02, 1.21), glass)
    make_box("North_Window_E_Muntin_V", (1.95, ROOM_D - 0.135, 1.675), (0.04, 0.01, 1.21), COL_WOOD_DK)
    make_box("North_Window_E_Muntin_H", (1.95, ROOM_D - 0.135, 1.675), (1.06, 0.01, 0.04), COL_WOOD_DK)
    # ── the annex's ceiling: the east room under its own low cedar lid ──
    make_box("East_Room_Ceil", (2.65, 1.50, ANNEX_CEIL + 0.03), (2.50, 2.80, 0.06), (0.52, 0.38, 0.25, 1.0))   # inside the walls' faces (x 1.4..3.9, y 0.1..2.9)
    for ji, jy in enumerate((0.90, 2.00)):
        make_box(f"East_Room_Joist_{ji}", (2.65, jy, ANNEX_CEIL - 0.06), (2.46, 0.08, 0.12), timber)


def build_nature_let_in_2026_10():
    """INTERIOR DRAFT 11 · NATURE LET IN (2026-10-11, the user: "The cabin
    exists in nature but lets it in through windows, lighting, art and wood
    sculpture in the build itself").
    WINDOWS — every opening has the clearing past it: a bigleaf maple, a
    stump and ferns and the creek's bend past the new west window; a
    salmonberry thicket and a stump past the north window by the stove
    (the gable windows look into the Sitkas' crowns).
    LIGHT — in the .tscn: a shaft from the east gable window across the
    rafters onto the table, the west and north windows' light on the
    floor (cabin_interior_day), and the moon through the west gable at
    night.
    ART — pressed sword-fern frames on the east room's partition, a
    driftwood branch over the daybed, a cedar panel of three salmon in
    relief on the north wall over the stove's thimble.
    THE CARVED FRAME — Olaf's work in the structure: a curved knee brace
    under each tie beam's end, carved capitals on the loft's posts with
    the cedar face (vol 7's face in the wall) cut into each, a turned
    newel at the loft rail's west end with a carved crow on it.
    Draft 12 targets: the braces' leaf relief; the ridge beam's ends as
    bird heads at the gables; a carved lintel over the front door; the
    window sills' end-blocks; a second lamp off the north tie beam; the
    salmon panel's river line; moss on the stump."""
    cedar_lt, cedar, cedar_dk = (0.72, 0.54, 0.34, 1.0), (0.64, 0.48, 0.31, 1.0), COL_WOOD_DK
    timber = (0.38, 0.27, 0.17, 1.0)
    # ── THE CARVED FRAME ──
    # knee braces: a curved, tapering brace from the gable wall to each tie beam's underside
    for bi, by in enumerate((1.50, 3.90, 6.30)):
        for e, nm in ((1, "E"), (-1, "W")):
            if by > 6.0 and e < 0:
                continue   # the north beam's west end is over the loft: a brace there hangs at a sleeper's head
            poly = [(e * 3.90, 2.46), (e * 3.90, 2.70), (e * 3.66, 2.95), (e * 3.30, 3.16), (e * 3.00, 3.18),
                    (e * 2.96, 3.14), (e * 3.28, 3.00), (e * 3.60, 2.78)]
            _prism_ccw(f"Tie_Beam_{bi}_Brace_{nm}", (0.0, by, 0.0), poly, 0.12, timber, axis="Y")
    # (draft 16: the posts are gone — the loft hangs from the roof) Olaf's
    # two cedar faces, carved into the front beam's room face at its ends
    for fi, px in enumerate((-3.70, -0.80)):
        fy = 4.60 - 0.07 - 0.012
        fz = LOFT_Z - 0.11
        make_chamfer_box(f"Loft_Beam_Face_{fi}", (px, fy, fz), (0.10, 0.028, 0.15), cedar_lt, chamfer=0.03)
        make_box(f"Loft_Beam_Face_{fi}_Brow", (px, fy - 0.016, fz + 0.045), (0.08, 0.008, 0.012), cedar_dk)
        make_box(f"Loft_Beam_Face_{fi}_Nose", (px, fy - 0.016, fz + 0.005), (0.016, 0.008, 0.055), cedar_dk)
        for e in (-1, 1):
            make_box(f"Loft_Beam_Face_{fi}_Eye_{'L' if e < 0 else 'R'}", (px + e * 0.025, fy - 0.015, fz + 0.028), (0.02, 0.006, 0.01), (0.22, 0.14, 0.09, 1.0))
        make_box(f"Loft_Beam_Face_{fi}_Mouth", (px, fy - 0.015, fz - 0.045), (0.034, 0.006, 0.008), (0.22, 0.14, 0.09, 1.0))
    # the rail's west newel, turned, with Olaf's crow on its cap
    nx, ny, nz = -3.85, 4.60, LOFT_Z + 0.10   # (draft 16) the loft's front edge is y 4.60 now
    make_lathe("Loft_Newel", (nx, ny, nz),
               [(0.05, 0.0), (0.05, 0.05), (0.034, 0.08), (0.046, 0.30), (0.030, 0.50), (0.044, 0.62), (0.036, 0.70), (0.058, 0.76), (0.058, 0.80)],
               cedar_dk, segments=10)
    make_blob("Loft_Newel_Crow", (nx + 0.015, ny, nz + 0.86), 0.055, (0.12, 0.11, 0.12, 1.0), noise=0.10, seed=3, squash=0.75)
    make_lathe("Loft_Newel_Crow_Head", (nx - 0.05, ny, nz + 0.90), [(0.0, 0.0), (0.03, 0.01), (0.034, 0.03), (0.02, 0.05), (0.0, 0.055)], (0.12, 0.11, 0.12, 1.0), segments=8)
    make_taper_cyl("Loft_Newel_Crow_Beak", (nx - 0.095, ny, nz + 0.925), 0.012, 0.003, 0.05, (0.30, 0.26, 0.20, 1.0), segments=5, axis='X')
    # ── ART OF THE PLACE ──
    # three pressed sword-fern frames on the partition's main-room face (x 1.30)
    for fi, fy in enumerate((1.10, 1.70, 2.30)):
        make_box(f"Fern_Frame_{fi}", (1.285, fy, 1.78), (0.03, 0.30, 0.40), cedar_dk)
        make_box(f"Fern_Frame_{fi}_Mat", (1.268, fy, 1.78), (0.006, 0.25, 0.35), (0.90, 0.88, 0.80, 1.0))
        make_box(f"Fern_Frame_{fi}_Stem", (1.264, fy, 1.78), (0.003, 0.006, 0.28), (0.26, 0.40, 0.20, 1.0))
        for li, lz in enumerate((-0.10, -0.04, 0.02, 0.08)):
            for e in (-1, 1):
                make_rot_box(f"Fern_Frame_{fi}_Leaf_{li}_{'L' if e < 0 else 'R'}", (1.264, fy + e * 0.045, 1.78 + lz + 0.015),
                             (0.003, 0.09, 0.014), (0.30, 0.46, 0.22, 1.0), roll=e * 0.55)
    # a driftwood branch over the daybed on the W wall, on two pegs
    make_tube("Daybed_Driftwood", [(-3.86, 1.70, 1.92), (-3.845, 2.10, 2.00), (-3.86, 2.50, 1.95), (-3.84, 2.90, 2.03), (-3.86, 3.20, 1.94)],
              0.035, (0.66, 0.60, 0.50, 1.0), segments=7)
    for pi_, py in enumerate((2.05, 2.95)):
        make_cyl(f"Daybed_Driftwood_Peg_{pi_}", (-3.88, py, 1.86), 0.012, 0.06, cedar_dk, axis='X', segments=6)
    # the cedar panel over the stove's thimble: three salmon in relief
    make_box("Stove_Wall_Panel", (3.30, ROOM_D - 0.115, 3.05), (1.20, 0.03, 0.60), cedar)
    fish = [(-0.18, 0.0), (-0.11, 0.045), (0.05, 0.05), (0.13, 0.02), (0.18, 0.05), (0.18, -0.05), (0.13, -0.02), (0.05, -0.05), (-0.11, -0.045)]
    for si, (sx_, sz_) in enumerate(((2.95, 3.14), (3.30, 2.98), (3.65, 3.14))):
        _prism_ccw(f"Stove_Wall_Panel_Salmon_{si}", (0.0, ROOM_D - 0.115 - 0.015 - 0.012, 0.0),
                   [(sx_ + u, sz_ + v) for u, v in fish], 0.024, (0.74, 0.56, 0.36, 1.0), axis="Y")
    # ── THE CLEARING PAST THE WINDOWS ──
    trunk, fern = (0.36, 0.28, 0.22, 1.0), (0.24, 0.36, 0.20, 1.0)
    # west: a bigleaf maple, the stump Olaf split on, ferns, the creek's bend north of the shop
    make_taper_cyl("Thru_W_Maple_Trunk", (-6.5, 7.6, YARD_Z + 2.4), 0.24, 0.15, 4.8, trunk, segments=8)
    make_blob("Thru_W_Maple_Crown", (-6.5, 7.6, YARD_Z + 5.6), 1.8, (0.36, 0.50, 0.22, 1.0), noise=0.22, seed=11, squash=0.75)
    make_blob("Thru_W_Maple_Crown_Low", (-5.9, 8.2, YARD_Z + 4.6), 1.1, (0.32, 0.46, 0.20, 1.0), noise=0.22, seed=12, squash=0.7)
    make_lathe("Thru_W_Stump", (-5.3, 7.1, YARD_Z), [(0.34, 0.0), (0.31, 0.30), (0.28, 0.52), (0.24, 0.56), (0.0, 0.56)], (0.40, 0.31, 0.22, 1.0), segments=10)
    for fi, (fx, fy, fr) in enumerate(((-5.9, 6.6, 0.55), (-4.9, 7.9, 0.5), (-6.2, 8.6, 0.6))):
        make_blob(f"Thru_W_Fern_{fi}", (fx, fy, YARD_Z + fr * 0.45), fr, fern, noise=0.30, seed=20 + fi, squash=0.55)
    make_box("Thru_W_Creek_Bend", (-8.0, 9.6, YARD_Z + 0.02), (1.2, 5.2, 0.04), (0.35, 0.42, 0.44, 0.9))
    # north, past the window by the stove: salmonberry, a stump
    for bi, (bx, by, br) in enumerate(((0.9, 9.7, 0.75), (2.75, 10.8, 0.90), (4.5, 9.6, 0.70))):
        make_blob(f"Thru_N_Salmonberry_{bi}", (bx, by, YARD_Z + br * 0.6), br, (0.30, 0.44, 0.22, 1.0), noise=0.28, seed=30 + bi, squash=0.7)
    make_lathe("Thru_N_Stump", (2.4, 9.1, YARD_Z), [(0.28, 0.0), (0.26, 0.28), (0.22, 0.42), (0.0, 0.42)], (0.40, 0.31, 0.22, 1.0), segments=10)


def build_draft12_2026_10():
    """INTERIOR DRAFT 12 (2026-10-11): the loft's own window in the north
    wall over the kitchen window (from Eddvard's mattress: the lean-to, the
    creek); the ridge beam's ends carved as crow heads at both gables ("The
    Crow Rang"); a carved lintel band of five salmon over the front door
    inside, above the 1979 thermometer; a second oil lamp off the north tie
    beam over the stove (its practical is in the .tscn); moss on Olaf's
    stump; the east newel capped like the west. Draft 13 targets: the
    braces' leaf relief; the window sills' end-blocks; the porch posts
    carved to match the loft's; the gable windows' outside casing."""
    cedar_dk, timber = COL_WOOD_DK, (0.38, 0.27, 0.17, 1.0)
    crow = (0.12, 0.11, 0.12, 1.0)
    # the loft's window: frame, glass, muntins, sill on the room face
    make_frame_ring("Loft_Window_Frame", (-2.60, ROOM_D - 0.12, 2.85), (0.90, 0.04, 0.70), cedar_dk,
                    trim={"room_dir": -1, "face": ROOM_D - 0.10})   # (pass 816)
    make_box("Loft_Window_Glass", (-2.60, ROOM_D - 0.15, 2.85), (0.76, 0.02, 0.56), COL_GLASS)
    make_box("Loft_Window_Muntin_V", (-2.60, ROOM_D - 0.135, 2.85), (0.04, 0.01, 0.56), cedar_dk)
    # the ridge beam's crow heads, out of each gable's inner face
    pitch = 0.80
    ridge_z = CEIL + pitch * (ROOM_D / 2.0 + 0.20)
    hz = ridge_z - 0.17
    for e, nm in ((-1, "W"), (1, "E")):
        hx = e * (ROOM_W / 2.0 - 0.10)
        make_lathe(f"Ridge_Beam_Head_{nm}", (hx, ROOM_D / 2.0, hz),
                   [(0.0, 0.0), (0.09, 0.02), (0.11, 0.10), (0.10, 0.20), (0.07, 0.30), (0.0, 0.34)],
                   crow, segments=9, yaw=0.0)
        make_taper_cyl(f"Ridge_Beam_Head_{nm}_Beak", (hx - e * 0.22, ROOM_D / 2.0, hz + 0.24), 0.035, 0.006, 0.18, (0.30, 0.26, 0.20, 1.0), segments=6, axis='X')
    # the carved lintel band over the front door, above the thermometer
    make_box("Front_Door_Lintel", (0.0, 0.125, 2.86), (1.40, 0.05, 0.18), timber)
    fish = [(-0.09, 0.0), (-0.055, 0.025), (0.025, 0.028), (0.065, 0.01), (0.09, 0.028), (0.09, -0.028), (0.065, -0.01), (0.025, -0.028), (-0.055, -0.025)]
    for si, sx_ in enumerate((-0.52, -0.26, 0.0, 0.26, 0.52)):
        _prism_ccw(f"Front_Door_Lintel_Salmon_{si}", (0.0, 0.125 + 0.025 + 0.008, 0.0),
                   [(sx_ + u, 2.86 + v) for u, v in fish], 0.016, (0.70, 0.52, 0.34, 1.0), axis="Y")
    # a second oil lamp off the north tie beam, over the stove's side of the room
    lx, ly = 2.4, 6.30   # west of the tie beam's east brace (it hangs at x 2.96..3.9)
    for ci, ang in enumerate((0.0, 2.094, 4.189)):
        make_tube(f"OilLamp2_Chain_{ci}", [(lx, ly, CEIL - 0.12), (lx + 0.11 * _m.cos(ang), ly + 0.11 * _m.sin(ang), CEIL - 0.60)],
                  0.004, COL_IRON, segments=4)
    make_lathe("OilLamp2_Shade", (lx, ly, CEIL - 0.66), [(0.0, 0.0), (0.06, 0.0), (0.16, 0.08), (0.17, 0.10), (0.0, 0.10)], (0.30, 0.30, 0.32, 1.0), segments=14)
    make_lathe("OilLamp2_Font", (lx, ly, CEIL - 0.82), [(0.03, 0.0), (0.07, 0.03), (0.075, 0.10), (0.05, 0.14), (0.035, 0.16)], COL_COPPER, segments=12)
    make_lathe("OilLamp2_Chimney", (lx, ly, CEIL - 0.67), [(0.025, 0.0), (0.035, 0.04), (0.03, 0.09), (0.02, 0.12)], (0.80, 0.84, 0.86, 0.6), segments=10)
    make_cyl("OilLamp2_Flame", (lx, ly, CEIL - 0.64), 0.010, 0.04, (1.0, 0.72, 0.24, 1.0), segments=5)
    # moss on the stump, and the east newel's cap
    make_blob("Thru_W_Stump_Moss", (-5.25, 7.05, YARD_Z + 0.57), 0.22, (0.30, 0.46, 0.20, 1.0), noise=0.3, seed=41, squash=0.35)
    make_lathe("Loft_Newel_E", (-0.5, 4.60, LOFT_Z + 0.10),   # (draft 16) the corner of the bigger loft
               [(0.05, 0.0), (0.05, 0.05), (0.034, 0.08), (0.046, 0.30), (0.030, 0.50), (0.044, 0.62), (0.036, 0.70), (0.058, 0.76), (0.058, 0.80), (0.03, 0.86), (0.0, 0.88)],
               cedar_dk, segments=10)


def build_draft13_2026_10():
    """INTERIOR DRAFT 13 (2026-10-11): the leaf relief on each knee brace;
    the end-blocks on the west, north and loft window sills; the gable
    windows' outside casing; the front door's inside face dressed — two
    battens, the latch bar, the coat pegs beside it — since the door
    insert framed a flat slab. (The porch posts' cedar faces are in the
    porch builder's loop.) Draft 14 targets: the kitchen window as a pair;
    a carved lintel over the east room's door; the tie beams' ends shaped;
    the loft's footboard; the day room's brightness under day_bright."""
    cedar_lt, timber = (0.72, 0.54, 0.34, 1.0), (0.38, 0.27, 0.17, 1.0)
    leaf = [(0.0, -0.11), (0.05, -0.05), (0.065, 0.03), (0.0, 0.11), (-0.065, 0.03), (-0.05, -0.05)]
    for bi, by in enumerate((1.50, 3.90, 6.30)):
        for e, nm in ((1, "E"), (-1, "W")):
            if by > 6.0 and e < 0:
                continue
            _prism_ccw(f"Tie_Beam_{bi}_Brace_{nm}_Leaf", (0.0, by - 0.06 - 0.005, 0.0),
                       [(e * 3.46 + u, 2.86 + v) for u, v in leaf], 0.01, cedar_lt, axis="Y")
            make_box(f"Tie_Beam_{bi}_Brace_{nm}_Leaf_Vein", (e * 3.46, by - 0.06 - 0.012, 2.86), (0.006, 0.004, 0.18), timber)
    # (pass 816) the sills' end-blocks are gone: the ring windows have a real
    # stool, casing and apron now (make_frame_ring trim=)
    # the gable windows' outside casing
    for e, nm in ((-1, "W"), (1, "E")):
        make_frame_ring(f"Gable_{nm}_Win_Casing", (e * (ROOM_W / 2.0 + 0.12), 4.0, 4.75), (0.04, 1.42, 1.12), (0.46, 0.34, 0.22, 1.0))
    # the front door's inside face: two battens, the latch bar, the coat pegs beside it
    fy = 0.06 + 0.025 + 0.012
    for ri, rz in enumerate((0.40, 1.70)):
        make_box(f"Front_Door_In_Batten_{ri}", (0.0, fy, rz), (0.84, 0.024, 0.14), (0.40, 0.29, 0.19, 1.0))
    make_box("Front_Door_In_Latch_Bar", (-0.30, fy + 0.012, 1.05), (0.34, 0.02, 0.05), COL_IRON)
    make_box("Front_Door_In_Latch_Keeper", (-0.44, fy + 0.012, 1.05), (0.04, 0.03, 0.09), COL_IRON)
    for pi_, px in enumerate((-0.72, -0.90)):
        make_cyl(f"Coat_Peg_{pi_}", (px, 0.10 + 0.05, 1.75), 0.012, 0.10, COL_WOOD_DK, axis='Y', segments=6)
    make_hanging_coat("Coat_Peg_Coat", (-0.90, 0.10 + 0.10, 1.75), (0.0, 1.0), (0.28, 0.30, 0.34, 1.0),
                      length=0.84, width=0.40, seed=3)   # (2026-12-20: hung, was a 0.26 x 0.86 slab)
    # (pass 576) THE SOCK SHELF: "the wool socks the cabin kept on a small
    # shelf by the door for anyone who arrived without their own"
    # (ch1_morning n99). A cedar board over the pegs, three folded pairs.
    # One joined mesh (the cabin stands 57 draw calls under its cap).
    skx, sky, skz = -0.80, 0.10 + 0.085, 1.94
    make_box("Sock_Shelf_Board", (skx, sky, skz), (0.50, 0.17, 0.024), COL_WOOD)
    for bi_, bx_ in enumerate((-0.19, 0.19)):
        make_box(f"Sock_Shelf_Bracket_{bi_}", (skx + bx_, sky - 0.07, skz - 0.07), (0.022, 0.016, 0.12), COL_WOOD_DK)
        make_box(f"Sock_Shelf_Bracket_{bi_}_Arm", (skx + bx_, sky - 0.01, skz - 0.02), (0.022, 0.13, 0.016), COL_WOOD_DK)
    for si_, (sx_, wool_, cuff_) in enumerate(((-0.155, (0.56, 0.55, 0.52, 1.0), (0.42, 0.20, 0.16, 1.0)),
                                               (0.0, (0.76, 0.70, 0.58, 1.0), (0.50, 0.50, 0.48, 1.0)),
                                               (0.155, (0.36, 0.38, 0.34, 1.0), (0.72, 0.66, 0.54, 1.0)))):
        # a pair folded over on itself: the foot under, the leg laid back on it
        make_chamfer_box(f"Sock_Shelf_Pair_{si_}", (skx + sx_, sky, skz + 0.012 + 0.024), (0.105, 0.145, 0.048), wool_, chamfer=0.016)
        make_chamfer_box(f"Sock_Shelf_Pair_{si_}_Fold", (skx + sx_, sky + 0.008, skz + 0.012 + 0.048 + 0.019), (0.100, 0.125, 0.038), wool_, chamfer=0.014)
        make_box(f"Sock_Shelf_Pair_{si_}_Cuff", (skx + sx_, sky + 0.062, skz + 0.012 + 0.048 + 0.019), (0.102, 0.022, 0.040), cuff_)
    from _props.geometry import join_prefix as _jp_sock
    _jp_sock("Sock_Shelf")


def build_draft15_2026_10():
    """INTERIOR DRAFT 15 (2026-10-11): the kitchen pair's outside casing; the
    loft's footboard; a carved lintel over the east room's door (a chip-carved
    band). The skylight's shaft is a day-preset spot in the .tscn. Draft 16
    targets: a window seat where the south chair stands (the chair is canon —
    the seat would take its place); the tie beams' ends shaped; the gable
    windows' muntins as a sash; the stove's thimble plate carved."""
    kw_x0, kw_x1, kw_z0, kw_z1 = -3.40, -1.80, 1.005, 2.205
    make_frame_ring("Kitchen_Window_Casing", ((kw_x0 + kw_x1) / 2.0, ROOM_D + 0.13, (kw_z0 + kw_z1) / 2.0 + 0.02), (1.80, 0.04, kw_z1 - kw_z0 + 0.15), (0.46, 0.34, 0.22, 1.0))
    make_box("Loft_Footboard", (-3.25, 7.00 - 0.95 - 0.03, LOFT_Z + 0.10 + 0.20), (1.34, 0.04, 0.40), COL_WOOD_DK)
    make_box("East_Room_Door_Lintel", (1.975, 2.90 - 0.10 - 0.025, 2.13), (1.02, 0.05, 0.14), (0.38, 0.27, 0.17, 1.0))
    for ci, cx_ in enumerate([1.975 - 0.40 + 0.16 * i for i in range(6)]):
        make_rot_box(f"East_Room_Door_Lintel_Chip_{ci}", (cx_, 2.90 - 0.10 - 0.052, 2.13), (0.07, 0.006, 0.07), (0.70, 0.52, 0.34, 1.0), roll=0.0, yaw=0.0, pitch=0.785)


def build_solar_roof_2026_10():
    """THE SOLAR ROOF (draft 16, 2026-10-11 — the user: "Roof with solar
    panels. Semi futuristic"). Eight panels on the south slab, two arrays
    flanking the skylight (x -3.45..-1.35 and 1.35..3.45, y 0.25..3.65), each
    panel 1.0 x 1.65 m, frameless black glass on a slim aluminium carrier,
    standing 0.08 m off the shakes on two rails per column; a combiner box
    at the west array's eave end; the conduit down the south wall's outside
    to the foundation and in; inside the south-west corner a battery box on
    the floor with the charge controller on the wall over it (its green
    LED), and under the loft deck over the counter a 12 V LED bar — the one
    electric light in a cabin of oil lamps (the loft's lantern is the
    other). The oil lamps stay: the panels run the radio, the phone, Finn's
    UV light. Draft 17 targets: the LED bar as a night practical in the
    .tscn (cool 4000 K, low); a snow-slide stop below the arrays; the
    panels' cells as a faint grid; the controller's cable to the radio."""
    pitch = 0.80
    under_s = lambda y: CEIL + pitch * (y + 0.20)
    th = 0.18
    top = lambda y: under_s(y) + th
    glass, carrier, rail = (0.07, 0.09, 0.14, 1.0), (0.58, 0.60, 0.62, 1.0), (0.42, 0.43, 0.45, 1.0)
    cellline = (0.36, 0.40, 0.48, 1.0)   # (draft 18) the busbars and the gaps between cells
    cols = {"W": (-3.45, -2.40, -1.35), "E": (1.35, 2.40, 3.45)}   # the column edges per array
    rows = ((0.25, 1.90), (2.00, 3.65))
    lift = 0.08
    for arr, xs in cols.items():
        for ci in range(2):
            x0, x1 = xs[ci] + 0.02, xs[ci + 1] - 0.02
            # two rails per column, the full run, on standoffs
            for ri, rx in enumerate((x0 + 0.18, x1 - 0.18)):
                _prism_ccw(f"Roof_Solar_Rail_{arr}{ci}_{ri}", (rx, 0.0, 0.0),
                           [(0.20, top(0.20) + lift - 0.04), (3.70, top(3.70) + lift - 0.04), (3.70, top(3.70) + lift), (0.20, top(0.20) + lift)],
                           0.05, rail)
                for si, sy in enumerate((0.40, 1.95, 3.50)):
                    _prism_ccw(f"Roof_Solar_Standoff_{arr}{ci}_{ri}_{si}", (rx, 0.0, 0.0),
                               [(sy - 0.03, top(sy - 0.03)), (sy + 0.03, top(sy + 0.03)), (sy + 0.03, top(sy + 0.03) + lift - 0.04), (sy - 0.03, top(sy - 0.03) + lift - 0.04)],
                               0.05, rail)
            for pi_, (y0, y1) in enumerate(rows):
                _prism_ccw(f"Roof_Solar_Carrier_{arr}{ci}_{pi_}", ((x0 + x1) / 2.0, 0.0, 0.0),
                           [(y0, top(y0) + lift), (y1, top(y1) + lift), (y1, top(y1) + lift + 0.03), (y0, top(y0) + lift + 0.03)],
                           x1 - x0, carrier)
                _prism_ccw(f"Roof_Solar_Panel_{arr}{ci}_{pi_}", ((x0 + x1) / 2.0, 0.0, 0.0),
                           [(y0 + 0.01, top(y0 + 0.01) + lift + 0.03), (y1 - 0.01, top(y1 - 0.01) + lift + 0.03),
                            (y1 - 0.01, top(y1 - 0.01) + lift + 0.045), (y0 + 0.01, top(y0 + 0.01) + lift + 0.045)],
                           x1 - x0 - 0.02, glass)
                # (draft 18) the cell grid: two busbar lines down the slope, the cell rows across it
                gz = lift + 0.046
                for li, lx in enumerate((x0 + (x1 - x0) / 3.0, x0 + 2.0 * (x1 - x0) / 3.0)):
                    _prism_ccw(f"Roof_Solar_Cell_Line_{arr}{ci}_{pi_}_{li}", (lx, 0.0, 0.0),
                               [(y0 + 0.03, top(y0 + 0.03) + gz), (y1 - 0.03, top(y1 - 0.03) + gz),
                                (y1 - 0.03, top(y1 - 0.03) + gz + 0.003), (y0 + 0.03, top(y0 + 0.03) + gz + 0.003)],
                               0.008, cellline)
                for ri in range(1, 6):
                    ry = y0 + (y1 - y0) * ri / 6.0
                    _prism_ccw(f"Roof_Solar_Cell_Row_{arr}{ci}_{pi_}_{ri}", ((x0 + x1) / 2.0, 0.0, 0.0),
                               [(ry - 0.004, top(ry - 0.004) + gz), (ry + 0.004, top(ry + 0.004) + gz),
                                (ry + 0.004, top(ry + 0.004) + gz + 0.003), (ry - 0.004, top(ry - 0.004) + gz + 0.003)],
                               x1 - x0 - 0.06, cellline)
    # (draft 17) a snow stop below each array: a steel bar on short brackets, 0.10 off the shakes
    for arr, (x0, x1) in (("W", (-3.50, -1.30)), ("E", (1.30, 3.50))):
        _prism_ccw(f"Roof_Snow_Stop_{arr}", ((x0 + x1) / 2.0, 0.0, 0.0),
                   [(0.08, top(0.08) + 0.10), (0.14, top(0.14) + 0.10), (0.14, top(0.14) + 0.16), (0.08, top(0.08) + 0.16)],
                   x1 - x0, rail)
        for bi, bx in enumerate((x0 + 0.20, (x0 + x1) / 2.0, x1 - 0.20)):
            _prism_ccw(f"Roof_Snow_Stop_{arr}_Bracket_{bi}", (bx, 0.0, 0.0),
                       [(0.09, top(0.09)), (0.13, top(0.13)), (0.13, top(0.13) + 0.10), (0.09, top(0.09) + 0.10)],
                       0.04, rail)
    # the combiner box at the west array's eave end, and the conduit: along the
    # eave to the wall's corner, down the south wall outside, in at the foundation
    make_box("Roof_Solar_Combiner", (-3.90, 0.05, top(0.05) + 0.12), (0.22, 0.16, 0.20), (0.30, 0.31, 0.33, 1.0))
    make_box("Roof_Solar_Combiner_LED", (-3.90, -0.04, top(0.05) + 0.16), (0.03, 0.006, 0.03), (0.30, 0.90, 0.40, 1.0))
    make_tube("Solar_Conduit", [(-3.90, -0.02, top(0.05) + 0.02), (-3.90, -0.28, top(-0.20) - 0.06), (-3.90, -0.28, CEIL - 0.30),
                                (-3.90, -0.28, 0.60), (-3.90, -0.14, 0.60)], 0.016, (0.40, 0.41, 0.43, 1.0), segments=6)
    for ci, cz in enumerate((3.0, 2.0, 1.0)):
        make_box(f"Solar_Conduit_Clip_{ci}", (-3.90, -0.25, cz), (0.05, 0.03, 0.04), (0.34, 0.35, 0.37, 1.0))
    # inside: the battery box in the south-west corner, the controller on the wall over it
    make_chamfer_box("Solar_Battery_Box", (-3.62, 0.42, 0.24), (0.50, 0.36, 0.48), (0.26, 0.27, 0.29, 1.0), chamfer=0.01)
    make_box("Solar_Battery_Box_Lid", (-3.62, 0.42, 0.49), (0.52, 0.38, 0.02), (0.22, 0.23, 0.25, 1.0))
    make_box("Solar_Battery_Vent", (-3.62, 0.235, 0.30), (0.30, 0.01, 0.06), (0.16, 0.17, 0.18, 1.0))
    make_box("Solar_Controller", (-3.62, 0.10 + 0.03, 1.10), (0.22, 0.06, 0.16), (0.90, 0.90, 0.88, 1.0))
    make_box("Solar_Controller_Screen", (-3.62, 0.10 + 0.062, 1.13), (0.12, 0.004, 0.05), (0.14, 0.20, 0.24, 1.0))
    make_box("Solar_Controller_LED", (-3.70, 0.10 + 0.062, 1.05), (0.012, 0.004, 0.012), (0.30, 0.90, 0.40, 1.0))
    make_tube("Solar_Controller_Cable", [(-3.62, 0.14, 1.02), (-3.62, 0.14, 0.52)], 0.006, (0.12, 0.12, 0.13, 1.0), segments=5)
    make_tube("Solar_Controller_Feed", [(-3.90, 0.14, 0.60), (-3.72, 0.14, 0.60), (-3.72, 0.14, 1.02)], 0.008, (0.40, 0.41, 0.43, 1.0), segments=5)
    # the LED bar under the loft deck, over the counter
    make_box("Loft_LED_Bar", (-2.85, 6.60, LOFT_Z - 0.03), (1.30, 0.04, 0.03), (0.50, 0.51, 0.53, 1.0))
    make_box("Loft_LED_Bar_Lens", (-2.85, 6.60, LOFT_Z - 0.047), (1.26, 0.03, 0.004), (0.96, 0.95, 0.90, 1.0))
    for ci, cxx in enumerate([-3.44 + 0.084 * i for i in range(15)]):   # (draft 17) the LED cells behind the lens
        make_box(f"Loft_LED_Bar_Cell_{ci}", (cxx, 6.60, LOFT_Z - 0.050), (0.03, 0.02, 0.003), (1.0, 0.98, 0.92, 1.0))
    # (two tubes: the run under the deck and the drop down the wall — one
    # tube's box would span the pot rack's bar)
    make_tube("Loft_LED_Bar_Wire", [(-2.20, 6.60, LOFT_Z - 0.02), (-2.20, 6.60, LOFT_Z - 0.005), (-3.85, 6.60, LOFT_Z - 0.005)],
              0.005, (0.12, 0.12, 0.13, 1.0), segments=5)
    make_tube("Loft_LED_Bar_Wire_Drop", [(-3.86, 6.60, LOFT_Z - 0.005), (-3.86, 6.60, 1.60)],
              0.005, (0.12, 0.12, 0.13, 1.0), segments=5)
    make_box("Loft_LED_Switch", (-3.85, 6.60, 1.50), (0.03, 0.07, 0.11), (0.90, 0.90, 0.88, 1.0))


# (pass 435) build_crow_2026_08 — "THE CROW at the cabin's kitchen window ... on
# the outside sill, which is where it always is" — is gone: no line sets the crow
# on the cabin's sill. Across vol 7 it is on Finn's dash, his shoulder, Lena's or
# Kai's, the porch rail once (ch15), the table inside (ch19-20) — and in 21 views
# the sill bird stood beside those, a second crow (ch19_per: "The crow's at
# Lena's apartment"; ch21_cabin: "The crow was with Lena in town").


def build_crow_inside_2026_11():
    """THE CROW INSIDE (pass 423), at the room's real coordinates. It came
    in on Finn's shoulder; "The crow walked from his shoulder to the table
    … stopped at the cedar piece. The crow stood beside the cedar" (ch19_cedar
    n31), and it stays there, "the crow on the table beside the cedar" (n71,
    n85, n123; ch20_door n11, ch20_each n29) — cab_crow_t. At the start of
    the night (ch19_ring) it is "on the back of the chair Lena had brought
    the perch in for — the perch was in the corner of the kitchen and the
    crow had not yet decided to use it" (n6), "looking at the bowls on the
    table" (n55), until "The crow walked from the back of the chair across
    the table to the cedar bell-piece" (n76) — cab_crow_p. The perch (Finn's,
    "Lena and Kai brought it in anyway", ch19_cedar n123) — cab_perch."""
    from _props.creatures import make_crow
    from _props import creatures as _cr
    from _props.view_tags import Views
    V = Views("cab", {"t": "cab_crow_t", "p": "cab_crow_p", "h": "cab_perch"})
    top_z = 0.785                       # the round table's top (build_table)
    # beside the bell-piece (real 0.30, 4.12), on its far side from the
    # close-up's lens, looking down at it ("stood beside the cedar and
    # looked at it"), clear of Marit's bowl and Brandon's notebook
    with V.tagged("t", _cr):
        make_crow("Crow_Table", 0.26, 4.40, top_z, facing=1.0, scale=0.92)
    # on the top rail of the cushioned chair at the table's north side
    # (Chair_2: real -0.276, 5.088; its back rail at -0.316, 5.258, top 0.905),
    # looking south across the table at the bowls
    with V.tagged("p", _cr):
        make_crow("Crow_Chair", -0.316, 5.258, 0.905, facing=1.0, scale=0.92)
    # Finn's perch in the kitchen corner, against the west wall between the
    # loft ladder and the counter: a weighted round base, a turned post and
    # a T-bar, a seed cup
    px, py = -3.62, 5.00
    wood, dark = (0.46, 0.33, 0.20, 1.0), (0.24, 0.18, 0.12, 1.0)
    make_cyl("Crow_Perch_Base" + V.tag("h"), (px, py, 0.02), 0.20, 0.04, dark, segments=16)
    make_lathe("Crow_Perch_Post" + V.tag("h"), (px, py, 0.04),
               [(0.035, 0.0), (0.024, 0.06), (0.020, 0.60), (0.024, 0.98), (0.018, 1.02), (0.0, 1.03)], wood, segments=10)
    make_cyl("Crow_Perch_Bar" + V.tag("h"), (px, py, 1.06), 0.016, 0.40, wood, segments=8, axis='Y')
    make_cyl("Crow_Perch_Cup" + V.tag("h"), (px, py + 0.21, 1.075), 0.035, 0.035, (0.70, 0.70, 0.68, 1.0), segments=10)
    V.check()
    from _props.geometry import join_prefix     # one object each (perf_gate)
    for pfx in ("Crow_Table", "Crow_Chair", "Crow_Perch"):
        join_prefix(pfx)


def build_wear_personality_2026_08():
    """WHOSE FEET, WHOSE SPILLS (wear-personality pass, 2026-08-19).

    The cabin's wear is TWO AGES deep and the difference is the
    story. Olaf lived here from '79 until he died: his wear is
    DECADES — the Sunday carving spot, the kettle ring, the path
    his feet cut. Tem's vigil is WEEKS — a faint new patch beside
    the daybed. New wear is narrower and shallower-toned than old
    wear; the floor remembers them differently.
    """
    import _props.detail as _det   # module lookups, so _shift can wrap them (2026-10-09)
    floor_dk = (0.36, 0.25, 0.16, 1.0)     # old traffic (12% dark)
    floor_pale = (0.50, 0.38, 0.27, 1.0)   # decades of chair scrape
    floor_new = (0.39, 0.275, 0.185, 1.0)  # weeks-old wear · faint
    ash = (0.30, 0.28, 0.26, 1.0)
    scorch = (0.20, 0.15, 0.11, 1.0)
    shaving = (0.60, 0.48, 0.30, 1.0)
    handworn = (0.62, 0.48, 0.30, 1.0)

    # ── OLAF'S DECADES ─────────────────────────────────────────
    # The path: door → table → kitchen → stove. Forty-five years
    # of the same three destinations.
    _det.make_traffic_wear("Wear_Olaf_Path",
                      [(0.0, 0.6), (-0.3, 2.2), (-1.6, 3.4), (-2.3, 5.2), (-2.2, 6.6)],   # (2026-10-09: round the table's west side to the counter)
                      width=0.55, tint=floor_dk)
    _det.make_traffic_wear("Wear_Olaf_Path_Stove",
                      [(1.0, 4.6), (1.6, 5.6), (1.9, 6.8), (2.6, 7.1)],   # (2026-10-09: between the armchairs to the stove door)
                      width=0.5, tint=floor_dk)
    with _shift(0.0, 1.0):   # at the table
        # THE SUNDAY SPOT · Olaf carved "a little of it every Sunday
        # afternoon" for decades, in the chair nearest the east light
        # at the table. The floor there is scraped PALE (chair legs),
        # with a shaving-dust crescent no broom ever fully got.
        _det.make_floor_stain("Wear_SundaySpot_Scrape", (0.85, 2.55), radius=0.34,
                         tint=floor_pale, segments=10)
        _det.make_floor_stain("Wear_SundaySpot_Shavings", (1.05, 2.35), radius=0.16,
                         tint=shaving, segments=8)
        # The table edge at that seat, worn lighter by forearms; a
        # knife-nick strip just inside the rim.
        make_box("Wear_Table_Forearm", (0.62, 2.62, 0.788), (0.34, 0.10, 0.006), handworn)
        make_box("Wear_Table_Nicks", (0.55, 2.70, 0.787), (0.22, 0.05, 0.004),
                 (0.30, 0.21, 0.14, 1.0))
    with _shift(1.0, 2.0):   # the stove corner
        # THE KETTLE RING · "He put the kettle on" — the same spot on
        # the stove top since '79. A darker ring, then the iron's own
        # color inside it (ring stains: two calls).
        make_cyl("Wear_KettleRing", (2.18, 5.32, 1.125), 0.115, 0.004, scorch, segments=10)
        make_cyl("Wear_KettleRing_In", (2.18, 5.32, 1.126), 0.085, 0.004,
                 (0.24, 0.23, 0.22, 1.0), segments=10)
        # Ash fan on the floor in front of the stove door, and the
        # scorch where the flame-mark iron was always set down.
        _det.make_floor_stain("Wear_AshFan", (1.75, 5.15), radius=0.30, tint=ash, segments=9)
        _det.make_floor_stain("Wear_IronScorch", (1.95, 4.78), radius=0.07, tint=scorch, segments=6)
        # The marking iron itself, hanging by the stove — Olaf's mark
        # for the family, within reach of the fire that heats it.
        make_box("MarkIron_Hook", (2.72, ROOM_D - 0.13, 1.45), (0.04, 0.06, 0.06), COL_IRON)   # on the N wall face
        make_box("MarkIron_Shaft", (2.72, ROOM_D - 0.15, 1.18), (0.025, 0.025, 0.50), COL_IRON)
        make_box("MarkIron_Head", (2.72, ROOM_D - 0.15, 0.90), (0.06, 0.03, 0.06), COL_IRON_WM)
    # Door wear: the latch-hand patch and boot scuff at the base.
    make_box("Wear_Door_Hand", (0.30, 0.078, 1.04), (0.16, 0.008, 0.20), handworn)
    _det.make_scuff_band("Wear_Door_Boot", (0.0, 0.085), 0.80, axis='X',
                    height=0.12, band_z=0.08, tint=(0.28, 0.20, 0.14, 1.0))
    with _shift(-1.0, 2.0):   # the loft ladder
        # Ladder rungs worn pale at the grab line (the loft, decades).
        for s in (2, 3, 4):
            make_box("Wear_Rung_%d" % s, (-2.15, 2.5775, 0.305 + s * 0.36),   # (draft 16) the ladder is at y 4.52 now
                     (0.20, 0.045, 0.012), handworn)
    with _shift(0.25, 0.0):   # the desk shelf
        # The reader's shelf shadow: "on the shelf where it had been
        # since '46" — the shelf around it darkened, the rectangle
        # under it the shelf's young color.
        make_box("Wear_Shelf_Dust", (1.75, 0.16, 1.572), (1.06, 0.22, 0.004),
                 (0.48, 0.34, 0.20, 1.0))
        make_box("Wear_Shelf_ReaderShadow", (1.55, 0.16, 1.574), (0.26, 0.18, 0.004),
                 (0.58, 0.42, 0.26, 1.0))
    with _shift(-1.0, 2.0):   # the kitchen counter
        # Counter drip-line below the kettle's pour path.
        # on the counter's face (2026-09-23: 2.4 cm in front of it)
        _det.make_scuff_band("Wear_Counter_Drip", (-1.562, 4.60), 0.9, axis='Y',
                        height=0.10, band_z=0.55, tint=(0.26, 0.18, 0.11, 1.0))

    # ── TEM'S WEEKS ────────────────────────────────────────────
    # The chair beside the daybed and the short path to it — worn
    # FAINT and NARROW. Six weeks against forty-five years.
    # the kit chair (draft 5): back west, he faces the room (2026-09-07)
    with _shift(-1.0, 0.6):   # by the daybed
        make_chair("Vigil_Chair", -1.70, 1.9, yaw=-1.5708, wood=COL_WOOD, w=0.42)
    _det.make_traffic_wear("Wear_Stove_Path",
                      [(0.0, 1.0), (-1.6, 1.9), (-2.55, 2.5)],
                      width=0.30, tint=floor_new)
    with _shift(-1.0, 0.6):   # by the daybed
        _det.make_floor_stain("Wear_Stove_ChairSpot", (-1.70, 1.95), radius=0.20,
                         tint=floor_new, segments=8)
        # Her mug's ring on the daybed-side floor, one ring only —
        # weeks make one ring; decades make the kettle's.
        make_cyl("Wear_Chair_MugRing", (-2.02, 1.55, 0.008), 0.045, 0.003,
                 (0.32, 0.22, 0.14, 1.0), segments=8)


def build_through_windows_2026_08():
    """D5 · the cabin's windows open on the stand. South pair: the
    Sitka band and fern floor the road builder renders at scale,
    here as a near band a few meters out (trunks + dark canopy +
    fern line). North kitchen window: the crow is already on the
    sill; past it, the woodpile lean-to and one pale trunk — and
    the strip of creek the prose keeps hearing.
    """
    trunk = (0.36, 0.28, 0.22, 1.0)
    canopy = (0.11, 0.25, 0.13, 1.0)
    fern = (0.24, 0.36, 0.20, 1.0)
    # SOUTH · the stand past the turnaround (2026-10-08: it stood 5-8 m
    # out, where the turnaround and the porch went; tapered trunks under
    # tiered crowns now, the canopy box gone)
    for ti, (tx3, ty3, tr3, th3) in enumerate((
            (-3.9, -10.5, 0.30, 16.0), (2.2, -12.6, 0.38, 19.0),
            (2.8, -10.8, 0.28, 15.0), (5.6, -12.6, 0.34, 18.0))):
        _sitka("Thru_S_Sitka_%d" % ti, tx3, ty3, tr3, th3, trunk, canopy)
    for fi3, (fx3, fl3, fh3) in enumerate(((-4.6, 3.0, 0.55), (-7.6, 2.6, 0.70), (3.6, 3.0, 0.50), (6.8, 2.6, 0.62))):
        make_chamfer_box("Thru_S_FernLine_%d" % fi3, (fx3, -9.4 - 0.2 * fi3, YARD_Z + fh3 / 2.0),
                         (fl3, 1.3, fh3), fern, chamfer=0.12)
    with _shift(-1.0, 2.0):   # past the kitchen window
        # NORTH · woodpile lean-to, a pale trunk, the creek strip — on the
        # yard's ground (0.40 below the floor) and the roof on four posts
        make_box("Thru_N_Leanto_Roof", (-2.6, 8.0, 1.30), (2.2, 1.4, 0.10),
                 (0.40, 0.32, 0.24, 1.0))
        for pi4, (px4, py4) in enumerate(((-3.65, 7.35), (-1.55, 7.35), (-3.65, 8.65), (-1.55, 8.65))):
            make_box("Thru_N_Leanto_Post_%d" % pi4, (px4, py4, (YARD_Z + 1.25) / 2.0), (0.08, 0.08, 1.25 - YARD_Z),
                     (0.36, 0.28, 0.20, 1.0))
        for pi3, pz3 in enumerate((-0.26, 0.02, 0.30)):
            make_box("Thru_N_Woodrow_%d" % pi3, (-2.6, 8.0, pz3), (2.0, 1.1, 0.28),
                     (0.48, 0.38, 0.26, 1.0))
    with _shift(0.0, 2.0):   # past the N wall
        make_taper_cyl("Thru_N_PaleTrunk", (0.6, 9.5, YARD_Z + 3.0), 0.30, 0.16, 6.0,
                       (0.55, 0.50, 0.42, 1.0), segments=7)
        make_box("Thru_N_CreekStrip", (0.0, 11.5, YARD_Z + 0.02), (10.0, 1.2, 0.04),
                 (0.35, 0.42, 0.44, 0.9))


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Fifteen distinct cues fire on Tem's cabin — the vol7 heart —
    and most had nothing to aim at. Existing anchors: the desk
    (+notebook), Shelf_Player, Door_Latch (SYNONYMS doorknob ->
    latch). Built here, each at its prose station:

    TABLE (top 0.785; the two bowls + lantern already hold the
    south-centre):
    - THE HEXAGON laid out north ("six in the ring, the cedar face
      in the center, the AR I A piece beside").
    - THE THREE STICKS in waxed-paper sleeves, west ("one of the
      three sticks in the waxed-paper sleeves ... the middle of
      the three").
    - THE PACKAGE (the charred-wood parcel), south-west.
    - THE CUP (the heavy ceramic cup from the cheese-factory-town
      pottery), north-east.
    - THE DISC-CASE ("The disc-case was on the kitchen table"),
      east.
    - THE EGGS: the skillet with four yolks intact on the folded
      towel Tem uses as a trivet, north-west.
    - THE HAND (residue): a hand-worn patch at the west chair
      place, where her hand went on his.
    - THE FACE: the shallow relief inside Marit's bowl, flush on
      the rim disc ("visible only when Per tilted the bowl into
      the kerosene-lamp light").
    DAYBED:
    - THE CAP (Tem's warm fabric band) folded on the bolster.
    - THE HANDS (residue): two blanket creases where Tem's hand
      came up from under it to the back of Lena's neck.
    OUTSIDE, on a gravel turnaround north of the fern line:
    - THE TRUCK: Finn's grandfather's Toyota, seen from the west
      south window.
    - THE WAGON: the station wagon that came up the road at nine
      fifty-two, seen from the east south window.
    """
    cedar = (0.55, 0.38, 0.26, 1.0)
    cedar_dk = (0.44, 0.30, 0.20, 1.0)
    waxpaper = (0.88, 0.84, 0.72, 1.0)
    T = 0.785   # table top
    # (pass 401) the wood (_props/charred_wood), outside the shift: places given
    # shifted (+1.0 in y). The hexagon ch13 (cab_hex); ch4's three on the wax
    # paper; ch1's one piece on its cloth.
    make_hexagon(0.0, 4.40, T + 0.004, tag="cab_hex", aria=(0.155, -0.145))
    # (pass 599) ch4's three pieces lie out only between "Open the package" (n96-97) and
    # "He wrapped the three pieces back in the wax paper" (n108): view _package_open.
    make_charred_pieces("Charred_Wood3", "cabin_interior_day_package_open", -0.45, 3.30, T + 0.003,
                        ((0, 0.004, 0.04), (1, 0.0, 0.0), (2, 0.003, -0.05)))
    make_charred_pieces("Charred_Wood1", "cabin_interior_piece", -0.45, 3.245, T + 0.008, ((1, 0.0, 0.25),))
    with _shift(0.0, 1.0):   # the table and everything on it
        # (pass 401) THE TABLE BY CHAPTER. Every chapter's things stood here in
        # all ~30 cabin segments. Each now stands in the views (twins of
        # cabin_interior_day / cabin_interior) whose chapters put it here:
        # the sticks ch1's morning, ch10, ch11 (cab_sticks); the eggs ch1's
        # morning; the package ch4; the one piece ch1's night; the hexagon
        # ch13 (cab_hex); the disc-case ch21 on (cab_disc); the headset the
        # epilogue. The hexagon is _props/charred_wood's (below, outside the
        # shift). Gone: the package's twine (it is "wax-paper", ch4) and the
        # "hand patch" — her hand on his was at the daybed (ch11_stick).
        hx, hy = 0.0, 3.40
        make_box("Hexagon_Cloth__cab_hex", (hx, hy, T + 0.002), (0.40, 0.36, 0.004), (0.78, 0.74, 0.64, 1.0))
        # ── THE THREE STICKS · table west ──
        for si2, sy2 in enumerate((2.75, 2.90, 3.05)):
            make_box(f"Stick_Sleeve_{si2}__cab_sticks", (-0.50, sy2, T + 0.010), (0.26, 0.09, 0.020), waxpaper)
            make_box(f"Stick_Label_{si2}__cab_sticks", (-0.50, sy2, T + 0.021), (0.10, 0.05, 0.002), (0.96, 0.95, 0.92, 1.0))
        # ── THE PACKAGE · table south-west: ch4, opened on the three pieces
        # ("He wrapped the three pieces back in the wax paper") ──
        # (pass 599) THREE STATES. The open paper with the three pieces on it lay here from
        # the chapter's first line — through "a wax-paper package in his right hand" (n6),
        # "He set the package on the table beside the lamp" (n12) and two looks at it
        # (n19, n77) — eighty lines before "Open the package" (n96). Now:
        #   cabin_interior_day_package        the package, WRAPPED (n0-96)
        #   cabin_interior_day_package_open   the paper open, the three pieces (n97-107)
        #   cabin_interior_day_package_away   nothing: "He put the package in his coat
        #                                     pocket on the peg by the door rather than
        #                                     back on the table" (n108 on)
        make_box("Charred_Package__cabin_interior_day_package_open", (-0.45, 2.35, T + 0.0015), (0.30, 0.26, 0.003), waxpaper)
        WR = "__cabin_interior_day_package"
        make_chamfer_box("Charred_Package_Wrapped" + WR, (-0.45, 2.35, T + 0.020), (0.150, 0.105, 0.040), waxpaper, chamfer=0.010)
        make_box("Charred_Package_Wrapped_Fold" + WR, (-0.45, 2.35, T + 0.0405), (0.150, 0.016, 0.001), (0.78, 0.74, 0.62, 1.0))
        for sgn in (-1, 1):
            make_box(f"Charred_Package_Wrapped_Tuck_{sgn:+d}" + WR, (-0.45 + sgn * 0.0755, 2.35, T + 0.018), (0.001, 0.070, 0.024), (0.80, 0.76, 0.64, 1.0))
        # ── THE ONE PIECE · ch1's night, on "the small folded cloth" ──
        make_box("Charred_Wood_Cloth__cabin_interior_piece", (-0.45, 2.35, T + 0.004), (0.22, 0.18, 0.008), (0.78, 0.74, 0.64, 1.0))
        # ── THE COFFEE · table north-east (pass 454). The cup was a bare
        # ten-sided cylinder: thirteen "insert coffee" lines framed a tube
        # nobody would name. Now a stoneware mug with a handle and coffee
        # in it, and in the chapters that serve coffee at this table the
        # pot Tem pours from, on "the cabin's folded towel" (ch11), with
        # a mug for each person the text seats: one (ch4, alone), two
        # (ch1's breakfast), four (ch11, ch19, ch20). The text names the
        # kettle (copper, on the stove) and the cone, not the pot: a plain
        # enamel one.
        stone = (0.80, 0.76, 0.68, 1.0)
        def _mug(name, mx, my, hdx, hdy):
            make_lathe(name, (mx, my, T),
                       [(0.036, 0.0), (0.041, 0.006), (0.043, 0.085), (0.045, 0.095), (0.039, 0.095), (0.0, 0.090)],
                       stone, segments=14)
            cn = name.split("__")
            make_cyl("__".join([cn[0] + "_Coffee"] + cn[1:]), (mx, my, T + 0.084), 0.037, 0.004, (0.20, 0.12, 0.07, 1.0), segments=14)
            make_tube("__".join([cn[0] + "_Handle"] + cn[1:]),
                      [(mx + hdx * 0.040, my + hdy * 0.040, T + 0.078), (mx + hdx * 0.092, my + hdy * 0.092, T + 0.078),
                       (mx + hdx * 0.092, my + hdy * 0.092, T + 0.024), (mx + hdx * 0.040, my + hdy * 0.040, T + 0.024)],
                      0.009, stone, segments=6)
        _mug("Ceramic_Cup", 0.58, 3.30, 0.80, -0.60)
        _mug("Coffee_Cup_B__cab_cup2", -0.10, 3.58, -0.70, 0.71)
        _mug("Coffee_Cup_C__cab_cup4", -0.60, 2.60, -0.90, -0.44)
        _mug("Coffee_Cup_D__cab_cup4", 0.58, 2.42, 0.94, -0.34)
        px, py = 0.54, 2.92   # the table is ROUND (r 0.85): at the north edge the towel hung off it
        towel = (0.86, 0.82, 0.72, 1.0)
        make_box("Coffee_Towel__cab_coffee", (px, py, T + 0.006), (0.30, 0.22, 0.012), towel)
        make_box("Coffee_Towel_Fold__cab_coffee", (px + 0.005, py - 0.004, T + 0.016), (0.28, 0.20, 0.008), (0.82, 0.78, 0.68, 1.0))
        for ti, tdx in enumerate((-0.11, -0.085, 0.10)):
            make_box(f"Coffee_Towel_Stripe_{ti}__cab_coffee", (px + 0.005 + tdx, py - 0.004, T + 0.0205), (0.012, 0.20, 0.001), (0.60, 0.20, 0.16, 1.0))
        enamel = (0.90, 0.88, 0.82, 1.0)
        rim_c = (0.14, 0.20, 0.36, 1.0)
        pz = T + 0.020
        make_lathe("Coffee_Pot_Body__cab_coffee", (px, py, pz),
                   [(0.070, 0.0), (0.076, 0.008), (0.072, 0.060), (0.060, 0.150), (0.056, 0.185), (0.0, 0.185)],
                   enamel, segments=16)
        make_cyl("Coffee_Pot_Rim__cab_coffee", (px, py, pz + 0.187), 0.059, 0.008, rim_c, segments=16)
        make_lathe("Coffee_Pot_Lid__cab_coffee", (px, py, pz + 0.191),
                   [(0.054, 0.0), (0.050, 0.012), (0.030, 0.026), (0.0, 0.030)], enamel, segments=16)
        make_cyl("Coffee_Pot_Knob__cab_coffee", (px, py, pz + 0.230), 0.012, 0.020, rim_c, segments=8)
        make_cyl("Coffee_Pot_Foot__cab_coffee", (px, py, pz + 0.004), 0.077, 0.008, rim_c, segments=16)
        # the spout, west; the handle, east (her right hand)
        make_tube("Coffee_Pot_Spout__cab_coffee",
                  [(px - 0.060, py, pz + 0.075), (px - 0.095, py, pz + 0.110), (px - 0.112, py, pz + 0.165), (px - 0.128, py, pz + 0.182)],
                  0.013, enamel, segments=6)
        make_tube("Coffee_Pot_Handle__cab_coffee",
                  [(px + 0.058, py, pz + 0.165), (px + 0.108, py, pz + 0.160), (px + 0.116, py, pz + 0.085), (px + 0.070, py, pz + 0.050)],
                  0.009, rim_c, segments=5)
        # ── THE DISC-CASE · table east ──
        make_box("Disc_Case__cab_disc", (0.72, 2.90, T + 0.0075), (0.14, 0.125, 0.015), (0.18, 0.18, 0.20, 1.0))
        make_box("Disc_Case_Label__cab_disc", (0.72, 2.90, T + 0.0158), (0.10, 0.06, 0.001), (0.82, 0.80, 0.74, 1.0))
        # ── THE HEADSET · beside the disc-case (vol7 epilogue, The Submission:
        # "Tem took off the headset. She set it on the kitchen table beside
        # the disc-case.") Visor down, strap arms back, the lens plate dark.
        make_box("Headset_Visor__cabin_interior_day_headset", (0.50, 3.05, T + 0.045), (0.18, 0.10, 0.09), (0.16, 0.16, 0.18, 1.0))
        make_box("Headset_Front_Plate__cabin_interior_day_headset", (0.50, 2.999, T + 0.045), (0.16, 0.002, 0.07), (0.08, 0.09, 0.11, 1.0))
        make_box("Headset_Foam__cabin_interior_day_headset", (0.50, 3.1005, T + 0.045), (0.17, 0.001, 0.08), (0.30, 0.28, 0.26, 1.0))
        for sgn, nm in ((1, "R"), (-1, "L")):
            make_box(f"Headset_Strap_{nm}__cabin_interior_day_headset", (0.50 + sgn * 0.0975, 3.17, T + 0.045), (0.015, 0.14, 0.03), (0.20, 0.20, 0.22, 1.0))
        make_box("Headset_Strap_Back__cabin_interior_day_headset", (0.50, 3.2475, T + 0.045), (0.21, 0.015, 0.03), (0.20, 0.20, 0.22, 1.0))
        make_box("Headset_Cable__cabin_interior_day_headset", (0.50, 3.34, T + 0.003), (0.008, 0.17, 0.006), (0.12, 0.12, 0.13, 1.0))
        # (pass 474) "The headset's small green LED at the temple lit up"
        # (epilogue_morning n19): the light at the right temple, where the
        # strap meets the visor
        make_box("Headset_LED__cabin_interior_day_headset", (0.50 + 0.1055, 3.112, T + 0.052), (0.004, 0.014, 0.012), (0.36, 1.0, 0.46, 1.0))
        # ── THE EGGS · skillet on the folded towel, table north-west ──
        make_box("Trivet_Towel__cabin_interior_day_breakfast", (-0.45, 3.40, T + 0.004), (0.30, 0.30, 0.008), (0.70, 0.62, 0.50, 1.0))
        make_cyl("Egg_Skillet__cabin_interior_day_breakfast", (-0.45, 3.40, T + 0.0255), 0.140, 0.035, (0.16, 0.16, 0.17, 1.0), segments=12)
        make_box("Egg_Skillet_Handle__cabin_interior_day_breakfast", (-0.67, 3.40, T + 0.028), (0.16, 0.03, 0.012), (0.14, 0.14, 0.15, 1.0))
        for ei, (ex2, ey2) in enumerate(((-0.50, 3.35), (-0.40, 3.35), (-0.50, 3.45), (-0.40, 3.45))):
            make_cyl(f"Egg_White_{ei}__cabin_interior_day_breakfast", (ex2, ey2, T + 0.049), 0.030, 0.012, (0.96, 0.94, 0.90, 1.0), segments=8)
            make_cyl(f"Egg_Yolk_{ei}__cabin_interior_day_breakfast", (ex2, ey2, T + 0.058), 0.013, 0.006, (0.94, 0.72, 0.20, 1.0), segments=8)
        # (pass 500) ch1 Morning n142-144: "Tem brought three plates." / "She had
        # toasted four slices on the wood stove in the small wire rack." / "The
        # butter was in a small pottery dish that had been the cabin's butter
        # dish for twenty years." The skillet stood alone: the toast on its
        # plate (two stacks of two), the three plates at three places, the
        # butter on its pottery dish
        BK = "__cabin_interior_day_breakfast"
        cream = (0.92, 0.89, 0.82, 1.0)
        toast = (0.78, 0.56, 0.28, 1.0)
        make_cyl("Toast_Plate" + BK, (0.15, 3.25, T + 0.006), 0.11, 0.012, cream, segments=14)
        for k, (dx, dy) in enumerate(((-0.045, 0.0), (0.045, 0.0))):
            for lv in range(2):
                make_box(f"Toast_Slice_{k}_{lv}" + BK, (0.15 + dx, 3.25 + dy + lv * 0.008, T + 0.018 + lv * 0.012), (0.085, 0.095, 0.012), toast)
                make_box(f"Toast_Slice_{k}_{lv}_Crust" + BK, (0.15 + dx, 3.25 + dy + lv * 0.008 + 0.0475, T + 0.018 + lv * 0.012), (0.085, 0.004, 0.012), (0.52, 0.34, 0.16, 1.0))
        for k, (px2, py2) in enumerate(((0.02, 2.30), (0.30, 2.60), (-0.25, 2.50))):
            make_cyl(f"Breakfast_Plate_{k}" + BK, (px2, py2, T + 0.006), 0.12, 0.012, cream, segments=14)
            make_cyl(f"Breakfast_Plate_{k}_Well" + BK, (px2, py2, T + 0.0125), 0.08, 0.001, (0.88, 0.85, 0.78, 1.0), segments=14)
        make_lathe("Butter_Dish" + BK, (0.25, 3.50, T), [(0.05, 0.0), (0.06, 0.012), (0.062, 0.022), (0.0, 0.016)],
                   (0.40, 0.50, 0.46, 1.0), segments=14)
        make_box("Butter_Dish_Butter" + BK, (0.25, 3.50, T + 0.030), (0.06, 0.035, 0.028), (0.96, 0.88, 0.54, 1.0))
        # one object per group (perf_gate: the cabin is lamp-crowded, so its
        # small parts are not merged at load — the breakfast's 25 parts cost
        # ~200 draw calls; the eggs' ten parts go with them)
        from _props.geometry import join_prefix
        for pfx in ("Toast", "Breakfast", "Butter", "Egg"):
            join_prefix(pfx)
        # ── THE FACE · relief inside Marit's bowl, flush on the rim disc ──
        make_cyl("Bowl_Face_Inlay__cab_marit", (0.0, 3.06, 0.9155), 0.040, 0.003, (0.60, 0.44, 0.30, 1.0), segments=10)
    with _shift(-1.0, 0.6):   # the daybed
        # ── THE CAP · folded on the daybed bolster (top 0.73) ──
        make_box("Fabric_Cap", (-2.78, 1.55, 0.7425), (0.14, 0.18, 0.025), (0.62, 0.30, 0.28, 1.0))
        # ── THE HANDS · blanket creases (blanket top 0.575) ──
        make_box("Hands_Blanket_Crease_A", (-2.25, 1.35, 0.581), (0.16, 0.05, 0.012), (0.50, 0.36, 0.27, 1.0))
        make_box("Hands_Blanket_Crease_B", (-2.20, 1.22, 0.580), (0.05, 0.13, 0.010), (0.48, 0.34, 0.26, 1.0))
    # ── OUTSIDE · "the small gravel turnaround in front of the cabin's
    # porch" (2026-10-08: it moved south of the new porch, onto the yard's
    # ground 0.40 below the cabin floor; the two vehicles are the kit's
    # cars, parked nose-in to the porch either side of the steps — they
    # were four boxes each, standing where the porch now is)
    from _props.vehicles import make_car
    make_cyl("Gravel_Turnaround", (0.2, -5.9, YARD_Z + 0.006), 3.6, 0.012, GRAVEL, segments=36)   # round, and a tone off the dirt (a pale slab on the 10-08 sheet)
    make_cyl("Gravel_Turnaround_Shop", (-5.6, -6.0, YARD_Z + 0.004), 2.4, 0.008, GRAVEL, segments=28)   # where the truck pulls in, in front of the shop
    # the road out (draft 5): the gravel track leaves the turnaround to the
    # south and goes into the trees through a cut in the bank — the way
    # the wagon came up "at nine fifty-two"; two darker wheel tracks on it
    road = [(-1.3, -8.9), (1.5, -8.9), (-1.0, -18.0), (-4.4, -18.0)]
    _prism_ccw_z("Gravel_Road", road, YARD_Z + 0.004, 0.008, GRAVEL)
    for wi, off in enumerate((0.75, 2.05)):
        trk = [(-1.3 + off - 0.16, -9.0), (-1.3 + off + 0.16, -9.0), (-4.4 + off * 1.2 + 0.16, -17.9), (-4.4 + off * 1.2 - 0.16, -17.9)]
        _prism_ccw_z(f"Gravel_Road_Track_{wi}", trk, YARD_Z + 0.0085, 0.001, (0.29, 0.27, 0.22, 1.0))
    # (pass 429) glass with alpha: the engine's GlassPass makes it see-through
    make_car("Toyota_Truck", -6.6, -6.2, 4.8, (0.44, 0.48, 0.42, 1.0), pickup=True, along="Y", z0=YARD_Z,
             glass_col=(0.72, 0.78, 0.82, 0.18), open_cab=True)   # (pass 431) an open cab: the crow stands on its dash
    # (pass 476) a WAGON body ("a small Toyota wagon that had been her
    # grandfather's"): it was a sedan with a trunk
    make_car("Station_Wagon", 3.7, -5.9, 5.0, (0.48, 0.36, 0.26, 1.0), along="Y", z0=YARD_Z, wagon=True)
    # the wagon's roof rack across its roof rails (the roof at z0 + 1.48, the rails to 1.51, 1.44 apart)
    make_box("Station_Wagon_Rack", (3.7, -6.2, YARD_Z + 1.53), (1.50, 1.40, 0.04), (0.30, 0.30, 0.32, 1.0))


def build_kerosene_infra_2026_09():
    """D3 for a room with no wires (draft 5): what an off-grid cabin
    is plugged into. The kerosene can and its funnel inside the door
    on the west side, where a can gets set down; a spare lamp chimney
    on the counter's end; the lamp's wick-trimmer scissors on the
    side table. Positions clear of the door swing (x ±0.5) and the
    daybed (x < -1.96)."""
    tin = (0.56, 0.20, 0.16, 1.0)
    tin_dk = (0.40, 0.14, 0.12, 1.0)
    # The kerosene can: a square-shouldered can with a screw cap and
    # a wire-and-wood handle
    make_chamfer_box("Kerosene_Can", (-1.15, 0.40, 0.14), (0.24, 0.16, 0.28), tin, chamfer=0.015)
    make_lathe("Kerosene_Can_Neck", (-1.22, 0.40, 0.28), [(0.03, 0.0), (0.03, 0.03), (0.035, 0.035), (0.035, 0.05), (0.0, 0.05)], tin_dk, segments=8)
    make_tube("Kerosene_Can_Handle", [(-1.06, 0.34, 0.28), (-1.06, 0.34, 0.36), (-1.06, 0.46, 0.36), (-1.06, 0.46, 0.28)],
              0.006, COL_IRON, segments=5)
    make_cyl("Kerosene_Can_Grip", (-1.06, 0.40, 0.36), 0.012, 0.08, COL_WOOD_DK, axis='Y', segments=6)
    # The funnel, upside down on the can's shoulder
    make_lathe("Kerosene_Funnel", (-1.10, 0.44, 0.28), [(0.012, 0.0), (0.012, 0.03), (0.06, 0.09), (0.062, 0.095), (0.0, 0.095)], (0.70, 0.70, 0.68, 1.0), segments=10)
    with _shift(-1.0, 2.0):   # the counter
        # A spare chimney at the counter's south end, in its paper
        make_lathe("Spare_Chimney", (-1.90, 3.55, 0.97), [(0.035, 0.0), (0.05, 0.03), (0.045, 0.10), (0.03, 0.17), (0.028, 0.19)],
                   (0.92, 0.90, 0.84, 0.9), segments=10)
    with _shift(1.0, 2.0):   # the stove's side table
        # Wick-trimmer scissors on the stove side table, beside the tin
        make_box("Wick_Scissors_A", (1.52, 4.86, 0.562), (0.12, 0.012, 0.004), COL_IRON)
        make_rot_box("Wick_Scissors_B", (1.52, 4.86, 0.566), (0.12, 0.012, 0.004), COL_IRON, yaw=0.35)



def build_door_infill_front_door_2026_09():
    """Front_Door was narrower than its wall opening (the user, 2026-09-24:
    "doorways ... misaligned"): close the gap to the door and its frame."""
    make_wall("Wall_Fill_Front_Door_W", (-0.738, 0.000, 0), length=0.525, height=2.500, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_Fill_Front_Door_E", (0.738, 0.000, 0), length=0.525, height=2.500, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)

def _prism_ccw_z(name, poly, z, h, col):
    """A flat footprint (any quad on the ground) at centre height z, h thick."""
    _prism_ccw(name, (0.0, 0.0, z), poly, h, col, axis="Z")


def _prism_ccw(name, center, poly, length, col, axis="X"):
    """make_prism wants the polygon counter-clockwise; take it either way."""
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly)))
    make_prism(name, center, poly if area > 0 else list(reversed(poly)), length, col, axis=axis)


def build_exterior_2026_10():
    """THE OUTSIDE OF THE CABIN (2026-10-08). Twelve vol 7 chapters are
    set on the cabin's porch and they were shot on the Millers' TEXAS
    back porch — a different house in a different state — because the
    cabin had no outside: a box of walls with a flat lid, on nothing,
    the vehicles parked against the front wall. To build a porch the
    cabin needs the rest of a building first:

    - a gable ROOF on the walls (ridge E-W over the room's middle, the
      eaves overhanging 0.45 m), the gable ends filled;
    - the FOUNDATION: the floor stands 0.40 m over the yard (a cabin
      in a rain forest is never on the dirt), a stone course round it;
    - board SIDING lines on the outside faces, broken at the openings;
    - the STOVEPIPE outside, out of the north wall and up past the eave;
    - the YARD: ground to the forest, Sitkas round the clearing and a
      dark band past them where the set ends.
    """
    ground = (0.31, 0.28, 0.21, 1.0)
    stone = (0.42, 0.41, 0.38, 1.0)
    shake = (0.30, 0.25, 0.21, 1.0)
    seam = (0.40, 0.29, 0.19, 1.0)
    make_box("Yard_Ground", (0.0, -1.0, YARD_Z - 0.02), (32.0, 38.0, 0.04), ground)
    # foundation: a stone course under the walls, floor to ground
    fz, fh = YARD_Z / 2.0, -YARD_Z
    make_box("Foundation_S", (0.0, 0.0, fz), (ROOM_W + 0.2, 0.20, fh), stone)
    make_box("Foundation_N", (0.0, ROOM_D, fz), (ROOM_W + 0.2, 0.20, fh), stone)
    for e, nm in ((-1, "W"), (1, "E")):
        make_box(f"Foundation_{nm}", (e * ROOM_W / 2.0, ROOM_D / 2.0, fz), (0.20, ROOM_D - 0.2, fh), stone)
    # the roof: two slabs from eave to ridge, the gable ends under them
    pitch = 0.80   # (2026-10-08, the user: "the cabin looks too small on the outside") a loft's roof — 0.95 on the 6 m house; 0.80 over 8 m keeps the ridge ~6.8 m (2026-10-09)
    under_s = lambda y: CEIL + pitch * (y + 0.20)              # on the side walls' outer corners (y -0.20 / 6.20)
    ridge_y = ROOM_D / 2.0
    ridge_z = under_s(ridge_y)
    eave = 0.45
    th = 0.18
    # each slab in two: the eave past the wall's outside face, the main
    # plane from that face up (the recorder reads a prism as its bounding
    # box — one piece would read as a roof sunk into every wall top)
    def slab(name, ya, yb, under):
        _prism_ccw(name, (0.0, 0.0, 0.0),
                   [(ya, under(ya)), (yb, under(yb)), (yb, under(yb) + th), (ya, under(ya) + th)], ROOM_W + 1.2, shake)
    under_n = lambda y: ridge_z - pitch * (y - ridge_y)
    slab("Roof_S_Eave", -0.20 - eave, -0.20, under_s)
    # (draft 14) the S slab in four pieces round the SKYLIGHT over the table
    # (x -0.9..0.9, y 1.6..2.8): the sun's shaft falls through it onto the floor
    SK_X0, SK_X1, SK_Y0, SK_Y1 = -0.9, 0.9, 1.6, 2.8
    slab("Roof_S", -0.20, SK_Y0, under_s)
    slab("Roof_S_Hi", SK_Y1, ridge_y, under_s)
    def slab_x(name, ya, yb, under, x0, x1):
        _prism_ccw(name, ((x0 + x1) / 2.0, 0.0, 0.0),
                   [(ya, under(ya)), (yb, under(yb)), (yb, under(yb) + th), (ya, under(ya) + th)], x1 - x0, shake)
    slab_x("Roof_S_Mid_W", SK_Y0, SK_Y1, under_s, -(ROOM_W + 1.2) / 2.0, SK_X0)
    slab_x("Roof_S_Mid_E", SK_Y0, SK_Y1, under_s, SK_X1, (ROOM_W + 1.2) / 2.0)
    # the skylight's curb and its glass, sloped with the roof
    sk_zc = under_s((SK_Y0 + SK_Y1) / 2.0) + th / 2.0
    for e, nm in ((-1, "W"), (1, "E")):
        _prism_ccw(f"Roof_Skylight_Curb_{nm}", (e * (0.9 + 0.04), 0.0, 0.0),
                   [(SK_Y0, under_s(SK_Y0) - 0.02), (SK_Y1, under_s(SK_Y1) - 0.02), (SK_Y1, under_s(SK_Y1) + th + 0.10), (SK_Y0, under_s(SK_Y0) + th + 0.10)],
                   0.08, (0.30, 0.26, 0.22, 1.0))
    for nm, yy in (("S", SK_Y0 - 0.04), ("N", SK_Y1 + 0.04)):
        _prism_ccw(f"Roof_Skylight_Curb_{nm}", (0.0, 0.0, 0.0),
                   [(yy - 0.04, under_s(yy) - 0.02), (yy + 0.04, under_s(yy) - 0.02), (yy + 0.04, under_s(yy) + th + 0.10), (yy - 0.04, under_s(yy) + th + 0.10)],
                   1.88, (0.30, 0.26, 0.22, 1.0))
    _prism_ccw("Roof_Skylight_Glass", (0.0, 0.0, 0.0),
               [(SK_Y0, under_s(SK_Y0) + th + 0.06), (SK_Y1, under_s(SK_Y1) + th + 0.06), (SK_Y1, under_s(SK_Y1) + th + 0.08), (SK_Y0, under_s(SK_Y0) + th + 0.08)],
               1.80, (0.42, 0.52, 0.55, 0.45))
    slab("Roof_N", ridge_y, ROOM_D + 0.20, under_n)
    slab("Roof_N_Eave", ROOM_D + 0.20, ROOM_D + 0.20 + eave, under_n)
    # the frieze boards close the slit between the wall tops and the roof
    for e, nm in ((-1, "S"), (1, "N")):
        make_box(f"Roof_Frieze_{nm}", (0.0, ROOM_D / 2.0 + e * (ROOM_D / 2.0 + 0.103), CEIL - 0.05), (ROOM_W - 0.2, 0.006, 0.10), shake)
    make_box("Roof_Ridge", (0.0, ridge_y, ridge_z + th + 0.03), (ROOM_W + 1.2, 0.26, 0.06), (0.24, 0.20, 0.17, 1.0))
    # (draft 10) each gable carries a WINDOW under the ridge (y 3.40..4.60,
    # z 4.30..5.20): the triangle is four pieces round the opening, every
    # edge on the roof line (y_lo/y_hi at a height z)
    gw_y0, gw_y1, gw_z0, gw_z1 = 3.40, 4.60, 4.30, 5.20
    y_lo = lambda z: (z - CEIL) / pitch - 0.20
    y_hi = lambda z: ROOM_D + 0.20 - (z - CEIL) / pitch
    for e, nm in ((-1, "W"), (1, "E")):
        _prism_ccw(f"Gable_{nm}", (e * ROOM_W / 2.0, 0.0, 0.0),
                   [(-0.20, CEIL), (ROOM_D + 0.20, CEIL), (y_hi(gw_z0), gw_z0), (y_lo(gw_z0), gw_z0)], 0.20, PAL_WALL["wall"])
        _prism_ccw(f"Gable_{nm}_S", (e * ROOM_W / 2.0, 0.0, 0.0),
                   [(y_lo(gw_z0), gw_z0), (gw_y0, gw_z0), (gw_y0, gw_z1), (y_lo(gw_z1), gw_z1)], 0.20, PAL_WALL["wall"])
        _prism_ccw(f"Gable_{nm}_N", (e * ROOM_W / 2.0, 0.0, 0.0),
                   [(gw_y1, gw_z0), (y_hi(gw_z0), gw_z0), (y_hi(gw_z1), gw_z1), (gw_y1, gw_z1)], 0.20, PAL_WALL["wall"])
        _prism_ccw(f"Gable_{nm}_Peak", (e * ROOM_W / 2.0, 0.0, 0.0),
                   [(y_lo(gw_z1), gw_z1), (y_hi(gw_z1), gw_z1), (ridge_y, ridge_z - 0.02)], 0.20, PAL_WALL["wall"])
        # the gable's vent, under the ridge
        make_box(f"Gable_{nm}_Vent", (e * (ROOM_W / 2.0 + 0.105), ridge_y, ridge_z - 0.55), (0.01, 0.40, 0.30), (0.20, 0.15, 0.11, 1.0))
    # siding: the board lines on the outside faces, broken at the openings
    def rows(lo, hi, holes):
        """[lo, hi] minus the hole spans → the board runs."""
        runs, cur = [], lo
        for a, b in sorted(holes):
            if a > cur:
                runs.append((cur, a))
            cur = max(cur, b)
        if cur < hi:
            runs.append((cur, hi))
        return runs
    s_holes = [((-2.85, -1.15), (0.95, 1.95)), ((1.775, 2.725), (0.975, 1.925)), ((-0.50, 0.50), (0.0, 2.10))]
    e_holes = [((0.72, 2.18), (1.24, 2.26)), ((5.58, 6.82), (1.13, 2.07))]
    w_holes = [((6.60, 7.60), (1.05, 2.05))]   # (draft 10) the west window north of the shop
    for k in range(1, 15):
        z = k * 0.225
        if z > CEIL - 0.30:
            break
        for ri, (a, b) in enumerate(rows(-(ROOM_W / 2.0 - 0.1), ROOM_W / 2.0 - 0.1, [h[0] for h in s_holes if h[1][0] - 0.01 < z < h[1][1] + 0.01])):
            if b - a > 0.05:
                make_box(f"Siding_S_{k}_{ri}", ((a + b) / 2.0, -0.103, z), (b - a, 0.006, 0.012), seam)
        for ri, (a, b) in enumerate(rows(-0.20, ROOM_D - 0.10, [h[0] for h in e_holes if h[1][0] - 0.01 < z < h[1][1] + 0.01])):
            if b - a > 0.05:
                make_box(f"Siding_E_{k}_{ri}", (ROOM_W / 2.0 + 0.103, (a + b) / 2.0, z), (0.006, b - a, 0.012), seam)
        for ri, (a, b) in enumerate(rows(-0.20, ROOM_D - 0.10, [h[0] for h in w_holes if h[1][0] - 0.01 < z < h[1][1] + 0.01])):
            if b - a > 0.05:
                make_box(f"Siding_W_{k}_{ri}", (-ROOM_W / 2.0 - 0.103, (a + b) / 2.0, z), (0.006, b - a, 0.012), seam)
    # the stovepipe outside: out of the thimble, past the eave, up over the roof
    sx, pz = 3.3, 2.48   # the stove moved +1 with its corner (2026-10-09)
    py = ROOM_D + 0.20 + eave + 0.20
    make_tube("Stove_Pipe_Out", [(sx, ROOM_D + 0.10, pz), (sx, py - 0.12, pz), (sx, py, pz + 0.12)], 0.09, COL_IRON_WM, segments=10)
    make_cyl("Stove_Pipe_Out_Rise", (sx, py, (pz + 0.12 + ridge_z + 0.9) / 2.0), 0.09, ridge_z + 0.9 - pz - 0.12, COL_IRON_WM, segments=10)
    make_lathe("Stove_Pipe_Out_Cap", (sx, py, ridge_z + 0.9),
               [(0.10, 0.0), (0.10, 0.06), (0.0, 0.06), (0.0, 0.10), (0.20, 0.10), (0.0, 0.20)], COL_IRON, segments=10)
    # the clearing's edge: Sitkas round the cabin, a dark band past them
    trunk = (0.36, 0.28, 0.22, 1.0)
    crown = (0.11, 0.25, 0.13, 1.0)   # greener: under the porch sun the old tone lit tan (2026-10-08)
    for ti, (tx, ty, tr, tht) in enumerate((
            (-9.0, -3.6, 0.32, 17.0), (-10.0, 1.8, 0.36, 19.0), (-9.2, 7.0, 0.30, 16.0),
            (8.4, -0.6, 0.30, 16.0), (7.2, 3.6, 0.38, 20.0), (6.4, 7.4, 0.32, 17.0),
            (3.6, 13.0, 0.34, 18.0), (-5.6, 13.4, 0.30, 16.0))):
        _sitka(f"Yard_Sitka_{ti}", tx, ty, tr, tht, trunk, crown)
    # the clearing's EDGE RISES (2026-10-08, the user: "Why are the vehicles
    # on a big block that sits above the bottom of the cabin"): the yard was
    # one flat plane to the forest band, so its far edge met the dark band
    # at eye level — the whole clearing read as a plinth with the cabin sunk
    # in it. The ground climbs 1.8 m into the trees now, in a ring of berms
    # outside everything that stands in the clearing, and the band stands
    # on the berms' crest.
    import math as _mm
    duff = (0.24, 0.24, 0.17, 1.0)
    rise = 1.8
    def berm(name, x0, y0, cols, rows, t_of):
        cell = 0.9
        hs = []
        for r in range(rows):
            row = []
            for c in range(cols):
                x, y = x0 + c * cell, y0 + r * cell
                t = max(0.0, min(1.0, t_of(x, y)))
                wob = 0.14 * _mm.sin(1.7 * x + 0.9 * y) * _mm.sin(0.8 * x - 1.3 * y) * 4.0 * t * (1.0 - t)
                row.append(rise * (t * t * (3.0 - 2.0 * t)) + wob)
            hs.append(row)
        make_heightfield(name, (x0, y0, YARD_Z), cell, hs, duff, skirt=0.3)
    berm("Forest_Berm_E", 11.5, -18.5, 6, 42, lambda x, y: (x - 11.5) / 3.5)
    berm("Forest_Berm_W", -16.0, -18.5, 6, 42, lambda x, y: (-11.5 - x) / 3.5)
    berm("Forest_Berm_N", -11.7, 14.6, 27, 5, lambda x, y: (y - 14.6) / 2.5)
    # the S berm parts where the road leaves the clearing (draft 5): a cut
    # through the bank, x -4.5 .. 0.9
    berm("Forest_Berm_S", -11.7, -18.5, 9, 6, lambda x, y: (-14.0 - y) / 3.5)
    berm("Forest_Berm_SE", 0.9, -18.5, 13, 6, lambda x, y: (-14.0 - y) / 3.5)
    # the berms' foot: sword fern and salal where the yard meets the slope
    # (draft 4: the clearing's edge was a clean line where dirt met duff)
    from _props.trees import make_fern
    fern_c, salal_c = (0.22, 0.36, 0.22, 1.0), (0.14, 0.24, 0.15, 1.0)
    trunks = [(-9.0, -3.6), (-10.0, 1.8), (-9.2, 7.0), (8.4, -0.6), (7.2, 3.6), (6.4, 7.4), (3.6, 13.0), (-5.6, 13.4)]
    foot = []
    for i in range(17):
        y = -13.0 + i * 1.6
        foot += [("E", 10.95 + 0.25 * ((i * 7) % 3), y), ("W", -10.95 - 0.25 * ((i * 5) % 3), y)]
    for i in range(14):
        x = -10.2 + i * 1.6
        foot += [("N", x, 13.95 + 0.2 * ((i * 3) % 3))]
        if not -3.8 < x < 0.9:      # the road
            foot += [("S", x, -13.45 - 0.2 * ((i * 7) % 3))]
    k = 0
    for side, fx, fy in foot:
        if any((fx - tx) ** 2 + (fy - ty) ** 2 < 1.4 ** 2 for tx, ty in trunks) or (side == "N" and abs(fy - 13.5) < 0.9 and -5.0 < fx < 5.0):
            continue
        if k % 3 == 2:
            make_blob(f"Edge_Salal_{side}_{k}", (fx, fy, YARD_Z + 0.22), 0.42, salal_c, noise=0.25, seed=k, squash=0.6)
        else:
            make_fern(f"Edge_Fern_{side}_{k}", fx, fy, h=0.62 + 0.08 * (k % 3), fronds=6, col=fern_c, z0=YARD_Z)
        k += 1
    band = (0.10, 0.15, 0.11, 1.0)
    bz, bh = YARD_Z + rise, 14.0 - rise
    make_box("Forest_Band_S", (0.0, -18.0, bz + bh / 2.0), (32.0, 1.0, bh), band)
    make_box("Forest_Band_N", (0.0, 17.6, bz + bh / 2.0), (32.0, 1.0, bh), band)
    for e, nm in ((-1, "W"), (1, "E")):
        make_box(f"Forest_Band_{nm}", (e * 15.5, 0.25, bz + bh / 2.0), (1.0, 35.5, bh), band)


def build_shop_wing_2026_10():
    """OLAF'S SHOP · the west wing (2026-10-08, the user: "The cabin looks
    too small on the outside"). A 6 m box under a shallow roof read as a
    garden shed from the turnaround — for a house that seats seven, sleeps
    a loft and keeps an east room. The roof went steep (the loft's), and
    the cabin grew the wing a man who carved "a little of it every Sunday
    afternoon" for forty-five years would have built onto it: his carving
    shop, 4 m by 5.7 m against the west wall (which has no openings, so
    the room inside is untouched), set back 0.5 m from the porch's wall,
    under its own lower gable. Its window shows the bench under it, dark.
    """
    wall_c = PAL_WALL["wall"]
    shake = (0.30, 0.25, 0.21, 1.0)
    seam = (0.40, 0.29, 0.19, 1.0)
    stone = (0.42, 0.41, 0.38, 1.0)
    X0, X1 = -8.1, -4.1        # outer west face … the cabin's west wall face (2026-10-09: the room is 8 m wide)
    YS, YN = 0.40, 6.10        # outer south face … outer north face
    H = 2.70
    make_wall_with_openings("Shop_Wall_S", ((X0 + X1) / 2.0, YS + 0.10, 0), length=X1 - X0, height=H, axis='X',
                            palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-6.000, 1.450, 1.000, 0.900), (-7.300, 1.000, 0.900, 2.000)])
    make_wall("Shop_Wall_N", ((X0 + X1) / 2.0, YN - 0.10, 0), length=X1 - X0, height=H, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Shop_Wall_W", (X0 + 0.10, (YS + YN) / 2.0, 0), length=YN - YS - 0.40, height=H, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Shop_Floor", ((X0 + 0.2 + X1) / 2.0, (YS + YN) / 2.0, -0.02), (X1 - X0 - 0.2, YN - YS - 0.4, 0.04), COL_FLOOR)
    make_box("Foundation_Shop_S", ((X0 + X1) / 2.0, YS + 0.10, YARD_Z / 2.0), (X1 - X0, 0.20, -YARD_Z), stone)
    make_box("Foundation_Shop_N", ((X0 + X1) / 2.0, YN - 0.10, YARD_Z / 2.0), (X1 - X0, 0.20, -YARD_Z), stone)
    make_box("Foundation_Shop_W", (X0 + 0.10, (YS + YN) / 2.0, YARD_Z / 2.0), (0.20, YN - YS - 0.40, -YARD_Z), stone)
    # the roof: its own gable, ridge E-W, lower than the cabin's eaves meet
    pitch, th, eave = 0.95, 0.18, 0.40
    ridge_y = (YS + YN) / 2.0
    under = lambda y: H + pitch * (y - YS) if y <= ridge_y else H + pitch * (YN - y)
    ridge_z = under(ridge_y)
    L = X1 - X0 + 0.40
    for nm, ya, yb in (("Shop_Roof_S_Eave", YS - eave, YS), ("Shop_Roof_S", YS, ridge_y),
                       ("Shop_Roof_N", ridge_y, YN), ("Shop_Roof_N_Eave", YN, YN + eave)):
        za, zb = under(ya) if ya >= YS else H - pitch * (YS - ya), under(yb) if yb <= YN else H - pitch * (yb - YN)
        _prism_ccw(nm, (X1 - L / 2.0, 0.0, 0.0), [(ya, za), (yb, zb), (yb, zb + th), (ya, za + th)], L, shake)
    make_box("Shop_Roof_Ridge", (X1 - L / 2.0, ridge_y, ridge_z + th + 0.03), (L, 0.26, 0.06), (0.24, 0.20, 0.17, 1.0))
    _prism_ccw("Shop_Gable_W", (X0 + 0.10, 0.0, 0.0), [(YS, H), (YN, H), (ridge_y, ridge_z - 0.02)], 0.20, wall_c)
    for e, nm in ((-1, "S"), (1, "N")):
        make_box(f"Shop_Roof_Frieze_{nm}", ((X0 + X1) / 2.0, (YS - 0.003) if e < 0 else (YN + 0.003), H - 0.05), (X1 - X0, 0.006, 0.10), shake)
    # the window and what is under it: the carving bench, a cedar blank, the gouges
    make_window("Shop_Window", (-5.0, YS + 0.20, 1.45), width=1.00, height=0.90, room_dir=+1, see_through=True)
    make_table("Shop_Bench", -6.0, YS + 0.62, w=1.70, d=0.62, h=0.90, wood=COL_WOOD_DK, top_col=COL_WOOD)
    make_chamfer_box("Shop_Bench_Cedar_Blank", (-6.2, YS + 0.60, 0.96), (0.30, 0.14, 0.12), (0.62, 0.43, 0.26, 1.0), chamfer=0.01)
    for gi in range(4):
        make_box(f"Shop_Bench_Gouge_{gi}", (-5.55 + gi * 0.06, YS + 0.66, 0.9075), (0.025, 0.20, 0.015), COL_IRON)
    # the shop's door (draft 5): board-and-batten in the S wall, a stone
    # step down to the yard, and stepping stones round to the porch steps —
    # the way Olaf walked from the bench to the house
    door_c, bat_c = (0.30, 0.21, 0.14, 1.0), (0.38, 0.27, 0.18, 1.0)
    make_box("Shop_Door", (-7.30, YS + 0.13, 1.00), (0.88, 0.05, 2.00), door_c)
    for ri, rz in enumerate((0.30, 1.70)):
        make_box(f"Shop_Door_Batten_{ri}", (-7.30, YS + 0.093, rz), (0.80, 0.024, 0.13), bat_c)
    make_box("Shop_Door_Head", (-7.30, YS + 0.10, 2.025), (0.90, 0.20, 0.05), wall_c)
    make_cyl("Shop_Door_Latch", (-6.98, YS + 0.075, 1.00), 0.02, 0.04, COL_IRON, axis='Y', segments=8)
    make_box("Shop_Door_Step", (-7.30, YS - 0.22, (YARD_Z - 0.20) / 2.0), (1.00, 0.44, -0.20 - YARD_Z), stone)
    for si, (sx2, sy2) in enumerate(((-7.0, -0.55), (-6.3, -1.0), (-5.5, -1.35), (-4.7, -1.65), (-3.9, -1.95), (-3.1, -2.25),
                                     (-2.45, -2.40), (-1.65, -2.55), (-0.95, -2.55))):
        make_cyl(f"Shop_Path_Stepping_Stone_{si}", (sx2, sy2, YARD_Z + 0.015), 0.21 + 0.03 * (si % 2), 0.03, stone, segments=9)
    # siding on the wing's two outside faces
    for k in range(1, 12):
        z = k * 0.225
        if z > H - 0.20:
            break
        holes = ([(-6.52, -5.48)] if 0.98 < z < 1.92 else []) + ([(-7.77, -6.83)] if z < 2.02 else [])
        cuts, cur = [], X0
        for a2, b2 in sorted(holes):
            cuts.append((cur, a2)); cur = b2
        cuts.append((cur, X1))
        for ri, (a, b) in enumerate(cuts):
            make_box(f"Shop_Siding_S_{k}_{ri}", ((a + b) / 2.0, YS - 0.003, z), (b - a, 0.006, 0.012), seam)
        make_box(f"Shop_Siding_W_{k}", (X0 - 0.003, (YS + YN) / 2.0, z), (0.006, YN - YS, 0.012), seam)


def build_porch_2026_10():
    """TEM'S PORCH (2026-10-08) — "the small porch", from the prose:

    - "He came up the porch steps" · "The figure walked down the porch
      steps": the deck stands 0.40 over the yard, one step between.
    - "She set the coffee on the porch railing" (ch5): her mug on the
      rail cap.
    - "a piece of cedar, the size of his thumb ... on the porch rail"
      (ch13): Eddvard's hand, palm-up, the fingers slightly curled.
    - "the small tin Tem kept on the porch for the people who smoked"
      (ch13): on the rail at the east end, a butt in it.
    - "The crow was on the porch railing" (ch15): on the west rail.
    - "The light from the cabin's south window threw a square of yellow
      onto the porch boards": the deck runs under both south windows.
    - "Per's old Buick at an angle on the porch side" · "the small
      gravel turnaround in front of the cabin's porch".
    Plus what a porch in a wet forest holds: the bench under the west
    window, one chair, boots by the door, the firewood under the east
    window out of the rain, a rain barrel at the corner, the chopping
    block in the yard. No porch lamp — there are no wires up here.

    The deck runs between the side walls' ends (x ±2.90), from the
    south wall's face to y -1.92; the shed roof hangs off a ledger on
    the wall and lands on a beam on four posts.
    """
    deck_col = (0.46, 0.35, 0.24, 1.0)
    deck_seam = (0.28, 0.20, 0.13, 1.0)
    rail_col = (0.40, 0.30, 0.20, 1.0)
    X0, X1 = -2.90, 2.90
    Y0, Y1 = -0.10, -1.92
    make_box("Porch_Deck", (0.0, (Y0 + Y1) / 2.0, -0.02), (X1 - X0, Y0 - Y1, 0.04), deck_col)
    n = int((X1 - X0) / 0.14)
    for i in range(1, n):
        x = X0 + i * (X1 - X0) / n
        make_box(f"Porch_Deck_Seam_{i}", (x, (Y0 + Y1) / 2.0, 0.0015), (0.006, Y0 - Y1 - 0.02, 0.003), deck_seam)
    # the rim and the skirt down to the yard
    make_box("Porch_Skirt_S", (0.0, Y1 + 0.02, (YARD_Z - 0.04) / 2.0), (X1 - X0, 0.04, -0.04 - YARD_Z), COL_WOOD_DK)
    for e, nm in ((-1, "W"), (1, "E")):
        make_box(f"Porch_Skirt_{nm}", (e * (X1 - 0.02), (Y0 + Y1 + 0.04) / 2.0, (YARD_Z - 0.04) / 2.0),
                 (0.04, Y0 - Y1 - 0.04, -0.04 - YARD_Z), COL_WOOD_DK)
    # the step, centred on the door
    make_box("Porch_Step_0", (0.0, Y1 - 0.16, (YARD_Z - 0.20) / 2.0), (1.24, 0.32, -0.20 - YARD_Z), deck_col)
    make_box("Porch_Step_0_Nosing", (0.0, Y1 - 0.315, -0.215), (1.24, 0.03, 0.03), COL_WOOD_DK)
    # posts, the beam on them, the ledger on the wall, the shed roof between
    PY = -1.80
    post_xs = (-2.80, -0.70, 0.70, 2.80)
    beam_top = 2.66
    for pi, px in enumerate(post_xs):
        make_box(f"Porch_Post_{pi}", (px, PY, (beam_top - 0.16) / 2.0), (0.12, 0.12, beam_top - 0.16), rail_col)
        # (draft 13) Olaf's cedar face on the post's yard side, as on the loft's posts inside
        _fy = PY - 0.06 - 0.014
        make_chamfer_box(f"Porch_Post_{pi}_Face", (px, _fy, 1.55), (0.10, 0.028, 0.15), (0.72, 0.54, 0.34, 1.0), chamfer=0.03)
        make_box(f"Porch_Post_{pi}_Face_Brow", (px, _fy - 0.016, 1.595), (0.08, 0.008, 0.012), COL_WOOD_DK)
        make_box(f"Porch_Post_{pi}_Face_Nose", (px, _fy - 0.016, 1.555), (0.016, 0.008, 0.055), COL_WOOD_DK)
        for _e in (-1, 1):
            make_box(f"Porch_Post_{pi}_Face_Eye_{'L' if _e < 0 else 'R'}", (px + _e * 0.025, _fy - 0.015, 1.578), (0.02, 0.006, 0.01), (0.22, 0.14, 0.09, 1.0))
    make_box("Porch_Beam", (0.0, PY, beam_top - 0.08), (X1 - X0, 0.14, 0.16), rail_col)
    make_box("Porch_Ledger", (0.0, Y0 - 0.03, 2.86), (X1 - X0, 0.06, 0.14), rail_col)
    r_wall, r_beam = 2.94, beam_top
    slope = (r_wall - r_beam) / (Y0 - 0.06 - PY)
    _prism_ccw("Porch_Roof", (0.0, 0.0, 0.0),
               [(Y0 - 0.06, r_wall), (Y1 - 0.14, r_beam - slope * (PY - Y1 + 0.14)),
                (Y1 - 0.14, r_beam - slope * (PY - Y1 + 0.14) + 0.08), (Y0 - 0.06, r_wall + 0.08)],
               X1 - X0 - 0.02, (0.34, 0.28, 0.23, 1.0))
    make_box("Porch_Roof_Fascia", (0.0, Y1 - 0.15, r_beam - slope * (PY - Y1 + 0.14) - 0.02), (X1 - X0 - 0.02, 0.02, 0.14), rail_col)
    # railings: the south run in two halves (the steps between the middle
    # posts), the west and east runs from the wall to the corner posts.
    # A wide flat cap — the coffee, the tin and the cedar sit on it.
    CAP = 0.94
    def run(tag, a, b, fixed, axis):
        L, mid = b - a, (a + b) / 2.0
        if axis == 'X':
            make_chamfer_box(f"{tag}_Cap", (mid, fixed, CAP - 0.02), (L, 0.12, 0.04), rail_col, chamfer=0.008)
            make_box(f"{tag}_Bottom", (mid, fixed, 0.12), (L, 0.06, 0.05), rail_col)
        else:
            make_chamfer_box(f"{tag}_Cap", (fixed, mid, CAP - 0.02), (0.12, L, 0.04), rail_col, chamfer=0.008)
            make_box(f"{tag}_Bottom", (fixed, mid, 0.12), (0.06, L, 0.05), rail_col)
        k = max(1, int(L / 0.14))
        for i in range(k):
            t = a + (i + 0.5) * L / k
            make_box(f"{tag}_Bal_{i}", (t, fixed, (0.145 + CAP - 0.04) / 2.0) if axis == 'X' else (fixed, t, (0.145 + CAP - 0.04) / 2.0),
                     (0.04, 0.04, CAP - 0.04 - 0.145), rail_col)
    run("Porch_Rail_SW", post_xs[0] + 0.06, post_xs[1] - 0.06, PY, 'X')
    run("Porch_Rail_SE", post_xs[2] + 0.06, post_xs[3] - 0.06, PY, 'X')
    run("Porch_Rail_W", PY + 0.06, Y0 - 0.01, post_xs[0], 'Y')
    run("Porch_Rail_E", PY + 0.06, Y0 - 0.01, post_xs[3], 'Y')
    # ── the rail's three things ──
    cedar = (0.62, 0.43, 0.26, 1.0)
    cedar_wet = (0.48, 0.32, 0.20, 1.0)
    # Eddvard's hand: "a piece of cedar, the size of his thumb, not
    # recently placed by the wet color of it" — palm-up, fingers curled
    hx, hy = -1.30, PY
    # (pass 455) the carved hand itself (_props/cedar_bowls.make_cedar_hand):
    # "The figure was a hand. The hand was small. The hand was open, palm up"
    # (ch13_cale n21). It was a chamfered block with four slivers on it.
    from _props.cedar_bowls import make_cedar_hand, _KIT as _CK
    _g = globals()
    _kit = {n: _g[n] for n in _CK}; _kit["make_box"] = _g["make_box"]
    make_cedar_hand("Porch_Cedar_Hand", hx, hy, CAP, "", bell=False,
                    colors=((0.36, 0.24, 0.15, 1.0), cedar_wet, cedar, (0.20, 0.13, 0.09, 1.0)), kit=_kit)
    # her coffee, set on the railing when she saw it was Finn's truck
    mx, my = 1.25, PY
    make_lathe("Porch_Coffee_Mug", (mx, my, CAP),
               [(0.038, 0.0), (0.042, 0.006), (0.044, 0.09), (0.046, 0.10), (0.040, 0.10), (0.0, 0.095)],
               (0.82, 0.78, 0.70, 1.0), segments=12)
    make_cyl("Porch_Coffee_Mug_Coffee", (mx, my, CAP + 0.088), 0.038, 0.004, (0.22, 0.14, 0.09, 1.0), segments=12)
    make_tube("Porch_Coffee_Mug_Handle", [(mx + 0.044, my, CAP + 0.075), (mx + 0.070, my, CAP + 0.068),
                                          (mx + 0.072, my, CAP + 0.035), (mx + 0.044, my, CAP + 0.028)],
              0.007, (0.82, 0.78, 0.70, 1.0), segments=5)
    # the smokers' tin, at the east end of the rail, a butt in it
    tx, ty = 2.45, PY
    make_lathe("Porch_Cigarette_Tin", (tx, ty, CAP),
               [(0.045, 0.0), (0.048, 0.004), (0.048, 0.028), (0.044, 0.028), (0.044, 0.006), (0.0, 0.006)],
               (0.56, 0.58, 0.58, 1.0), segments=12)
    make_cyl("Porch_Cigarette_Ash", (tx, ty, CAP + 0.008), 0.040, 0.004, (0.36, 0.35, 0.33, 1.0), segments=10)
    make_cyl("Porch_Cigarette_Butt", (tx + 0.005, ty + 0.01, CAP + 0.016), 0.0045, 0.030, (0.90, 0.86, 0.76, 1.0), axis='X', segments=6)
    make_cyl("Porch_Cigarette_Butt_Filter", (tx - 0.014, ty + 0.01, CAP + 0.016), 0.0046, 0.010, (0.80, 0.56, 0.32, 1.0), axis='X', segments=6)
    # the crow, on the west rail — ch15 only ("The crow was on the porch railing",
    # vol7_ch15_wagon n46): (pass 435) tagged to that chapter's twin of the porch
    # view; untagged it stood on the rail in every view, beside the crow the text
    # had on a dash, a shoulder or a table. A module-level call so the tag wraps it
    from _props import creatures as _crr
    from _props.view_tags import Views as _Vr
    from _props.geometry import join_prefix as _jp
    _VR = _Vr("cab", {"r": "cabin_porch_day_rail"})
    with _VR.tagged("r", _crr):
        _crr.make_crow("Porch_Crow", post_xs[0], -1.05, CAP, facing=1.0)
    _VR.check()
    _jp("Porch_Crow")
    # ── against the wall ──
    # the bench under the west window
    bx = -2.00
    make_chamfer_box("Porch_Bench_Seat", (bx, -0.42, 0.45), (1.40, 0.40, 0.05), rail_col, chamfer=0.01)
    make_box("Porch_Bench_Back", (bx, -0.245, 0.675), (1.40, 0.05, 0.40), rail_col)   # on the seat's back edge
    for li, (lx, ly) in enumerate(((bx - 0.62, -0.60), (bx + 0.62, -0.60), (bx - 0.62, -0.26), (bx + 0.62, -0.26))):
        make_box(f"Porch_Bench_Leg_{li}", (lx, ly, 0.2125), (0.05, 0.05, 0.425), rail_col)
    # a folded wool blanket on the bench's end (the cedar chest's blankets go everywhere)
    make_chamfer_box("Porch_Bench_Blanket", (bx - 0.45, -0.44, 0.50), (0.36, 0.30, 0.05), COL_WOOL, chamfer=0.012)
    # one kit chair east of the door, facing the yard
    make_chair("Porch_Chair", 1.30, -0.70, yaw=3.1416, wood=rail_col, w=0.44)
    # boots by the door, out of the swing
    for bi, bxx in enumerate((-1.12, -0.97)):
        make_chamfer_box(f"Porch_Boot_{bi}_Foot", (bxx, -0.34, 0.04), (0.10, 0.26, 0.08), (0.16, 0.18, 0.15, 1.0), chamfer=0.02)
        make_cyl(f"Porch_Boot_{bi}_Shaft", (bxx, -0.27, 0.23), 0.055, 0.30, (0.16, 0.18, 0.15, 1.0), segments=10)
    make_box("Porch_Doormat", (0.0, -0.40, 0.006), (0.85, 0.50, 0.012), (0.36, 0.30, 0.22, 1.0))
    # the firewood under the east window, out of the rain
    for r in range(3):
        for c in range(3):
            make_cyl(f"Porch_Firewood_{r}_{c}", (2.42, -0.24 - c * 0.155, 0.075 + r * 0.14),
                     0.072, 0.56, COL_WOOD if (r + c) % 2 else COL_WOOD_DK, segments=7, axis='X')
    # ── off the porch ──
    # the rain barrel at the west corner, under the eave's drip line
    make_lathe("Rain_Barrel", (-3.62, -0.62, YARD_Z),
               [(0.27, 0.0), (0.30, 0.04), (0.32, 0.42), (0.30, 0.82), (0.28, 0.86), (0.0, 0.85)],
               (0.30, 0.34, 0.30, 1.0), segments=14)
    make_cyl("Rain_Barrel_Water", (-3.62, -0.62, YARD_Z + 0.845), 0.27, 0.006, (0.20, 0.24, 0.24, 1.0), segments=14)
    for hi, hz in enumerate((0.16, 0.68)):
        make_cyl(f"Rain_Barrel_Hoop_{hi}", (-3.62, -0.62, YARD_Z + hz), 0.315, 0.03, COL_IRON, segments=14)
    # the chopping block in the yard, the axe laid across it
    cbx, cby = 5.4, -1.2   # clear of the wider house (2026-10-09)
    make_lathe("Chopping_Block", (cbx, cby, YARD_Z),
               [(0.28, 0.0), (0.26, 0.04), (0.25, 0.44), (0.0, 0.44)], (0.50, 0.40, 0.28, 1.0), segments=12)
    make_cyl("Chopping_Block_Rings", (cbx, cby, YARD_Z + 0.441), 0.18, 0.002, (0.62, 0.50, 0.34, 1.0), segments=12)
    make_box("Chopping_Block_Axe_Handle", (cbx + 0.12, cby, YARD_Z + 0.457), (0.62, 0.035, 0.03), (0.66, 0.52, 0.32, 1.0))
    make_box("Chopping_Block_Axe_Head", (cbx - 0.16, cby, YARD_Z + 0.462), (0.06, 0.16, 0.04), COL_IRON)
    for ci, (sx2, sy2, syaw) in enumerate(((5.0, -1.55, 0.3), (5.75, -0.85, 1.4), (5.2, -0.70, 2.2))):
        make_rot_box(f"Chopping_Block_Split_{ci}", (sx2, sy2, YARD_Z + 0.05), (0.36, 0.10, 0.10), COL_WOOD, yaw=syaw)


def build_crow_on_truck_2026_11():
    """THE CROW ON KAI'S TRUCK (pass 429), vol7 ch17_dawn: "Finn rolled off the
    floor at five twenty-two and went to the south window to look at his crow
    on Kai's truck" (n34); "The crow was on the truck" (n37); "The crow has
    been on Kai's truck since I left her there last night ... by the way the
    crow is standing on the dashboard" (n40-41). The truck's cab is open (pass 431)
    and its glass clear; she stands on the dash, facing the cabin, at its back edge
    where her head clears the raked glass (pass 434). In the cab_dash views
    (pass 435): ch17's dawn and the porch views whose chapters have her there."""
    from _props import creatures as _cr
    from _props.view_tags import Views
    from _props.geometry import join_prefix
    # (pass 435) the cab_dash group: ch17's dawn and the porch views where ch1, ch4,
    # ch13 and ch16 have her on the dash
    V = Views("cab", {"d": "cab_dash"})
    with V.tagged("d", _cr):
        # the truck runs along Y, nose +y at y -3.8; the dash (top z0 + 1.20) spans
        # u = nose - 1.91 .. nose - 2.45 under the raked windshield (foot u nose - 1.85
        # at z0 + 1.10, head u nose - 2.25 at z0 + 1.62)
        # (pass 434, Andy: fix the contradiction) ON THE DASHBOARD, as n41 and the
        # road (n48) have her: at its back edge, under the roof's front, so her head
        # (u nose - 2.21, top z0 + 1.47) clears the glass (z0 + 1.57 there). Pass 431
        # stood her mid-dash, where her head met the rake and the windshield's foot
        # hid her body; the cab's tan interior (the kit, pass 434) is what she reads
        # against now, not a near-black dash
        # (pass 435) at nose - 2.47 on the deepened dash: at nose - 2.40 her beak went 8 cm
        # through the raked glass (prop_overlap measures the pane exactly)
        _cr.make_crow("Truck_Crow", -6.6 + 0.30, -6.2 + 2.4 - 2.47, YARD_Z + 1.20, facing=-1.0)
    V.check()
    join_prefix("Truck_Crow")


def build_roy_f100_2026_11():
    """ROY'S F-100 (pass 435), vol7 ch19_roy n46-48: "Roy came up the road at
    four-twelve. His F-100 — the only one still on the road in town, by Per's
    count ... The F-100 came up to the clearing and parked beside Tem's wagon."
    The porch's truck insert showed the set's one truck, the Toyota, on that
    line. Beside the wagon (x 3.7), nose to the cabin like the others; the
    paint is invented (a faded red, the text names none). Only in ch19_roy's
    twin of the porch view. Named Ford_Truck: the line's cue is "insert truck",
    and the gates find a frame's subject by its parts' names (not "Roy_":
    that matched his close-up frame)."""
    from _props import vehicles as _veh
    from _props.view_tags import Views
    V = Views("cab", {"r": "cabin_porch_day_roy"})
    with V.tagged("r", _veh):
        _veh.make_car("Ford_Truck", 6.25, -6.0, 4.9, (0.52, 0.25, 0.19, 1.0), pickup=True, along="Y", z0=YARD_Z)
    V.check()


def build_clearing_cars_2026_12():
    """(pass 621) THE CLEARING BY CHAPTER. Finn's Toyota and Tem's wagon were the
    only cars, and stood in every cabin view. The text's clearing (the porch views):
    ch10_cabin Kai's truck (Per with him) and the wagon; ch13 "Finn's Toyota ...
    Kai's truck. Tem's wagon" (ch13_cale n11), "Per's old Buick at an angle on the
    porch side" (n12), "Cale parked behind Tem's wagon" (n12); ch16_eight Kai's truck
    and the wagon; ch19_per "Tem's wagon in the clearing ... Per parked beside the
    wagon"; ch19_cedar Cale's F-150 and Finn's Toyota come up together. The Toyota
    leaves by `strip` where Finn is not there. Kai's paint is the cab views'
    (build_cabin_road KAI_COL); the text gives the Buick and the F-150 none — a
    cream Buick and a charcoal Ford, so neither reads as anyone else's car.
    No person's name in the part names: a part named for a person becomes that
    person's close-up subject (pass 600)."""
    from _props import vehicles as _veh
    from _props.view_tags import Views
    V = Views("cab", {"k": "cabin_porch_day_kai", "e": "cabin_porch_eight", "t": "cabin_porch_ch13",
                      "p": "cabin_porch_day_per", "c": "cabin_porch_day_cedar"})
    # Kai's truck: nose-in between Finn's spot and the steps
    with V.tagged("ket", _veh):
        _veh.make_car("Blue_Pickup_Truck", -3.30, -6.30, 5.0, (0.20, 0.27, 0.40, 1.0), pickup=True, along="Y", z0=YARD_Z)
    # Per's old Buick, on the porch side past the wagon, at an angle
    with V.tagged("tpc", _veh):
        _veh.make_car("Old_Buick", 6.45, -6.10, 5.0, (0.82, 0.78, 0.68, 1.0), along="Y", z0=YARD_Z)
    # Cale's F-150, last in: "Cale parked behind Tem's wagon" — straight behind it is the
    # forest's edge, so at the end of the line, in the mouth of the road out
    with V.tagged("tc", _veh):
        _veh.make_car("F150_Truck", -0.85, -12.60, 5.6, (0.28, 0.28, 0.30, 1.0), pickup=True, along="Y", z0=YARD_Z)
    V.check()


def main():
    clear_scene()
    build_shell()
    with _shift(-1.0, 2.0):
        build_kitchen()
    build_loft()                      # (draft 10) actual coordinates
    build_architecture_2026_10()
    build_nature_let_in_2026_10()
    build_draft12_2026_10()
    build_draft13_2026_10()
    build_draft15_2026_10()
    build_solar_roof_2026_10()
    with _shift(1.0, 2.0):
        build_stove_corner()
    with _shift(0.0, 1.0):
        build_table()
    build_daybed()
    build_east_room()
    build_wall_dressing()
    build_runner_2026_10()
    build_cabin_draft9_2026_10()
    build_wear_personality_2026_08()
    build_through_windows_2026_08()
    build_hero_props_2026_09()
    build_kerosene_infra_2026_09()
    build_exterior_2026_10()
    build_shop_wing_2026_10()
    build_porch_2026_10()
    build_crow_inside_2026_11()       # (pass 423) actual coordinates
    build_crow_on_truck_2026_11()     # (pass 429) ch17 dawn
    build_roy_f100_2026_11()          # (pass 435) ch19 Roy
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cabin_interior.glb"))
    build_door_infill_front_door_2026_09()
    build_clearing_cars_2026_12()
    print(f"\n[build_cabin_interior] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
