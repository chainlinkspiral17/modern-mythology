"""Miller Back Porch — vol6's screened Texas porch (Bianca's), also
reused as Tem's cabin porch in vol7. Rebuilt 2026-08-03 hero-prop
pass: the prose specifies a SCREENED porch, her mother's wicker
chair from Lubbock, the crepe myrtle in the yard corner, the door
to the house, steps down to the browning yard, and (vol7) the
smokers' tin + Eddvard's thumb-sized carved cedar on the rail.

DRAFT 3 (2026-09-18, lore/_VISUAL_PROGRAM.md §3): the primitive
upgrade — turned balusters on a bottom rail, the rocker on curved
runners, the wicker's weave and cushion on turned legs, a globe lamp on
its canopy, the side table's pedestal and splayed legs, risers and
stringers under the steps, the pickup from the vehicle kit; WEAR (three
worn paths, the runners' arcs, cup rings, the mat's scuff, bark litter,
a patched screen); D3 (the switch, the fan's pull chain, the hose bib
and coil); D5 (fences down both lines, a treeline past the yard). The
.tscn gains the lit house window's spill.

DRAFT 4 targets: the second rocker the preset comment remembers (or
the comment corrected); the screen mesh as a real weave at the frame
edges; the yard as a heightfield with the brown patches following it;
the crepe myrtle's trunks as tapered lathes; the neighbor's house past
the east fence; Deck: the sheet's establish at dusk and `insert bowls`.

DRAFT 4 (pass 339, 2026-11-11) — read by render on eighteen real lines.
  - THE CREPE MYRTLE filled every frame it was in (seven lines): one pink
    blob 2 m tall standing 2.4 m off the screen. "The crepe myrtle in the
    corner is in late bloom": it stands in the yard's corner now, 9 m out,
    a multi-trunk tree — five smooth pale trunks splaying from the base, a
    green crown, the pink panicles on the crown's top and edges.
  - THE SMALL TABLE BESIDE HER: "the wicker chair with the second pot of
    coffee on the small table beside her and the cordless on the table
    too" (ch22). The table stood by the rocker 1.5 m from her chair; it is
    at the wicker's arm now, with the pot.
  - THE SCREENS did not read at all (a 30 % alpha sheet): a frame of
    battens and a top rail on the knee walls, the mesh between.
  - The morning view looked from beside her chair out at the yard, so the
    chair "against the back wall" was never in it: it stands at the west
    end now, the wicker and the house door on the left, the myrtle through
    the east screen. "insert porch" (the porch from the yard) has its part
    to aim at (the steps are Porch_Step_*).
Draft 5 targets: the yard is still a flat plane with brown boxes; the
fence wires; sprinklers ("Friday is a sprinkler day"); Don Geller's house
over the fence (the porch light Bianca watches is HIS, `insert
porch_light` points at the porch lamp); the night view (ch22 Sunday) as
its own pass.

Coordinate frame: Blender Z-up, y=0 yard side (railing/steps), +Y
toward the house wall at y=4.0, x=±3.0, ceiling 2.8. glTF export
remaps to Godot (x, z, -y).
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_cyl, make_lathe, make_chamfer_box,
                             make_tube, make_rot_box, make_taper_cyl, export_glb)
from _props.structure import make_floor, make_wall, make_ceiling
from _props.decor import make_floor_plant

ROOM_W = 6.0; ROOM_D = 4.0; CEIL = 2.8
PAL_WALL = {"wall": (0.62, 0.46, 0.32, 1.0), "baseboard": (0.32, 0.22, 0.14, 1.0)}
COL_FLOOR = (0.42, 0.30, 0.20, 1.0); COL_SEAM = (0.22, 0.14, 0.10, 1.0)
COL_WOOD = (0.42, 0.30, 0.18, 1.0)
COL_ACCENT = (0.96, 0.62, 0.32, 1.0)
COL_SCREEN = (0.42, 0.42, 0.40, 0.30)   # the screen the dust motes hang in
COL_WICKER = (0.82, 0.70, 0.48, 1.0)    # her mother's chair, pale wicker
COL_GRASS = (0.42, 0.50, 0.30, 1.0)
COL_GRASS_DRY = (0.58, 0.54, 0.32, 1.0)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    # House wall (north) stays solid — it's the side of the house
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    # The other three sides are SCREENED: knee wall to z=1.0, screen
    # panels above, corner posts. ("It is screened in… the light
    # catches the small motes of dust in the screen of the porch.")
    for nm, x in (("Knee_W", -ROOM_W/2.0), ("Knee_E", +ROOM_W/2.0)):
        make_box(nm, (x, ROOM_D/2.0, 0.50), (0.16, ROOM_D+0.4, 1.00), PAL_WALL["wall"])
        make_box(nm+"_Screen", (x, ROOM_D/2.0, 1.80), (0.01, ROOM_D+0.2, 1.60), COL_SCREEN)
    for nm, cx, w in (("Knee_S_W", -(ROOM_W/4.0+0.5), ROOM_W/2.0-1.0),
                      ("Knee_S_E", +(ROOM_W/4.0+0.5), ROOM_W/2.0-1.0)):
        make_box(nm, (cx, 0.0, 0.50), (w, 0.16, 1.00), PAL_WALL["wall"])
        make_box(nm+"_Screen", (cx, 0.0, 1.80), (w, 0.01, 1.60), COL_SCREEN)
    make_box("Screen_AboveDoor", (0.0, 0.0, CEIL-0.15), (2.0, 0.01, 0.30), COL_SCREEN)
    # (draft 4) the screen FRAME: a batten every metre and a top rail on the
    # knee walls — at 30 % alpha the mesh alone never read as a screen
    sf = (0.86, 0.84, 0.78, 1.0)
    for nm, x in (("W", -ROOM_W/2.0), ("E", ROOM_W/2.0)):
        make_box(f"Screen_Frame_{nm}_Rail", (x, ROOM_D/2.0, 2.62), (0.07, ROOM_D - 0.16, 0.06), sf)
        make_box(f"Screen_Frame_{nm}_Sill", (x, ROOM_D/2.0, 1.025), (0.20, ROOM_D - 0.16, 0.05), sf)
        for bi in range(1, 4):
            make_box(f"Screen_Frame_{nm}_Batten_{bi}", (x, bi * ROOM_D / 4.0, 1.82), (0.05, 0.05, 1.56), sf)
    for nm, x0, x1 in (("SW", -ROOM_W/2.0 + 0.08, -0.52), ("SE", 0.52, ROOM_W/2.0 - 0.08)):
        make_box(f"Screen_Frame_{nm}_Rail", ((x0 + x1) / 2.0, 0.0, 2.62), (x1 - x0, 0.07, 0.06), sf)
        make_box(f"Screen_Frame_{nm}_Sill", ((x0 + x1) / 2.0, 0.0, 1.025), (x1 - x0, 0.20, 0.05), sf)
        for bi in range(1, 3):
            make_box(f"Screen_Frame_{nm}_Batten_{bi}", (x0 + (x1 - x0) * bi / 3.0, 0.0, 1.82), (0.05, 0.05, 1.56), sf)
    for px, py in ((-ROOM_W/2.0, 0.0), (ROOM_W/2.0, 0.0),
                   (-ROOM_W/2.0, ROOM_D), (ROOM_W/2.0, ROOM_D)):
        make_box(f"Post_{px:.0f}_{py:.0f}", (px, py, CEIL/2.0), (0.16, 0.16, CEIL), COL_WOOD)
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
                 with_grid=False, with_stains=False,
                 palette={"tile": (0.56, 0.44, 0.32, 1.0)})


def build_railing():
    # draft 3 (2026-09-18): a chamfered cap rail, a bottom rail, and
    # turned balusters between them — a porch rail, not a picket fence
    make_chamfer_box("Rail_Top", (0.0, 0.10, 1.00), (ROOM_W-1.0, 0.08, 0.05), COL_WOOD, chamfer=0.01)
    make_box("Rail_Bottom", (0.0, 0.10, 0.10), (ROOM_W-1.0, 0.05, 0.04), COL_WOOD)
    for vi in range(10):
        vx = -(ROOM_W-1.0)/2.0+vi*0.6
        make_lathe(f"Rail_Bal_{vi}", (vx, 0.10, 0.12),
                   [(0.022, 0.0), (0.022, 0.10), (0.032, 0.16), (0.02, 0.24), (0.026, 0.42), (0.02, 0.60),
                    (0.03, 0.70), (0.022, 0.78), (0.022, 0.86)], COL_WOOD, segments=8)
    # vol7's rail-corner props: the small tin Tem keeps for the
    # people who smoke, and the thumb-sized carved cedar Eddvard left
    make_cyl("Smokers_Tin", (-2.20, 0.10, 1.05), 0.05, 0.03, (0.62, 0.62, 0.60, 1.0), segments=10)
    make_box("Carved_Cedar", (2.30, 0.10, 1.06), (0.03, 0.02, 0.05), (0.52, 0.34, 0.22, 1.0))


def build_chairs():
    """One rocker + HER MOTHER'S WICKER CHAIR (down from Lubbock in
    1989, against the back wall, with arms wide enough to set a
    coffee cup on)."""
    # The rocker keeps its spot west of center
    cx, cy = -1.5, ROOM_D/2.0
    make_chamfer_box("Rocker_0_Seat", (cx, cy, 0.46), (0.50, 0.46, 0.04), COL_WOOD, chamfer=0.01)
    make_box("Rocker_0_Back", (cx, cy+0.20, 0.78), (0.50, 0.04, 0.66), COL_WOOD)
    for si in range(4):
        sx = cx - 0.18 + si * 0.12
        make_cyl(f"Rocker_0_Spindle_{si}", (sx, cy+0.20, 0.72), 0.015, 0.44, COL_WOOD, segments=6)
    for ai, ax in enumerate([cx-0.24, cx+0.24]):
        make_box(f"Rocker_0_Arm_{ai}", (ax, cy, 0.62), (0.04, 0.44, 0.04), COL_WOOD)
        make_cyl(f"Rocker_0_ArmPost_{ai}", (ax, cy-0.18, 0.54), 0.02, 0.16, COL_WOOD, segments=6)
    # the runners CURVE (draft 3): an arc under each side, the chair's
    # legs down to it, a cross-stretcher between the runners
    for ri, rx in enumerate([cx-0.22, cx+0.22]):
        make_tube(f"Rocker_0_Runner_{ri}",
                  [(rx, cy-0.42, 0.10), (rx, cy-0.25, 0.035), (rx, cy, 0.02), (rx, cy+0.25, 0.035), (rx, cy+0.42, 0.10)],
                  0.02, COL_WOOD, segments=6)
        for li, ly in enumerate((cy-0.18, cy+0.18)):
            make_lathe(f"Rocker_0_Leg_{ri}_{li}", (rx, ly, 0.03), [(0.018, 0.0), (0.022, 0.12), (0.016, 0.28), (0.02, 0.41)], COL_WOOD, segments=6)
    # cross-stretchers leg to leg (a rail between no legs floats — the
    # furniture grammar said so, 2026-09-18)
    for si2, sy2 in enumerate((cy-0.18, cy+0.18)):
        make_tube(f"Rocker_0_Stretcher_{si2}", [(cx-0.22, sy2, 0.20), (cx+0.22, sy2, 0.20)], 0.012, COL_WOOD, segments=5)
    # The wicker chair, against the house wall
    wx, wy = 1.20, ROOM_D - 0.65
    make_chamfer_box("Wicker_Seat", (wx, wy, 0.42), (0.52, 0.48, 0.10), COL_WICKER, chamfer=0.02)
    make_chamfer_box("Wicker_Cushion", (wx, wy-0.02, 0.495), (0.44, 0.40, 0.05), (0.62, 0.50, 0.40, 1.0), chamfer=0.02)
    make_chamfer_box("Wicker_Back", (wx, wy+0.24, 0.80), (0.54, 0.08, 0.70), COL_WICKER, chamfer=0.025)
    # the weave: alternating bands read as wicker at porch distance (draft 3)
    for bi, bz in enumerate((0.56, 0.66, 0.76, 0.86, 0.96, 1.06)):
        make_box(f"Wicker_Back_Weave_{bi}", (wx, wy+0.195, bz), (0.44, 0.012, 0.04),
                 (0.74, 0.62, 0.42, 1.0) if bi % 2 == 0 else (0.86, 0.74, 0.52, 1.0))
    # (pass 496) "The wicker chair is the wicker chair." (ch22) — its insert
    # read the six bands as slats: the strands that cross them, the rolled
    # rim along the back's top and the arms' fronts, the weave down the arm
    # sides, so it is basketwork at insert distance
    for si, sx_ in enumerate([wx - 0.20 + k * 0.05 for k in range(9)]):
        make_box(f"Wicker_Back_Weave_Strand_{si}", (sx_, wy + 0.1875, 0.81), (0.012, 0.009, 0.56),
                 (0.70, 0.58, 0.38, 1.0) if si % 2 == 0 else (0.80, 0.68, 0.46, 1.0))
    make_tube("Wicker_Back_Rim", [(wx - 0.27, wy + 0.24, 1.15), (wx + 0.27, wy + 0.24, 1.15)], 0.028, (0.76, 0.64, 0.44, 1.0), segments=8)
    # Wide flat arms — "She puts the coffee cup down on the wicker
    # chair's arm"
    for ai, ax in enumerate((wx-0.34, wx+0.34)):
        make_box(f"Wicker_Arm_{ai}", (ax, wy, 0.60), (0.14, 0.52, 0.05), COL_WICKER)
        make_box(f"Wicker_ArmSide_{ai}", (ax, wy, 0.42), (0.10, 0.46, 0.32), COL_WICKER)
        make_tube(f"Wicker_Arm_{ai}_Roll", [(ax - 0.07, wy - 0.26, 0.60), (ax + 0.07, wy - 0.26, 0.60)], 0.03, (0.76, 0.64, 0.44, 1.0), segments=8)
        out = -1 if ai == 0 else 1
        for bi, bz in enumerate((0.32, 0.40, 0.48)):
            make_box(f"Wicker_ArmSide_{ai}_Weave_{bi}", (ax + out * 0.0515, wy, bz), (0.004, 0.42, 0.03),
                     (0.72, 0.60, 0.40, 1.0) if bi % 2 == 0 else (0.86, 0.74, 0.52, 1.0))
    for li, (lx, ly) in enumerate(((-0.20, -0.18), (0.20, -0.18), (-0.20, 0.20), (0.20, 0.20))):
        make_lathe(f"Wicker_Leg_{li}", (wx+lx, wy+ly, 0.0), [(0.03, 0.0), (0.025, 0.04), (0.025, 0.30), (0.03, 0.37)], COL_WICKER, segments=8)
    # The coffee cup on the arm
    make_cyl("Wicker_Cup", (wx-0.34, wy-0.08, 0.665), 0.04, 0.08, (0.86, 0.82, 0.74, 1.0), segments=10)


def build_doors():
    # Screen door to the YARD (south)
    make_box("ScreenDoor_Frame", (0.0, 0.0, 1.05), (1.00, 0.04, 2.10), COL_WOOD)
    make_box("ScreenDoor_Mesh", (0.0, 0.0231, 1.05), (0.96, 0.005, 2.00), COL_SCREEN)
    # The door to the HOUSE (north) — Sam knocks on this frame
    make_box("House_Door_Frame", (-0.9, ROOM_D-0.15, 1.08), (1.04, 0.10, 2.16), COL_WOOD)
    make_box("House_Door", (-0.9, ROOM_D-0.125, 1.05), (0.90, 0.05, 2.05), (0.50, 0.38, 0.26, 1.0))
    make_cyl("House_Door_Knob", (-0.55, ROOM_D-0.17, 1.02), 0.03, 0.04, (0.66, 0.52, 0.24, 1.0), axis='Y', segments=8)
    # The house's lit window onto the porch (vol7: "The porch was lit
    # by the cabin's south window")
    make_box("HouseWin_Frame", (1.60, ROOM_D-0.05, 1.60), (1.10, 0.08, 1.10), COL_WOOD)
    make_box("HouseWin_Glow", (1.60, ROOM_D-0.08, 1.60), (0.94, 0.05, 0.94), (0.98, 0.82, 0.52, 1.0))


def build_yard():
    """Beyond the screens: the browning yard, the steps down, the
    crepe myrtle in the corner, the neighbor's oak."""
    make_box("Yard", (0.0, -4.5, -0.44), (16.0, 9.0, 0.05), COL_GRASS)
    for i, (px, py, pw, pd) in enumerate(((-3.5, -2.5, 2.2, 1.6), (2.0, -4.0, 1.8, 1.4),
                                          (5.0, -2.0, 1.5, 1.2), (-1.0, -6.0, 2.5, 1.8))):
        make_box(f"Yard_Brown_{i}", (px, py, -0.435), (pw, pd, 0.045), COL_GRASS_DRY)
    # Three treads from the screen door down to grade
    for si in range(3):
        make_chamfer_box(f"Porch_Step_{si}_Tread", (0.0, -0.35 - si*0.32, -0.02 - si*0.15),
                         (1.3, 0.34, 0.04), COL_WOOD, chamfer=0.008)
        make_box(f"Porch_Step_{si}_Riser", (0.0, -0.19 - si*0.32, -0.095 - si*0.15),
                 (1.26, 0.03, 0.15), (0.36, 0.26, 0.16, 1.0))
    # stringers under the treads, both sides, down to grade
    for sgn in (-1, 1):
        make_rot_box(f"Porch_Step_Stringer_{sgn:+d}", (sgn * 0.66, -0.67, -0.30), (0.04, 1.10, 0.18), (0.36, 0.26, 0.16, 1.0), pitch=0.44)
    # THE CREPE MYRTLE in the yard's corner (draft 4): five smooth pale
    # trunks splaying from one base, a green crown, the pink panicles on
    # the crown's top and edges. (It was one 2 m pink blob 2.4 m from the
    # screen, and filled the frame of every line that named it.)
    from _props.geometry import make_blob
    mx, my, gz = 5.4, -6.8, -0.44
    bark = (0.66, 0.56, 0.50, 1.0)
    for ti, (ang, lean) in enumerate(((0.3, 0.26), (1.5, 0.30), (2.6, 0.22), (3.8, 0.32), (5.0, 0.24))):
        tx, ty = mx + math.cos(ang) * 1.05 * lean * 3.0, my + math.sin(ang) * 1.05 * lean * 3.0
        make_tube(f"Myrtle_Trunk_{ti}", [(mx + math.cos(ang) * 0.06, my + math.sin(ang) * 0.06, gz), ((mx + tx) / 2.0, (my + ty) / 2.0, gz + 1.5), (tx, ty, gz + 3.0)], 0.065 - ti * 0.004, bark, segments=7)
    leaf = (0.30, 0.42, 0.24, 1.0); bloom = (0.88, 0.48, 0.64, 1.0); bloom_dk = (0.76, 0.38, 0.54, 1.0)
    for ci, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 3.3, 1.35), (0.9, 0.3, 3.0, 0.95), (-0.9, 0.2, 3.1, 1.0), (0.2, -0.8, 3.0, 0.95), (-0.1, 0.9, 3.2, 0.9))):
        make_blob(f"Myrtle_Crown_{ci}", (mx + dx, my + dy, gz + dz), r, leaf, noise=0.22, seed=61 + ci, squash=0.72)
    # the bloom: late, heavy — panicles over most of the crown's top and
    # its outer edge (the first pass's 16 small ones read as a green tree)
    for pi_ in range(30):
        a_ = pi_ * 2.39996
        rr = 0.35 + 1.25 * ((pi_ * 7) % 10) / 10.0
        make_blob(f"Myrtle_Crown_Bloom_{pi_}", (mx + math.cos(a_) * rr, my + math.sin(a_) * rr, gz + 3.95 - 0.38 * rr + 0.2 * ((pi_ * 3) % 4) / 4.0),
                  0.42, bloom if pi_ % 3 else bloom_dk, noise=0.30, seed=120 + pi_, squash=0.80)
    for fi in range(10):
        a_ = fi * 1.7
        make_box(f"Myrtle_Fallen_{fi}", (mx + math.cos(a_) * (1.2 + 0.2 * (fi % 3)), my + math.sin(a_) * (1.2 + 0.2 * (fi % 3)), gz + 0.028), (0.12, 0.10, 0.004), bloom)
    # The neighbor's oak, farther off (the mockingbird's)
    make_cyl("Oak_Trunk", (-6.5, -5.5, 1.6-0.44), 0.22, 3.2, (0.36, 0.28, 0.20, 1.0), segments=8)
    from _props.geometry import make_blob as _mb_oak
    _mb_oak("Oak_Canopy", (-6.5, -5.5, 3.9-0.44), 2.35,
            (0.30, 0.40, 0.24, 1.0), noise=0.20, seed=83, squash=0.80)


def build_porchlamp():
    # draft 3: a canopy, the cord, a frosted globe with its collar
    make_lathe("PorchLamp_Canopy", (-1.5, 0.30, CEIL-0.03), [(0.06, 0.0), (0.06, 0.015), (0.02, 0.03), (0.0, 0.03)], P.METAL_BLACK, segments=10)
    make_tube("PorchLamp_Cord", [(-1.5, 0.30, CEIL-0.03), (-1.5, 0.30, CEIL-0.48)], 0.005, P.METAL_BLACK, segments=4)
    make_lathe("PorchLamp_Collar", (-1.5, 0.30, CEIL-0.50), [(0.03, 0.0), (0.035, 0.01), (0.03, 0.03), (0.0, 0.03)], P.METAL_BLACK, segments=8)
    make_lathe("PorchLamp_Bulb", (-1.5, 0.30, CEIL-0.72),
               [(0.0, 0.0), (0.05, 0.01), (0.08, 0.06), (0.085, 0.12), (0.07, 0.18), (0.035, 0.22), (0.0, 0.22)],
               COL_ACCENT, segments=12)
    # A porch, not an office: ceiling fan instead of tube fixtures
    fx, fy = 0.0, ROOM_D/2.0
    make_cyl("Fan_Downrod", (fx, fy, CEIL-0.12), 0.025, 0.24, P.METAL_BLACK, segments=6)
    make_cyl("Fan_Hub", (fx, fy, CEIL-0.28), 0.10, 0.10, P.METAL_BLACK, segments=10)
    make_tube("Fan_Pull_Chain", [(fx+0.04, fy, CEIL-0.33), (fx+0.05, fy, CEIL-0.62)], 0.003, (0.70, 0.70, 0.68, 1.0), segments=4)
    make_lathe("Fan_Pull_Bead", (fx+0.05, fy, CEIL-0.66), [(0.0, 0.0), (0.012, 0.005), (0.012, 0.03), (0.0, 0.035)], COL_WOOD, segments=6)
    for bi, (dx, dy) in enumerate([(0.50, 0.0), (-0.50, 0.0), (0.0, 0.50), (0.0, -0.50)]):
        make_box(f"Fan_Blade_{bi}", (fx+dx, fy+dy, CEIL-0.30),
                 (0.92 if dy == 0.0 else 0.20, 0.20 if dy == 0.0 else 0.92, 0.025),   # roots in the hub
                 (0.40, 0.30, 0.22, 1.0))


def build_dressing():
    """Side table by the rocker, doormat, potted plant, firewood,
    hanging planter (EAST side — the old comment said SW and lied)."""
    cy = ROOM_D/2.0
    COL_TERRA = (0.66, 0.40, 0.26, 1.0); COL_LEAF = (0.36, 0.48, 0.30, 1.0)
    # THE SMALL TABLE BESIDE HER (draft 4: "the wicker chair with the second
    # pot of coffee on the small table beside her and the cordless on the
    # table too", ch22) — at the wicker's west arm; it stood by the rocker
    tx0, cy = 0.46, ROOM_D - 0.70
    make_cyl("SideTbl_Top", (tx0, cy, 0.44), 0.28, 0.04, COL_WOOD, segments=16)
    make_lathe("SideTbl_Col", (tx0, cy, 0.04), [(0.06, 0.0), (0.045, 0.04), (0.035, 0.14), (0.05, 0.22), (0.035, 0.30), (0.05, 0.38)], COL_WOOD, segments=10)
    # three legs splayed out from the column's foot (draft 3)
    for li in range(3):
        ang = li * (2.0 * math.pi / 3.0)
        make_rot_box(f"SideTbl_Leg_{li}", (tx0 + math.cos(ang) * 0.12, cy + math.sin(ang) * 0.12, 0.05),
                     (0.24, 0.035, 0.03), COL_WOOD, yaw=ang, pitch=-0.35)
    make_cyl("Mug_Body", (tx0 + 0.10, cy - 0.05, 0.505), 0.045, 0.09, (0.82, 0.36, 0.24, 1.0), segments=12)
    make_cyl("Mug_Handle", (tx0 + 0.16, cy - 0.05, 0.535), 0.02, 0.03, (0.82, 0.36, 0.24, 1.0), axis='X', segments=8)
    make_box("Newspaper", (tx0 - 0.02, cy - 0.16, 0.475), (0.20, 0.14, 0.02), (0.80, 0.78, 0.72, 1.0))
    # the second pot: a glass carafe on its trivet
    make_cyl("Coffee_Pot_Trivet", (tx0 - 0.14, cy + 0.12, 0.464), 0.08, 0.008, (0.30, 0.24, 0.18, 1.0), segments=10)
    make_lathe("Coffee_Pot", (tx0 - 0.14, cy + 0.12, 0.468), [(0.0, 0.0), (0.07, 0.0), (0.075, 0.05), (0.06, 0.12), (0.035, 0.15), (0.04, 0.17), (0.0, 0.17)], (0.42, 0.26, 0.16, 1.0), segments=12)
    make_cyl("Coffee_Pot_Lid", (tx0 - 0.14, cy + 0.12, 0.645), 0.042, 0.012, P.METAL_BLACK, segments=10)
    make_box("Doormat", (0.0, 0.55, 0.012), (0.90, 0.55, 0.02), (0.34, 0.26, 0.18, 1.0))
    make_floor_plant("Plant", (ROOM_W/2.0 - 0.55, ROOM_D - 0.6, 0.0),
                     palette={"leaf": COL_LEAF, "pot": COL_TERRA})
    for row in range(3):
        for col in range(4):
            make_cyl(f"Firewood_{row}_{col}",
                     (ROOM_W/2.0 - 0.38, 0.7 + col * 0.16, 0.072 + row * 0.15),   # the bottom row on the deck (was 5 cm up)
                     0.072, 0.5, (0.40, 0.28, 0.18, 1.0), axis='X', segments=8)
    make_cyl("Hanger_Cord", (1.5, cy - 0.5, CEIL - 0.35), 0.004, 0.70, P.METAL_BLACK)
    make_cyl("Hanger_Pot", (1.5, cy - 0.5, CEIL - 0.78), 0.14, 0.14, COL_TERRA, segments=12)
    for li in range(6):
        ang = li * (2.0 * math.pi / 6.0)
        make_cyl(f"Hanger_Leaf_{li}", (1.5 + math.cos(ang) * 0.17, cy - 0.5 + math.sin(ang) * 0.17, CEIL - 0.66),
                 0.03, 0.12, COL_LEAF)


def build_crow_2026_08():
    """THE CROW (shot_marker_audit --props, 2026-08-12): cued 12+
    times across vol 7 and never modeled anywhere. It waits on the
    Millers' porch rail — the bird the prose keeps cutting to.
    Rail_Top runs at z=1.00, y=0.10.
    """
    from _props.creatures import make_crow
    make_crow("Crow", -1.15, 0.10, 1.03, facing=-1.0)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Four distinct cues from the vol7 cabin chapters this porch
    doubles for. The house door existed but as "HouseDoor" — one
    unsplit token the cue matcher cannot see; renamed House_Door.
    Built:

    - THE CIGARETTE ("He put the cigarette out in the small tin
      Tem kept on the porch"): a spent butt resting across the
      Smokers_Tin's rim.
    - THE BOWLS (ch20-21: the four at the milk crate): a milk
      crate on the porch's east side with four spiral-rim cedar
      bowls — the same bowl grammar as the bakery's.
    - THE TRUCK ("an older Toyota that had belonged to Finn's
      grandfather"): on a gravel turnaround in the yard, nose
      toward the porch, headlights faced where the prose aims
      them.
    """
    cedar = (0.55, 0.38, 0.26, 1.0)
    cedar_dk = (0.44, 0.30, 0.20, 1.0)
    # ── THE CIGARETTE · across the tin's rim (rim z 1.065) ──
    make_cyl("Cigarette_Butt", (-2.20, 0.10, 1.072), 0.006, 0.050,
             (0.90, 0.88, 0.82, 1.0), axis='X', segments=6)
    # ── THE BOWLS · milk crate, porch east ──
    make_box("Milk_Crate", (2.0, 1.3, 0.14), (0.38, 0.38, 0.28),
             (0.72, 0.30, 0.24, 1.0))
    for bi2, (bx3, by3) in enumerate(((1.912, 1.212), (2.088, 1.212),
                                      (1.912, 1.388), (2.088, 1.388))):
        make_cyl(f"Cedar_Bowl_{bi2}", (bx3, by3, 0.3075), 0.085, 0.055,
                 cedar, segments=12)
        make_cyl(f"Cedar_Bowl_Rim_{bi2}", (bx3, by3, 0.3375), 0.068, 0.005,
                 cedar_dk, segments=12)
    # ── THE TRUCK · gravel turnaround, yard (grade -0.44) ──
    make_box("Gravel_Turnaround", (-2.2, -5.0, -0.415), (4.20, 3.20, 0.05),
             (0.55, 0.52, 0.47, 1.0))
    # draft 3: the pickup from the vehicle kit (profile body, lathed
    # wheels, lights, grille, mirrors), nose toward the porch along Y,
    # standing on the gravel at grade
    from _props.vehicles import make_car
    make_car("Finn_Truck", -2.2, -4.9, 4.6, (0.44, 0.48, 0.42, 1.0), pickup=True, along="Y", z0=-0.39)


def build_draft3_2026_09():
    """DRAFT 3 (2026-09-18, lore/_VISUAL_PROGRAM.md §3; the porch carries
    12 placements across vols 6 and 7). What the ledger called draft 2
    was props on a plane. This pass: WEAR (the porch's three
    destinations worn into the boards — house door, the rocker, the
    screen door; the runners' pale arcs; the cup rings; the mat's
    scuff; bark litter by the stack; a patched screen), D3 (the porch
    light's switch beside the house door, the fan's pull chain, the
    hose bib and its coiled hose), and D5 (a wire fence down both
    property lines, a treeline past the yard so the screens never look
    at a world edge).
    """
    from _props.detail import make_traffic_wear, make_floor_stain, make_scuff_band, make_light_switch, make_wire_fence, make_far_bands
    floor_dk = (0.36, 0.25, 0.16, 1.0)
    floor_pale = (0.50, 0.38, 0.27, 1.0)
    cy = ROOM_D / 2.0
    # ── WEAR ──
    make_traffic_wear("Wear_Path_Entry_A", [(-0.9, 3.6), (-1.3, 2.6), (-1.5, 2.3)], width=0.45, tint=floor_dk)
    make_traffic_wear("Wear_Path_B", [(-1.3, 1.6), (-0.6, 0.9), (0.0, 0.5)], width=0.42, tint=floor_dk)
    make_traffic_wear("Wear_Path_Entry_C", [(-0.6, 3.6), (0.4, 3.5), (1.0, 3.35)], width=0.36, tint=floor_dk)
    for ri, rx in enumerate((-1.72, -1.28)):
        make_box(f"Wear_Arc_{ri}", (rx, cy, 0.006), (0.06, 0.95, 0.004), floor_pale)
    make_cyl("Wear_CupRing_A", (1.20 - 0.34, ROOM_D - 0.65 + 0.12, 0.626), 0.040, 0.003, (0.42, 0.30, 0.18, 1.0), segments=10)
    make_cyl("Wear_CupRing_B", (0.56, ROOM_D - 0.58, 0.462), 0.045, 0.003, (0.42, 0.30, 0.18, 1.0), segments=10)
    make_scuff_band("Wear_Scuff_Threshold", (0.0, 0.29), 0.80, axis='X', height=0.03, band_z=0.02, tint=(0.26, 0.19, 0.13, 1.0))
    for bi, (bx, by) in enumerate(((2.45, 0.62), (2.30, 0.95), (2.52, 1.20), (2.36, 1.42))):
        make_rot_box(f"Bark_Litter_{bi}", (bx, by, 0.006), (0.05, 0.03, 0.01), (0.28, 0.19, 0.12, 1.0), yaw=0.7 * bi)
    make_box("Patch_Mesh_E", (ROOM_W / 2.0 + 0.012, 1.40, 1.50), (0.006, 0.30, 0.25), (0.50, 0.50, 0.46, 0.45))
    make_floor_stain("Wear_Ring_Corner", (ROOM_W / 2.0 - 0.55, ROOM_D - 0.6), radius=0.24, tint=(0.38, 0.27, 0.18, 1.0), segments=10)
    # ── D3 ──
    make_light_switch("Switch_1", (-0.25, ROOM_D), axis='X', face_sign=-1, z=1.20, aged=True)
    make_cyl("Hose_Bib", (2.50, ROOM_D - 0.10, 0.45), 0.02, 0.12, (0.62, 0.60, 0.56, 1.0), axis='Y', segments=6)
    make_lathe("Hose_Bib_Handle", (2.50, ROOM_D - 0.18, 0.45), [(0.0, 0.0), (0.03, 0.0), (0.03, 0.008), (0.0, 0.008)], (0.70, 0.30, 0.24, 1.0), segments=8)
    hose = []
    for k in range(25):
        ang = k / 24.0 * 3.0 * 2.0 * math.pi
        hose.append((2.50 + 0.20 * math.cos(ang), ROOM_D - 0.42 + 0.20 * math.sin(ang), 0.02 + 0.03 * (k / 24.0)))
    make_tube("Hose_Coil", hose, 0.012, (0.24, 0.40, 0.26, 1.0), segments=6)
    # ── D5 · the property lines and the treeline ──
    for sgn in (-1, 1):
        make_wire_fence("Fence_%s" % ("W" if sgn < 0 else "E"), sgn * 8.0, -9.5, 0.2, h=1.2, post_every=3.2, wires=3)
    make_far_bands("Far", (0.30, 0.40, 0.24, 1.0), [(14.0, 16.0, 3.2, 0.85), (23.0, 22.0, 5.0, 0.65)], sides="S", cy=0.0)



def build_bianca_night_2026_10():
    """BIANCA AT 1:15 AM (2026-10-10; vol6 ch22 "Sunday" — the sweep: her back-
    porch scene played in the kitchen). "Bianca is on the back porch with the
    cordless on the patio table beside her. She is not, this hour, on the line
    with anyone." The cordless handset, face-up on the side table's top by the
    rocker, its antenna stub."""
    cy = ROOM_D - 0.70          # (draft 4) the table is at the wicker's arm
    # (pass 456) a handset — earpiece, lit screen, twelve keys, the antenna —
    # not a cream bar with a grey patch ("She sits with the cordless in her hand")
    from _props.objects import make_cordless
    make_cordless("Cordless_Phone", 0.60, cy + 0.08, 0.46, yaw=0.35)

def build_don_geller_2026_11():
    """DON'S PORCH, ACROSS THE CUL-DE-SAC (pass 424). Bianca's Saturday: "Don's
    porch, across the cul-de-sac, in the morning light" (ch22_bianca n131),
    "Don's porch is, by nine twenty-two, in full sun" (n152) — the porch light
    she has been "making a relationship out of … for nineteen years" (n154).
    The morning view looks east across the porch; past the east fence was
    nothing. Now: the ground goes on, the cul-de-sac's bulb with its street
    running off south (curb and walk round it, _props.streets), and the
    Geller house facing back across the bulb (no garage, as on Meadowlark
    Circle), its porch light beside the door. (Canon knot for Andy: ch21_porch
    puts Bianca "two miles away" from Don; ch17 and ch22 have her watching his
    porch across the cul-de-sac. The set follows the porch chapters.)"""
    from _props.buildings import make_ranch_house
    from _props.streets import EdgePath, line_path, arc_path, join_paths, make_street_edge, make_flat_polygon
    gz = -0.44                                   # the yard's grade
    asphalt = (0.30, 0.30, 0.31, 1.0); concrete = (0.62, 0.61, 0.58, 1.0)
    make_box("East_Ground", (26.0, -14.0, gz - 0.025), (36.0, 52.0, 0.05), COL_GRASS)
    # the bulb (centre 16.5, -4, r 6.5) and the street off it to the south
    bx, by, br, hw = 16.5, -4.0, 6.5, 3.0
    a = math.degrees(math.asin(hw / br))                # where the street's edges meet the circle
    y_meet = by - math.sqrt(br * br - hw * hw)
    bulb = arc_path((bx, by), br, -90.0 + a, 270.0 - a, step_deg=4.0)        # counter-clockwise from the street's east edge
    road_y0 = -40.0
    outline = join_paths(line_path((bx + hw, road_y0), (bx + hw, y_meet)), bulb, line_path((bx - hw, y_meet), (bx - hw, road_y0)))
    make_flat_polygon("Culdesac_Asphalt", outline, gz + 0.012, gz - 0.03, asphalt)
    # the curb and walk round it, outward on the right walking counter-clockwise
    from _props import streets as _st
    _st.make_street_edge("Culdesac", EdgePath(outline, out_right=True), (), curb_top=gz + 0.012 + 0.10,
                         walk_top=gz + 0.012 + 0.08, base=gz - 0.03, walk_col=concrete)
    # the Geller house at the bulb's east end, facing back across it — the
    # kit builds at z 0; the yard's grade is 44 cm down, so its geometry
    # calls are lowered for the call
    import _props.buildings as _bld
    hx, hy = 32.0, by
    saved = {}
    def _dz(f, path=False):
        if path:
            return lambda name, pts, *a_, **k_: f(name, [(q[0], q[1], q[2] + gz) for q in pts], *a_, **k_)
        return lambda name, c, *a_, **k_: f(name, (c[0], c[1], c[2] + gz), *a_, **k_)
    for n in ("make_box", "make_cyl", "make_chamfer_box", "make_prism", "make_lathe"):
        saved[n] = getattr(_bld, n); setattr(_bld, n, _dz(saved[n]))
    saved["make_tube"] = _bld.make_tube; _bld.make_tube = _dz(saved["make_tube"], path=True)
    try:
        make_ranch_house("Geller", hx, hy, "-X", (0.72, 0.68, 0.60, 1.0), (0.34, 0.30, 0.28, 1.0), w=10.0, d=8.0, h=2.8,
                         garage=False, lit=(False, False, False), porch=True, shrubs=True)
    finally:
        for n, f in saved.items():
            setattr(_bld, n, f)
    fx = hx - 4.0                                     # its front wall
    make_box("Geller_Lawn", ((24.6 + fx) / 2.0, hy, gz + 0.006), (fx - 24.6, 14.0, 0.012), COL_GRASS)
    make_box("Geller_Front_Walk", ((24.6 + fx) / 2.0, hy, gz + 0.04), (fx - 24.6, 1.2, 0.08), concrete)
    # the porch light Bianca watches, beside the door
    make_box("Dons_Porch_Light_Bracket", (fx - 0.03, hy + 0.80, gz + 2.26), (0.06, 0.06, 0.06), (0.20, 0.20, 0.22, 1.0))
    make_box("Dons_Porch_Light", (fx - 0.09, hy + 0.80, gz + 2.12), (0.12, 0.14, 0.22), (0.96, 0.90, 0.72, 1.0))
    make_cyl("Geller_Mailbox_Post", (24.2, hy - 1.6, gz + 0.55), 0.05, 1.10, (0.30, 0.30, 0.32, 1.0), segments=6)
    make_box("Geller_Mailbox", (24.2, hy - 1.6, gz + 1.20), (0.48, 0.22, 0.24), (0.22, 0.26, 0.34, 1.0))


def main():
    clear_scene()
    build_shell()
    build_railing()
    build_chairs()
    build_doors()
    build_yard()
    build_porchlamp()
    build_dressing()
    build_crow_2026_08()
    build_hero_props_2026_09()
    build_draft3_2026_09()
    build_bianca_night_2026_10()
    build_don_geller_2026_11()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/miller_back_porch.glb"))
    print(f"\n[build_miller_back_porch] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
