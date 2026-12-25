"""pit_stop_interior — the Pit Stop DINER (vol6), front + kitchen.

2026-08-03 tail-wave RE-THEME. The old build here was a convenience
store — aisles, coolers, a lottery rack — but every vol6 scene set
in this locale is a DINER: Ben works the grill line (ch2, ch6), the
pass-through with a sightline to the grill (ch4), the back corner
booth "three from the kitchen, with a window" (ch7), the milk crate
by the walk-in that Jesse sits on (ch4), waitress service (ch7),
the back office door (ch4). Rebuilt to match the prose:

- Front of house: booth row along the W window wall with the BACK
  CORNER booth at SW (window + sightline to the pass-through),
  lunch counter + stools, two square 4-tops, register, pie case,
  waitress station.
- Partition at y=6.0 with the PASS-THROUGH (sill + ticket rail +
  service bell), the swing door, and a menu board above.
- Kitchen: flat-top grill + vent hood on the N wall, fryer, prep
  line, the WALK-IN cooler at the W end with the milk crate beside
  its door, the OFFICE door in the E wall, and the N kitchen
  window Ben catalogues parking-lot cars through.

Room: door/S wall at blender y=0, extends +Y; interior lands at
godot -Z. Footprint 11.0 x 11.0, ceiling 3.0.

KITCHEN DRAFT 2 (2026-10-09, the overnight run; CLAUDE.md "build big"):
the kitchen was a 3 m galley behind the partition — grill, fryer, one
prep table, washed out under a white key, and the grill insert framed
the backsplash. The building now runs 2 m further north (kitchen
y 6.1..10.9) and the kitchen is a working line:
  - the COOK LINE on the N wall under one long hood (range, flat-top on
    a chef base, two-well fryer, lowboy), hood lights, a ticket rail on
    the hood lip, the anti-fatigue mat;
  - Ben's WINDOW to the line's left, a hand sink under it — he glances
    left from the flat-top to catalogue the back lot (the dumpster
    enclosure out there: "Dumpster at two-fifteen");
  - a plating ISLAND mid-kitchen (Ben's phone face-up on it), the pass
    counter + heat lamp on the kitchen side of the pass-through;
  - dry storage + a speed rack by the walk-in; the DISH PIT on the E
    wall past the office door; paper-goods shelving on the N wall;
  - quarry-tile floor, sage FRP to 2 m, so the kitchen stops reading
    as one white field.
KITCHEN DRAFT 3 (2026-12-24, the splat pass: the set a painter paints from
twelve angles and the camera then walks through). Same plan, same cooks:
  - HOLES: the entry was a 0.89 m glass door alone in a 2.0 m gap (now a
    storefront: posts, sidelights, transom); the swing door hung 17 cm in
    front of its wall with a slit beside it (now a steel frame, the leaf
    propped open into the kitchen on its wedge); the walk-in stood 10 cm
    off the partition; every window has a pane where two loose 4 mm sticks
    hung.
  - THE LINE with real shapes: burners and grates, the flat-top's rail,
    splashes and knobs, chef-base drawers, a fryer with sunk wells and wire
    baskets, the cold rail, a shelf and tools flat on the backsplash; a
    HOOD hollow underneath (baffles, caged lamps, suppression pipe), duct
    and make-up air over it; tickets lie ON the rails' steel, none in the air.
  - ROUND THE ROOM: the walk-in's door, latch, thermometer and roof unit;
    crates that are crates; hooks with aprons by the crates and by the swing
    door; a prep bench (mixer, slicer, toaster); an open plate cabinet under
    the pass; the dish pit with three bowls and a pre-rinse; mop, broom and
    bucket; pipes, breaker panel, pull station; 30 cm quarry tile, FRP bars.
  - THE DINING ROOM as the kitchen sees it: padded booths, lathe-turned
    stools, a counter with two faces, brewer, urn, pie case of glass,
    wainscot, framed views, washroom door.
  - THE STATE HIGHWAY past the front windows (build_front_street_2026_12):
    five lanes, shops with depth and lots, trees, roofs, two treelines. The
    brown slab in the traffic lanes became the building across, its sign on
    its fascia at (-2.0, -35.76, 4.14).
  - WHO SEES IT: the kitchen's own views (pit_stop_kitchen, _phone, _ten; see
    main). The dining room's views and the back lot keep draft 2's building,
    part for part: functions without _k3 are theirs, those with _k3 the
    kitchen's. To give the dining room its new self, move its views from
    OTHER_VIEWS to KITCHEN_VIEWS and look at their close-ups again.
Draft 4 targets: steam and smoke over the flat-top; the office door open
on a lit office corner (needs the building to be wider on its E side, which
the back lot sees); the washroom hall; the Coin Wash next door (vol6 ch7)
out of the W windows; the Louisiana pickup where Ben's N window can see it
(ch2); a wet-look pass on the dish pit floor.
"""
import math, os, random, sys
# AUDIT: real kits
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.furniture import make_table, make_chair
from _props.objects import make_smartphone
from _props import palette as P
from _props.vehicles import make_car
from _props.geometry import (make_blob, make_lathe, clear_scene, make_box, make_cyl, make_tube, export_glb, make_rot_box, make_prism,
                             make_wedge, make_gable, make_taper_cyl, make_soft_box, join_named, join_stock)
from _props.stage_kit import bx, flat, shade, window
from _props.stage_kit_b import loft
from _props.views import make_view
from _props.structure import make_frame_ring,  make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.store_fixtures import (make_counter, make_counter_bullnose, make_register,
                                   make_credit_card_terminal)
from _props.food_service import (make_coffee_pots, make_donut_display,
                                 make_paper_cup_stack, make_sugar_creamer_caddy)
from _props.cleaning import make_trash_can
from _props.decor import make_wall_clock, make_faded_poster, make_calendar, make_fire_extinguisher
from _props.safety import (make_smoke_detector, make_hvac_vent,
                           make_fluorescent_tube_fixture)
from _props.detail import (make_traffic_wear, make_floor_stain, make_scuff_band,
                           make_wall_tint_band, make_threshold, make_wall_outlet,
                           make_light_switch, make_cord_run, make_thermostat,
                           make_corner_guard)

ROOM_W = 11.0; ROOM_D = 11.0; CEIL = 3.0   # kitchen deepened 2.0 m (2026-10-09: it was a 3 m galley)
PART_Y = 6.0          # FOH/kitchen partition
PAL_WALL = {"wall": (0.90, 0.87, 0.80, 1.0), "baseboard": (0.40, 0.34, 0.30, 1.0)}
COL_FLOOR = (0.80, 0.78, 0.72, 1.0); COL_SEAM = (0.44, 0.42, 0.38, 1.0)
COL_WOOD = (0.52, 0.40, 0.28, 1.0)
COL_BOOTH = (0.62, 0.26, 0.22, 1.0)       # oxblood vinyl
COL_TABLETOP = (0.82, 0.78, 0.68, 1.0)    # worn formica
COL_STEEL = (0.68, 0.70, 0.72, 1.0)
COL_STEEL_DK = (0.46, 0.48, 0.50, 1.0)
COL_GLASS = (0.62, 0.72, 0.76, 0.6)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # (2026-10-07) Wall_W out of the loop: its window is cut
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=+1, openings=[(1.55, 1.60, 1.54, 1.40), (3.55, 1.60, 1.54, 1.40)])
    make_wall("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',   # cut 2026-10-07: its window was a pane on a solid wall
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(-3.2, 1.65, 1.40, 1.10), (4.70, 1.05, 0.95, 2.10)])   # (pass 65) the back door, E end
    # South wall with a centred entry-door gap.
    make_wall_with_openings("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL,   # cut 2026-10-07: its window was a pane on a solid wall
              axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-3.18, 1.60, 1.96, 1.50)])
    make_wall_with_openings("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL,   # cut 2026-10-07: its window was a pane on a solid wall
              axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(3.18, 1.60, 1.96, 1.50)])
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax,
                           ceil_z=CEIL, palette={"wood": COL_WOOD})


def build_windows():
    # Storefront glass either side of the door (S wall, Y-thin).
    # built toward the room (2026-09-23: into the S wall, invisible);
    # 1.96 wide so the SW frame clears the corner booth's back
    for tag, wx in [("SW", -3.18), ("SE", 3.18)]:
        make_window(f"Win_{tag}", (wx, 0.10, 1.60), width=1.96, height=1.50, room_dir=+1, see_through=True, trim=False)   # booths stand against them
    # W wall windows beside the booth row — the lot is out the W
    # glass (hand-built X-thin panes).
    for tag, wy in [("W_Front", 1.55), ("W_Mid", 3.55)]:
        wx = -ROOM_W/2.0 + 0.10
        # (2026-10-07: the "frame" was one solid 1.70 x 1.55 slab — a
        # brown board over the cut; now head, sill and two jambs)
        for fn, fy, fz, fsy, fsz in (("Head", wy, 2.335, 1.70, 0.08), ("Sill", wy, 0.865, 1.70, 0.08),
                                     ("JambS", wy - 0.81, 1.60, 0.08, 1.55), ("JambN", wy + 0.81, 1.60, 0.08, 1.55)):
            make_box(f"Win_{tag}_Frame_{fn}", (wx, fy, fz), (0.06, fsy, fsz), COL_WOOD)
        # (2026-10-07: the wall is cut; the opaque glass box went — the lot is SEEN)
        make_box(f"Win_{tag}_Mullion", (wx+0.02, wy, 1.60), (0.03, 0.05, 1.40), COL_WOOD)
        make_box(f"Win_{tag}_Glint", (wx, wy - 0.40, 1.60), (0.004, 0.03, 1.40), (0.84, 0.88, 0.92, 1.0))   # sill to head
    # Kitchen window on the N wall — Ben catalogues the parking-lot
    # cars through this from the grill (vol6_ch2).
    make_window("Win_Kitchen", (-3.2, ROOM_D-0.10, 1.65), width=1.40, height=1.10, see_through=True)


def _booth(tag, by, corner=False):
    """One W-wall booth: two facing vinyl benches + formica table."""
    bx = -ROOM_W/2.0 + 0.68   # flush with the window frames (2026-09-23: the backs sat 10 cm in the wall, 13 in the frames)
    # (2026-12-21) 1.43 back to back (was 1.54): three booths and the corner one
    # fit the W wall between the S wall and the partition (Part_W, y 5.90)
    for si, (yo, back_yo) in enumerate([(-0.48, -0.665), (0.48, 0.665)]):
        make_box(f"Booth_{tag}_Seat_{si}", (bx, by+yo, 0.44), (1.10, 0.42, 0.10), COL_BOOTH)
        make_box(f"Booth_{tag}_Back_{si}", (bx, by+back_yo, 0.80), (1.10, 0.10, 0.85), COL_BOOTH)
        make_box(f"Booth_{tag}_Base_{si}", (bx, by+yo, 0.20), (1.05, 0.40, 0.38), (0.30, 0.16, 0.14, 1.0))
    make_box(f"Booth_{tag}_Table", (bx+0.10, by, 0.74), (1.30, 0.70, 0.05), COL_TABLETOP)
    make_box(f"Booth_{tag}_TableEdge", (bx+0.10, by, 0.71), (1.32, 0.72, 0.02), (0.50, 0.48, 0.44, 1.0))
    make_cyl(f"Booth_{tag}_Ped", (bx+0.10, by, 0.36), 0.06, 0.70, COL_STEEL_DK, segments=8)
    # Table dress: napkin dispenser + ketchup.
    make_box(f"Booth_{tag}_Napkins", (bx-0.25, by+0.18, 0.82), (0.14, 0.06, 0.12), COL_STEEL)
    make_cyl(f"Booth_{tag}_Ketchup", (bx-0.22, by-0.18, 0.84), 0.035, 0.16, (0.72, 0.14, 0.10, 1.0), segments=8)
    if corner:
        # The back corner booth (vol6_ch7): a water glass + the
        # check folder Lydia leaves without being asked.
        make_cyl(f"Booth_{tag}_WaterGlass", (bx+0.35, by+0.20, 0.82), 0.04, 0.13, (0.80, 0.86, 0.88, 0.7), segments=8)
        make_box(f"Booth_{tag}_CheckFolder", (bx+0.30, by-0.22, 0.775), (0.16, 0.22, 0.015), (0.16, 0.16, 0.18, 1.0))
        # (pass 390) the two coffees (vol 6 ch7: "Eileen orders the egg-white
        # scramble and a coffee. Ben orders the short stack and a coffee";
        # "Lydia arrives with the coffee … Lydia pours"; "She drinks her
        # coffee"). There were none: that close-up looked across the room at
        # the pots behind the pie case. A diner mug on a saucer at each bench
        # (the top's surface is 0.765), Eileen's south. (Parts are named by
        # BENCH: a person's name in a part name is read as that person by the
        # close-up tools — shot_closeup_ben aimed at "…_Ben_Handle".)
        for k, (who, cy_) in enumerate((("S", by - 0.18), ("N", by + 0.18))):
            make_cyl(f"Booth_{tag}_Coffee_{who}_Saucer", (bx + 0.05, cy_, 0.769), 0.075, 0.008, (0.94, 0.92, 0.86, 1.0), segments=14)
            make_cyl(f"Booth_{tag}_Coffee_{who}_Cup", (bx + 0.05, cy_, 0.813), 0.042, 0.08, (0.94, 0.92, 0.86, 1.0), segments=12)
            make_cyl(f"Booth_{tag}_Coffee_{who}_Surface", (bx + 0.05, cy_, 0.8535), 0.036, 0.001, (0.22, 0.13, 0.08, 1.0), segments=12)
            make_box(f"Booth_{tag}_Coffee_{who}_Handle", (bx + 0.05 + 0.050, cy_, 0.815), (0.016, 0.010, 0.045), (0.94, 0.92, 0.86, 1.0))


def build_booths():
    # Booth row down the W wall. The SW one is THE back corner booth
    # — "the corner one, three from the kitchen, with a window"
    # (vol6_ch7); its bench sightline runs N to the pass-through
    # (how Jim Wagner could see the grill in vol6_ch4).
    # (2026-12-20, fit: the booths stood 1.35 apart but each runs 1.54 back to
    # back, so every bench sat through its neighbour's backrest (the corner
    # booth's N bench 10 cm into Booth S). The corner booth stays against the
    # S wall; the row now steps 1.52 north of it: S 2.20->2.37, Mid 3.55->3.89,
    # N 4.90->5.41, the N back still short of the walk-in at y 6.20)
    # (2026-12-21) …but at 5.41 Booth N's back stood 24 cm into the partition
    # (Part_W, y 5.90-6.10; prop_overlap_audit, once the pack-props stubs let it
    # measure this room again). Each booth is 1.43 deep now and the row steps
    # 1.43 from the corner booth: S 2.28, Mid 3.71, N 5.14 (its back at 5.855).
    _booth("N", 5.14)
    _booth("Mid", 3.71)
    _booth("S", 2.28)
    _booth("Back_Corner", 0.85, corner=True)


def build_counter():
    # Lunch counter parallel to the partition, register at the E end.
    ccy = 4.55
    # make_counter's `depth` is X and `length` is Y. This counter's
    # stools, register, pie case and cup stack all spread along X,
    # so it was authored 90 DEGREES ROTATED: a 6m counter running
    # north-south through the pass-through partition and the prep
    # table, with the dining chairs inside its flank. Same bug as
    # the New Orleans bar (2026-08-12).
    top_z = make_counter("Lunch", (1.4, ccy, 0.0), length=0.75, depth=6.0, height=0.95,
                         palette={"formica": (0.74, 0.68, 0.58, 1.0),
                                  "top": COL_TABLETOP,
                                  "kick": (0.30, 0.26, 0.24, 1.0)})
    make_counter_bullnose("Lunch", (1.4, ccy-0.40, top_z), length=6.0,
                          palette={"top": COL_TABLETOP}, axis='X')
    # Stools bolted along the customer side.
    for si in range(6):
        sx = -1.0 + si * 0.96
        make_cyl(f"Stool_{si}_Post", (sx, ccy-0.95, 0.28), 0.05, 0.56, COL_STEEL_DK, segments=8)
        make_cyl(f"Stool_{si}_Seat", (sx, ccy-0.95, 0.60), 0.19, 0.07, COL_BOOTH, segments=10)
    make_register("RegisterMachine", (4.0, ccy+0.05, top_z), operator='+Y')   # (pass 453) the stools are the customers' side (-Y)
    make_credit_card_terminal("CardTerm", (3.4, ccy-0.25, top_z))
    make_donut_display("PieCase", (-0.9, ccy+0.05, top_z))
    make_paper_cup_stack("CupStack", (0.2, ccy+0.10, top_z), count=12)
    make_sugar_creamer_caddy("Caddy", (1.4, ccy-0.15, top_z))
    # Coffee station on the back line between counter and partition.
    bz = make_counter("BackLine", (0.6, PART_Y-0.45, 0.0), length=0.60, depth=3.2, height=0.90,
                      palette={"formica": COL_STEEL_DK, "top": COL_STEEL,
                               "kick": (0.26, 0.26, 0.28, 1.0)})
    make_coffee_pots("CoffeePots", (0.0, PART_Y-0.45, bz), pots=2)


def build_tables():
    # Two square freestanding 4-tops mid-floor (square, not pedestal
    # rounds — seating is staged here in ch7's lunch crowd).
    for tag, tx, ty in [("A", 1.6, 1.6), ("B", 3.6, 2.9)]:
        make_table(f"Table_{tag}", tx, ty, w=0.90, d=0.90, h=0.765, wood=COL_WOOD, top_col=COL_TABLETOP)
        for ci, (cxo, cyo) in enumerate([(0.0, -0.75), (0.0, 0.75)]):
            make_chair(f"Chair_{tag}_{ci}", tx+cxo, ty+cyo, yaw=(3.1416 if cyo > 0 else 0.0), wood=COL_WOOD, w=0.42)


def build_partition():
    # FOH/kitchen partition: pass-through + swing door + menu board.
    # Pass-through opening spans x -0.6..+2.0, sill 1.05, head 1.95.
    make_wall("Part_W", (-3.05, PART_Y, 0), length=4.9, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Part_UnderPass", (0.7, PART_Y, 0.525), (2.6, 0.20, 1.05), PAL_WALL["wall"])
    make_box("Part_AbovePass", (0.7, PART_Y, (1.95+CEIL)/2.0), (2.6, 0.20, CEIL-1.95), PAL_WALL["wall"])
    make_wall("Part_Mid", (2.45, PART_Y, 0), length=0.9, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Part_E", (4.75, PART_Y, 0), length=1.5, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Part_AboveSwing", (3.65, PART_Y, CEIL-0.45), (1.3, 0.20, 0.90), PAL_WALL["wall"])
    # Pass-through dress: stainless sill shelf, ticket rail, and THE
    # BELL (vol6 kitchen rhythm — order up).
    make_box("Pass_Sill", (0.7, PART_Y, 1.08), (2.7, 0.44, 0.05), COL_STEEL)
    make_box("Pass_TicketRail", (0.7, PART_Y-0.08, 1.92), (2.4, 0.03, 0.05), COL_STEEL_DK)
    for ti, tx in enumerate([-0.2, 0.5, 1.2]):
        make_box(f"Pass_Ticket_{ti}", (tx, PART_Y-0.10, 1.82), (0.12, 0.005, 0.16), (0.94, 0.92, 0.84, 1.0))   # clipped IN the rail (2026-09-23: 1.5 cm under it)
    make_cyl("Service_Bell_Base", (1.75, PART_Y-0.16, 1.115), 0.05, 0.02, COL_STEEL_DK, segments=10)
    make_cyl("Service_Bell_Dome", (1.75, PART_Y-0.16, 1.15), 0.045, 0.05, (0.85, 0.80, 0.55, 1.0), segments=10)
    # Swing door, slightly ajar, at x=3.65.
    make_box("Swing_Door", (3.65, PART_Y+0.06, 1.05), (1.05, 0.05, 2.10), (0.58, 0.56, 0.52, 1.0))
    make_box("Swing_Door_Porthole", (3.65, PART_Y+0.03, 1.55), (0.30, 0.03, 0.40), COL_GLASS)
    make_box("Swing_Door_Kick", (3.65, PART_Y+0.09, 0.35), (1.00, 0.02, 0.50), COL_STEEL)
    # Menu board over the pass-through, FOH side.
    make_box("MenuBoard", (0.7, PART_Y-0.12, 2.45), (2.8, 0.04, 0.60), (0.14, 0.14, 0.14, 1.0))
    for mi in range(4):
        make_box(f"MenuBoard_Line_{mi}", (0.7-1.0+mi*0.7, PART_Y-0.145, 2.45),
                 (0.55, 0.005, 0.42), (0.86, 0.84, 0.76, 1.0))


def build_kitchen():
    """KITCHEN DRAFT 2 (2026-10-09). Kitchen y 6.1..10.9 (partition N
    face to N wall face), x -5.4..5.4. See the module docstring."""
    KN, KS, XE, XW = ROOM_D - 0.10, PART_Y + 0.10, ROOM_W / 2.0 - 0.10, -ROOM_W / 2.0 + 0.10
    steel, steel_dk = COL_STEEL, COL_STEEL_DK
    knob = (0.14, 0.14, 0.15, 1.0)
    # ── surfaces: quarry tile floor, sage FRP to 2 m ──
    quarry, grout = (0.50, 0.30, 0.22, 1.0), (0.36, 0.24, 0.19, 1.0)
    make_box("Kitchen_Floor_Quarry", (0.0, (KS + KN) / 2.0, 0.004), (XE - XW, KN - KS, 0.008), quarry)
    gx = XW + 0.6
    while gx < XE - 0.1:
        make_box(f"Kitchen_Floor_Grout_X_{gx:+.1f}", (gx, (KS + KN) / 2.0, 0.009), (0.012, KN - KS, 0.002), grout)
        gx += 0.6
    gy = KS + 0.6
    while gy < KN - 0.1:
        make_box(f"Kitchen_Floor_Grout_Y_{gy:.1f}", (0.0, gy, 0.009), (XE - XW, 0.012, 0.002), grout)
        gy += 0.6
    frp, cap = (0.62, 0.68, 0.58, 1.0), (0.48, 0.52, 0.46, 1.0)
    for nm, x0, x1, z1 in (("N_W", XW, -3.9, 2.0), ("N_Sill", -3.9, -2.5, 1.10), ("N_E", -2.5, 4.225, 2.0), ("N_E2", 5.175, XE, 2.0)):   # (pass 65) a gap at the back door
        make_box(f"Kitchen_FRP_{nm}", ((x0 + x1) / 2.0, KN - 0.005, z1 / 2.0), (x1 - x0, 0.01, z1), frp)
    make_box("Kitchen_FRP_Cap_N", ((XW + 4.225) / 2.0, KN - 0.01, 2.01), (4.225 - XW, 0.02, 0.03), cap)
    make_box("Kitchen_FRP_Cap_N_E", ((5.175 + XE) / 2.0, KN - 0.01, 2.01), (XE - 5.175, 0.02, 0.03), cap)
    make_box("Kitchen_FRP_W", (XW + 0.005, (KS + KN) / 2.0, 1.0), (0.01, KN - KS, 2.0), frp)
    for nm, y0, y1 in (("E_S", KS, 6.85), ("E_N", 7.95, KN)):
        make_box(f"Kitchen_FRP_{nm}", (XE - 0.005, (y0 + y1) / 2.0, 1.0), (0.01, y1 - y0, 2.0), frp)
    for nm, x0, x1, z1 in (("S_W", XW, -0.6, 2.0), ("S_Mid", 2.0, 2.9, 2.0), ("S_E", 4.3, XE, 2.0)):
        make_box(f"Kitchen_FRP_{nm}", ((x0 + x1) / 2.0, KS + 0.005, z1 / 2.0), (x1 - x0, 0.01, z1), frp)

    # ── THE COOK LINE · N wall, under one hood ──
    ly, ld = KN - 0.425, 0.85                       # equipment centre-line, depth
    make_box("Line_Backsplash", (0.25, KN - 0.015, 1.475), (5.5, 0.01, 1.15), steel)
    # six-burner range with its oven
    rx = -1.90
    make_box("Range_Body", (rx, ly, 0.45), (0.90, ld, 0.90), steel)
    make_box("Range_Grate", (rx, ly - 0.03, 0.915), (0.86, 0.76, 0.03), knob)
    for bi in range(6):
        bx_, by_ = rx - 0.27 + (bi % 3) * 0.27, ly - 0.22 + (bi // 3) * 0.36
        make_cyl(f"Range_Burner_{bi}", (bx_, by_, 0.935), 0.09, 0.01, (0.24, 0.22, 0.20, 1.0), segments=10)
    make_cyl("Range_Stockpot", (rx - 0.27, ly + 0.14, 1.09), 0.16, 0.30, steel, segments=14)
    make_cyl("Range_Stockpot_Lid", (rx - 0.27, ly + 0.14, 1.245), 0.165, 0.01, steel_dk, segments=14)
    make_cyl("Range_Saucepan", (rx + 0.27, ly - 0.22, 0.99), 0.10, 0.10, steel_dk, segments=12)
    make_box("Range_Saucepan_Handle", (rx + 0.27, ly - 0.42, 1.02), (0.03, 0.22, 0.02), knob)
    make_box("Range_Oven_Door", (rx, ly - ld / 2.0 - 0.006, 0.42), (0.76, 0.012, 0.50), (0.60, 0.62, 0.64, 1.0))
    make_box("Range_Oven_Handle", (rx, ly - ld / 2.0 - 0.02, 0.62), (0.60, 0.03, 0.025), steel_dk)
    for ki in range(6):
        make_cyl(f"Range_Knob_{ki}", (rx - 0.33 + ki * 0.132, ly - ld / 2.0 - 0.02, 0.80), 0.022, 0.03, knob, segments=8, axis='Y')
    # flat-top griddle on a refrigerated chef base — Ben's station
    gxc = -0.50
    make_box("Grill_ChefBase", (gxc, ly, 0.30), (1.80, ld, 0.60), steel)
    for di, ox in enumerate((-0.45, 0.45)):
        make_box(f"Grill_ChefBase_Drawer_{di}", (gxc + ox, ly - ld / 2.0 - 0.006, 0.30), (0.84, 0.012, 0.50), (0.60, 0.62, 0.64, 1.0))
        make_box(f"Grill_ChefBase_Pull_{di}", (gxc + ox, ly - ld / 2.0 - 0.025, 0.50), (0.50, 0.025, 0.025), steel_dk)
    make_box("Grill_Body", (gxc, ly, 0.78), (1.80, ld, 0.36), steel_dk)
    make_box("Grill_FlatTop", (gxc, ly + 0.025, 0.98), (1.72, 0.70, 0.04), (0.20, 0.20, 0.22, 1.0))
    make_box("Grill_Trough", (gxc, ly - 0.36, 0.97), (1.72, 0.08, 0.04), steel)
    for nm, ox in (("W", -0.89), ("E", 0.89)):
        make_box(f"Grill_Splash_{nm}", (gxc + ox, ly + 0.025, 1.08), (0.02, 0.70, 0.24), steel)
    for ki in range(5):
        make_cyl(f"Grill_Knob_{ki}", (gxc - 0.70 + ki * 0.35, ly - ld / 2.0 - 0.02, 0.86), 0.022, 0.03, knob, segments=8, axis='Y')
    for bi, ox in enumerate((0.25, 0.42)):
        make_cyl(f"Grill_Bun_{bi}", (gxc + ox, ly + 0.15, 1.012), 0.055, 0.025, (0.80, 0.60, 0.34, 1.0), segments=10)
    make_cyl("Grill_Press", (gxc - 0.62, ly + 0.20, 1.02), 0.09, 0.04, knob, segments=10)
    # two-well fryer, baskets on the rail
    fx = 0.85
    make_box("Fryer_Body", (fx, ly, 0.45), (0.80, ld, 0.90), steel)
    for wi, ox in enumerate((-0.20, 0.20)):
        make_box(f"Fryer_Well_{wi}", (fx + ox, ly + 0.02, 0.905), (0.34, 0.55, 0.012), (0.46, 0.34, 0.12, 1.0))
        make_box(f"Fryer_Basket_{wi}", (fx + ox, KN - 0.165, 1.03), (0.30, 0.22, 0.14), (0.30, 0.30, 0.32, 1.0))
    make_box("Fryer_Basket_Rail", (fx, KN - 0.04, 1.10), (0.76, 0.04, 0.03), steel)
    make_box("Fryer_Drain_Door", (fx, ly - ld / 2.0 - 0.006, 0.40), (0.70, 0.012, 0.56), (0.60, 0.62, 0.64, 1.0))
    # lowboy: refrigerated work top with the cut veg and the ticket printer
    lx = 2.10
    make_box("Lowboy_Body", (lx, ly, 0.43), (1.60, ld, 0.86), steel)
    make_box("Lowboy_Top", (lx, ly, 0.875), (1.62, ld + 0.02, 0.03), steel)
    for di, ox in enumerate((-0.40, 0.40)):
        make_box(f"Lowboy_Drawer_{di}", (lx + ox, ly - ld / 2.0 - 0.006, 0.45), (0.74, 0.012, 0.60), (0.60, 0.62, 0.64, 1.0))
        make_box(f"Lowboy_Pull_{di}", (lx + ox, ly - ld / 2.0 - 0.025, 0.70), (0.50, 0.025, 0.025), steel_dk)
    make_box("Lowboy_CuttingBoard", (lx - 0.25, ly - 0.10, 0.90), (0.50, 0.35, 0.02), (0.92, 0.92, 0.88, 1.0))
    make_box("Lowboy_Knife", (lx - 0.20, ly - 0.08, 0.915), (0.26, 0.03, 0.01), steel)
    for pi, (ox, fill) in enumerate(((-0.10, (0.46, 0.66, 0.30, 1.0)), (0.08, (0.80, 0.24, 0.18, 1.0)), (0.26, (0.90, 0.86, 0.74, 1.0)))):
        make_box(f"Lowboy_Bain_{pi}", (lx + ox, KN - 0.18, 0.94), (0.16, 0.26, 0.10), steel)
        make_box(f"Lowboy_Bain_{pi}_Fill", (lx + ox, KN - 0.18, 0.993), (0.14, 0.24, 0.006), fill)
    make_box("Ticket_Printer", (lx + 0.62, KN - 0.20, 0.96), (0.18, 0.20, 0.14), knob)
    make_box("Ticket_Printer_Paper", (lx + 0.62, KN - 0.31, 1.0), (0.08, 0.02, 0.10), (0.94, 0.92, 0.84, 1.0))
    # the hood: canopy, filters, lip, lights, duct to the roof
    make_box("Vent_Hood", (0.25, KN - 0.525, 2.33), (5.6, 1.05, 0.55), steel)
    make_box("Vent_Hood_Filters", (0.25, KN - 0.30, 2.04), (5.4, 0.45, 0.03), (0.36, 0.36, 0.36, 1.0))
    make_box("Vent_Hood_Lip", (0.25, KN - 1.03, 2.00), (5.6, 0.04, 0.12), steel)
    for hi, hx in enumerate((-1.5, 0.3, 2.1)):
        make_box(f"Hood_Light_{hi}", (hx, KN - 0.65, 2.045), (0.30, 0.20, 0.02), (1.0, 0.90, 0.70, 1.0))
    make_box("Vent_Duct", (0.25, KN - 0.45, 2.80), (0.70, 0.60, 0.39), steel_dk)
    # the ticket rail on the hood lip, three tickets riding it
    make_box("Line_TicketRail", (0.0, KN - 1.07, 1.97), (2.4, 0.03, 0.04), steel_dk)
    for ti, tx in enumerate((-0.8, -0.1, 0.5)):
        make_box(f"Line_Ticket_{ti}", (tx, KN - 1.075, 1.875), (0.10, 0.004, 0.16), (0.96, 0.94, 0.86, 1.0))
    make_box("Line_Mat", (0.2, KN - 1.35, 0.018), (4.6, 0.80, 0.016), (0.10, 0.10, 0.11, 1.0))
    # ── Ben's window: a hand sink under it ──
    make_box("Hand_Sink", (-3.2, KN - 0.20, 0.86), (0.45, 0.40, 0.18), steel)
    make_box("Hand_Sink_Bowl", (-3.2, KN - 0.22, 0.952), (0.36, 0.30, 0.006), (0.40, 0.42, 0.44, 1.0))
    make_box("Hand_Sink_Bracket", (-3.2, KN - 0.03, 0.66), (0.30, 0.06, 0.22), steel_dk)
    make_cyl("Hand_Sink_Faucet", (-3.2, KN - 0.04, 1.00), 0.015, 0.10, steel, segments=6)
    make_box("Hand_Sink_Spout", (-3.2, KN - 0.10, 1.045), (0.025, 0.12, 0.02), steel)
    make_box("Hand_Sink_Soap", (-2.92, KN - 0.025, 1.02), (0.08, 0.05, 0.12), (0.90, 0.88, 0.84, 1.0))
    make_box("Hand_Sink_Sign", (-3.62, KN - 0.013, 1.00), (0.18, 0.004, 0.12), (0.92, 0.92, 0.88, 1.0))   # ON the FRP panel (pass 371: it lay inside its 1 cm)
    make_box("Hand_Sink_Sign_Band", (-3.62, KN - 0.0155, 1.035), (0.16, 0.001, 0.03), (0.70, 0.16, 0.14, 1.0))
    # ── W end: the walk-in (door E, the milk crates beside it) ──
    make_box("WalkIn_Body", (-4.55, 7.45, 1.30), (1.70, 2.50, 2.60), (0.60, 0.62, 0.64, 1.0))
    make_box("WalkIn_Door", (-3.68, 7.05, 1.05), (0.06, 0.90, 2.10), steel)
    make_box("WalkIn_Latch", (-3.64, 7.35, 1.05), (0.05, 0.12, 0.10), (0.30, 0.30, 0.32, 1.0))
    make_box("WalkIn_Hinge_T", (-3.66, 6.68, 1.75), (0.04, 0.06, 0.14), steel_dk)
    make_box("WalkIn_Hinge_B", (-3.66, 6.68, 0.45), (0.04, 0.06, 0.14), steel_dk)
    make_box("WalkIn_Condenser", (-4.55, 7.45, 2.75), (0.80, 0.60, 0.30), steel_dk)
    make_box("WalkIn_Thermo", (-3.69, 7.90, 1.60), (0.02, 0.10, 0.10), (0.92, 0.92, 0.88, 1.0))
    make_box("WalkIn_TempLog", (-3.69, 8.25, 1.45), (0.02, 0.22, 0.30), (0.94, 0.92, 0.84, 1.0))
    make_box("Milk_Crate", (-3.35, 6.275, 0.17), (0.35, 0.35, 0.33), (0.72, 0.28, 0.20, 1.0))   # against the partition's N face at 6.1 (2026-09-25: 18 cm off it)
    make_box("Milk_Crate_Rim", (-3.35, 6.45, 0.335), (0.37, 0.37, 0.03), (0.62, 0.22, 0.16, 1.0))
    # dry storage: wire shelving on the W wall N of the walk-in
    sx0, sy0, sy1 = XW + 0.25, 8.95, 10.75
    for pi, (ox, py) in enumerate(((-0.22, sy0 + 0.02), (0.22, sy0 + 0.02), (-0.22, sy1 - 0.02), (0.22, sy1 - 0.02))):
        make_cyl(f"DryShelf_Post_{pi}", (sx0 + ox, py, 0.90), 0.012, 1.80, steel, segments=6)
    for zi, z in enumerate((0.25, 0.75, 1.25, 1.75)):
        make_box(f"DryShelf_{zi}", (sx0, (sy0 + sy1) / 2.0, z), (0.46, sy1 - sy0, 0.02), steel)
        for ci in range(5):
            cy_ = sy0 + 0.20 + ci * 0.34
            if zi == 0:
                make_box(f"Flour_Sack_{ci}", (sx0, cy_, z + 0.13), (0.36, 0.28, 0.24), (0.86, 0.82, 0.72, 1.0))
            elif zi == 3 and ci % 2:
                make_box(f"DryBox_{zi}_{ci}", (sx0, cy_, z + 0.12), (0.30, 0.26, 0.22), (0.66, 0.52, 0.34, 1.0))
            else:
                for k in range(2):
                    make_cyl(f"DryCan_{zi}_{ci}_{k}", (sx0 - 0.09 + k * 0.18, cy_, z + 0.10), 0.08, 0.18,
                             P.SNACK_TINTS[(zi + ci + k) % len(P.SNACK_TINTS)], segments=8)
    # speed rack of sheet pans in the NW corner, by the window
    rkx, rky = -4.20, KN - 0.34
    for pi, (ox, oy) in enumerate(((-0.25, -0.31), (0.25, -0.31), (-0.25, 0.31), (0.25, 0.31))):
        make_cyl(f"SpeedRack_Post_{pi}", (rkx + ox, rky + oy, 0.87), 0.012, 1.74, steel, segments=6)
    for k in range(9):
        make_box(f"SpeedRack_Pan_{k}", (rkx, rky, 0.30 + k * 0.16), (0.46, 0.64, 0.02), (0.70, 0.66, 0.58, 1.0) if k % 3 else steel)
    # ── mid-kitchen: the plating island ──
    ix, iy = 0.65, 8.30
    make_box("Prep_Top", (ix, iy, 0.925), (2.5, 0.76, 0.05), steel)
    make_box("Prep_Undershelf", (ix, iy, 0.25), (2.36, 0.62, 0.03), steel_dk)
    for li, (ox, oy) in enumerate(((-1.20, -0.33), (1.20, -0.33), (-1.20, 0.33), (1.20, 0.33))):
        make_box(f"Prep_Leg_{li}", (ix + ox, iy + oy, 0.45), (0.04, 0.04, 0.90), steel)
    for si, ox in enumerate((0.85, 1.05)):
        make_cyl(f"Prep_Plates_{si}", (ix + ox, iy + 0.12, 1.00), 0.13, 0.10, (0.92, 0.90, 0.86, 1.0), segments=14)
    for bi, (ox, col) in enumerate(((-0.95, (0.74, 0.14, 0.10, 1.0)), (-0.87, (0.90, 0.72, 0.16, 1.0)), (-0.79, (0.94, 0.92, 0.88, 1.0)))):
        make_cyl(f"Prep_Squeeze_{bi}", (ix + ox, iy + 0.25, 1.04), 0.03, 0.18, col, segments=8)
    make_box("Prep_CuttingBoard", (ix - 0.35, iy - 0.05, 0.96), (0.45, 0.32, 0.02), (0.92, 0.92, 0.88, 1.0))
    make_cyl("Prep_Tomato", (ix - 0.30, iy - 0.02, 0.995), 0.04, 0.05, (0.80, 0.22, 0.16, 1.0), segments=8)
    make_cyl("Prep_Wrap_Roll", (ix + 0.30, iy + 0.25, 0.995), 0.04, 0.46, (0.80, 0.84, 0.86, 1.0), segments=8, axis='X')
    for k in range(3):
        make_box(f"Prep_Undershelf_Box_{k}", (ix - 0.8 + k * 0.6, iy, 0.33), (0.40, 0.50, 0.14), (0.66, 0.54, 0.38, 1.0))
    # ── the pass, kitchen side: plating counter, heat lamp, an order up ──
    make_box("Pass_Counter_K", (0.7, KS + 0.35, 0.44), (2.6, 0.70, 0.88), steel)
    make_box("Pass_Counter_K_Top", (0.7, KS + 0.35, 0.89), (2.62, 0.72, 0.02), steel)
    for pi, px in enumerate((0.15, 0.55)):
        make_cyl(f"Pass_Plate_{pi}", (px, KS + 0.30, 0.906), 0.13, 0.012, (0.94, 0.92, 0.88, 1.0), segments=14)
        make_cyl(f"Pass_Plate_{pi}_Burger", (px - 0.03, KS + 0.30, 0.935), 0.065, 0.045, (0.72, 0.50, 0.28, 1.0), segments=10)
        make_box(f"Pass_Plate_{pi}_Fries", (px + 0.07, KS + 0.33, 0.925), (0.08, 0.10, 0.025), (0.90, 0.74, 0.34, 1.0))
    make_box("Pass_HeatLamp", (0.7, KS + 0.10, 1.90), (2.4, 0.20, 0.09), steel_dk)
    make_box("Pass_HeatLamp_Glow", (0.7, KS + 0.10, 1.852), (2.2, 0.14, 0.006), (1.0, 0.48, 0.22, 1.0))
    for bi, bx_ in enumerate((-0.4, 1.8)):
        make_box(f"Pass_HeatLamp_Bracket_{bi}", (bx_, KS + 0.05, 1.97), (0.03, 0.10, 0.06), steel_dk)
    # ── E side: the BACK OFFICE door (vol6_ch4), the dish pit past it ──
    make_box("Office_Door", (ROOM_W/2.0-0.12, 7.4, 1.05), (0.06, 0.95, 2.10), (0.48, 0.38, 0.28, 1.0))
    make_box("Office_Door_Frame", (ROOM_W/2.0-0.10, 7.4, 2.16), (0.08, 1.10, 0.10), COL_WOOD)
    make_cyl("Office_Door_Knob", (ROOM_W/2.0-0.16, 7.05, 1.05), 0.035, 0.04, (0.72, 0.66, 0.40, 1.0), segments=8)
    dy0, dy1 = 8.30, 10.05   # (pass 65) clear of the back door's 0.9 m
    dyc = (dy0 + dy1) / 2.0
    make_box("Dish_Sink_Body", (XE - 0.35, dyc, 0.42), (0.70, dy1 - dy0, 0.84), steel)
    make_box("Dish_Sink_Top", (XE - 0.36, dyc, 0.855), (0.72, dy1 - dy0 + 0.04, 0.03), steel)
    for bi, by_ in enumerate((8.75, 9.20, 9.65)):   # (pass 65) on the shortened sink
        make_box(f"Dish_Sink_Basin_{bi}", (XE - 0.36, by_, 0.873), (0.50, 0.44, 0.006), (0.40, 0.46, 0.50, 1.0))
        make_cyl(f"Dish_Sink_Faucet_{bi}", (XE - 0.03, by_, 1.05), 0.015, 0.36, steel, segments=6)
        make_box(f"Dish_Sink_Spout_{bi}", (XE - 0.14, by_, 1.22), (0.22, 0.025, 0.025), steel)
    make_box("Dish_Backsplash", (XE - 0.015, dyc, 1.085), (0.01, dy1 - dy0 + 0.04, 0.43), steel)
    make_cyl("Dish_Sprayer_Riser", (XE - 0.08, 9.85, 1.32), 0.015, 0.92, steel, segments=6)
    make_tube("Dish_Sprayer_Hose", [(XE - 0.08, 9.85, 1.78), (XE - 0.30, 9.85, 1.70), (XE - 0.36, 9.85, 1.20)], 0.012, knob, segments=5)
    make_box("Dish_Shelf", (XE - 0.20, dyc, 1.75), (0.40, 2.0, 0.03), steel)
    for bi, by_ in enumerate((dyc - 0.70, dyc + 0.70)):
        make_box(f"Dish_Shelf_Bracket_{bi}", (XE - 0.12, by_, 1.66), (0.24, 0.03, 0.15), steel_dk)
    for ri, by_ in enumerate((8.70, 9.20, 9.70)):   # (pass 65) clear of the back door
        make_box(f"Dish_Rack_{ri}", (XE - 0.20, by_, 1.815), (0.38, 0.50, 0.10), (0.30, 0.40, 0.56, 1.0))
    make_box("Bus_Tub", (XE - 0.36, 8.55, 0.93), (0.40, 0.30, 0.12), (0.44, 0.44, 0.46, 1.0))
    make_box("Bus_Tub_Dishes", (XE - 0.36, 8.55, 1.0), (0.32, 0.22, 0.02), (0.90, 0.88, 0.84, 1.0))
    make_box("Floor_Drain", (XE - 0.95, dyc, 0.011), (0.25, 0.25, 0.004), (0.20, 0.20, 0.20, 1.0))
    make_trash_can("Trash_K", (3.15, 8.60, 0.0), branded=False, palette={"body": (0.30, 0.34, 0.30, 1.0)})
    # paper goods shelving on the N wall's E end; the K-class extinguisher
    px0, px1 = 3.25, 4.05   # (pass 65) two columns: the back door is at x 4.225..5.175
    for pi, (ox, oy) in enumerate(((px0 + 0.02, -0.20), (px1 - 0.02, -0.20), (px0 + 0.02, 0.20), (px1 - 0.02, 0.20))):
        make_cyl(f"Paper_Shelf_Post_{pi}", (ox, KN - 0.225 + oy, 0.90), 0.012, 1.80, steel, segments=6)
    for zi, z in enumerate((0.30, 0.85, 1.40)):
        make_box(f"Paper_Shelf_{zi}", ((px0 + px1) / 2.0, KN - 0.225, z), (px1 - px0, 0.44, 0.02), steel)
        for ci in range(2):
            make_box(f"Paper_Goods_{zi}_{ci}", (px0 + 0.22 + ci * 0.38, KN - 0.225, z + 0.13),
                     (0.36, 0.34, 0.24), ((0.86, 0.84, 0.78, 1.0), (0.62, 0.48, 0.32, 1.0), (0.80, 0.80, 0.82, 1.0))[(zi + ci) % 3])
    make_fire_extinguisher("Extinguisher_K", (2.45, KS + 0.11, 0.30), palette={"red": (0.70, 0.72, 0.74, 1.0)})


def build_decor():
    make_wall_clock("Clock", (-2.0, 5.900, CEIL-0.55), frozen_hour=9, frozen_min=18, facing='-Y')
    make_calendar("Calendar_Kitchen", (ROOM_W/2.0-0.11, 8.10, 1.50), axis='Y')   # E wall by the office door (2026-10-09: the hood took the N wall)
    make_faded_poster("Poster_E", (ROOM_W/2.0-0.05 - 0.0535, 2.6, 1.60), into_room=-1)
    make_trash_can("Trash", (4.9, 0.9, 0.0), branded=False,
                   palette={"body": (0.30, 0.30, 0.32, 1.0)})
    make_box("FloorMat", (0.0, 0.7, 0.02), (1.60, 1.00, 0.02), P.RUBBER_MAT)
    # Waitress station against the E wall — coffee refills, pads.
    wz = make_counter("WaitStation", (ROOM_W/2.0-0.45, 3.4, 0.0), length=1.10, depth=0.55, height=0.90,
                      palette={"formica": COL_WOOD, "top": COL_TABLETOP,
                               "kick": (0.30, 0.26, 0.24, 1.0)})
    make_box("WaitStation_Pads", (ROOM_W/2.0-0.45, 3.2, wz+0.02), (0.18, 0.13, 0.03), (0.94, 0.92, 0.84, 1.0))
    make_paper_cup_stack("WaitStation_Cups", (ROOM_W/2.0-0.45, 3.7, wz), count=8)


def build_ceiling_infra():
    # Kitchen keeps commercial fluorescents; FOH gets warm pendants
    # over the booth row and the counter (it's a diner, not a store).
    for j, (fx_, fy_) in enumerate([(-2.6, 7.4), (1.8, 7.4), (-2.6, 9.1), (4.2, 9.4)]):
        make_fluorescent_tube_fixture(f"Fluor_K{j}", (fx_, fy_, CEIL), length=1.60, width=0.36)
    for pi, (px, py) in enumerate([(-4.4, 1.5), (-4.4, 3.6), (0.4, 3.9), (2.4, 3.9), (2.6, 1.7)]):
        make_cyl(f"Pendant_{pi}_Cord", (px, py, CEIL-0.15), 0.015, 0.30, (0.20, 0.20, 0.20, 1.0), segments=6)
        make_cyl(f"Pendant_{pi}_Shade", (px, py, CEIL-0.38), 0.16, 0.16, (0.30, 0.42, 0.30, 1.0), segments=10)
        make_cyl(f"Pendant_{pi}_Bulb", (px, py, CEIL-0.44), 0.05, 0.06, (0.98, 0.92, 0.72, 1.0), segments=8)
    make_smoke_detector("Smoke", (-1.5, 4.5, CEIL))
    make_hvac_vent("HVAC", (3.5, 1.0, CEIL), width=0.80, depth=0.40)


def build_detail_pass_2026_08():
    """D2 surface breakup + D3 infrastructure (set-detail playbook).
    The diner's wear is 30 years of boots: traffic ribbon from the
    door past the counter to the pass-through, kick scuffs, grease
    shadow at the grill, plugged-in everything. D4 (use states) and
    D5 (through-the-windows) are the next passes."""
    wear = (0.70, 0.68, 0.62, 1.0)         # floor darkened ~12%
    scuff = (0.20, 0.17, 0.16, 1.0)
    # D2 · the path feet actually take: door -> counter front ->
    # swing door (L-shaped axis-aligned runs).
    make_traffic_wear("Wear_Main", [(0.0, 0.6), (0.0, 3.6), (3.2, 3.6)],
                      width=0.9, tint=wear)
    make_traffic_wear("Wear_Booths", [(0.0, 1.2), (-3.4, 1.2)],
                      width=0.7, tint=wear)
    make_traffic_wear("Wear_Kitchen", [(3.65, 7.0), (3.65, 7.45), (-1.6, 7.45), (-1.6, 9.0)],
                      width=0.8, floor_z=0.010, tint=(0.44, 0.27, 0.20, 1.0))
    # Stains: grill grease shadow, fryer drips, counter coffee ring.
    make_floor_stain("Stain_Grill", (-0.5, 9.75), radius=0.55, floor_z=0.021,
                     tint=(0.20, 0.18, 0.16, 1.0))
    make_floor_stain("Stain_Fryer", (0.85, 9.80), radius=0.30, floor_z=0.021,
                     tint=(0.24, 0.20, 0.14, 1.0))
    make_floor_stain("Stain_Counter", (1.2, 3.75), radius=0.28, tint=wear)
    # Kick scuffs: counter customer face + swing door + booth bases.
    make_scuff_band("Scuff_Counter", (1.4, 4.169), length=5.6, axis='X',   # on the front, from the floor (2026-09-23: 6 cm off it, 4 cm up)
                    band_z=0.08, tint=scuff)
    make_scuff_band("Scuff_SwingDoor", (3.65, PART_Y+0.13), length=1.0,
                    axis='X', band_z=0.10, tint=scuff)
    # Ceiling-shadow gather at the top of the big walls (proud 5mm).
    make_wall_tint_band("Band_N", (0.0, ROOM_D-0.105, 0.0), length=ROOM_W-0.4,
                        axis='X', band_z=CEIL-0.18, tint=(0.82, 0.79, 0.72, 1.0))
    make_wall_tint_band("Band_W", (-ROOM_W/2.0+0.105, ROOM_D/2.0, 0.0),
                        length=ROOM_D-0.4, axis='Y', band_z=CEIL-0.18,
                        tint=(0.82, 0.79, 0.72, 1.0))
    make_threshold("Threshold_Front", (0.0, 0.10), width=1.9, axis='X')
    # D3 · the room is plugged in.
    make_light_switch("Switch_Front", (1.15, 0.0), axis='X', face_sign=1, aged=True)
    make_wall_outlet("Outlet_Booths", (-ROOM_W/2.0, 2.9), axis='Y', face_sign=1, aged=True)
    make_wall_outlet("Outlet_BackLine", (0.6, PART_Y), axis='X', face_sign=-1, aged=True)
    make_wall_outlet("Outlet_Kitchen", (ROOM_W/2.0, 8.12), axis='Y', face_sign=-1, aged=True, z=1.10)
    make_thermostat("Thermostat", (2.2, PART_Y), axis='X', face_sign=-1)
    # Cords: register + coffee station reach real outlets.
    make_cord_run("Cord_Register", (4.0, 4.85, 0.90), (4.55, 5.45, 0.12))
    make_cord_run("Cord_Coffee", (0.0, PART_Y-0.45, 0.85), (0.6, PART_Y-0.11, 0.30))
    make_corner_guard("CornerGuard_Swing", (2.9, PART_Y-0.12))


def build_use_states_2026_08():
    """D4 · mid-task, not showroom (set-detail playbook). The diner
    is CAUGHT WORKING: the wipe-rag still on the counter, an order
    up on the grill, one table half-bussed, the trash telling the
    truth. D6 (coverage + light) is the next pass."""
    # Counter mid-wipe: the rag where Brenda left it + a customer's
    # half-finished coffee two stools down from the register.
    make_box("Counter_Rag", (0.2, 4.42, 1.005), (0.24, 0.18, 0.02), (0.72, 0.74, 0.70, 1.0))
    make_cyl("Counter_Coffee", (2.4, 4.40, 1.05), 0.04, 0.09, (0.92, 0.90, 0.86, 1.0), segments=8)
    make_cyl("Counter_Coffee_Ring", (2.55, 4.36, 1.0121), 0.05, 0.003, (0.66, 0.60, 0.52, 1.0), segments=8)
    # The grill mid-order: two patties, the spatula resting on the
    # flat-top edge, a side towel over the hood bar.
    for pi, pxo in enumerate([-0.25, 0.05]):
        make_cyl(f"Grill_Patty_{pi}", (-0.6+pxo, 10.45, 1.01), 0.07, 0.02, (0.36, 0.22, 0.14, 1.0), segments=10)
    make_box("Grill_Spatula_Blade", (0.0, 10.30, 1.005), (0.09, 0.11, 0.008), P.METAL_STEEL)
    make_box("Grill_Spatula_Handle", (0.0, 10.15, 1.008), (0.03, 0.22, 0.02), (0.20, 0.20, 0.22, 1.0))   # into the blade, over the trough
    make_box("Hood_Towel", (2.4, 9.835, 1.86), (0.30, 0.03, 0.26), (0.80, 0.80, 0.76, 1.0))   # over the hood's front lip
    # Ticket on the pass-through rail mid-order (one more than the
    # static three — this one's crooked).
    make_box("Pass_Ticket_Live", (1.05, PART_Y-0.10, 1.82), (0.13, 0.005, 0.15), (0.96, 0.94, 0.86, 1.0))   # in the rail
    # Table A half-bussed: two plates stacked, crumpled napkin, one
    # chair shoved out of true.
    make_cyl("TableA_Plate_Stack", (1.45, 1.55, 0.79), 0.11, 0.035, (0.90, 0.88, 0.84, 1.0), segments=10)
    make_box("TableA_Napkin_Crumple", (1.85, 1.70, 0.78), (0.07, 0.06, 0.045), (0.86, 0.86, 0.82, 1.0))
    make_box("TableA_Chair_Shoved_Seat", (1.6, 0.62, 0.45), (0.42, 0.42, 0.05), COL_WOOD)
    make_box("TableA_Chair_Shoved_Back", (1.6, 0.44, 0.72), (0.42, 0.05, 0.50), COL_WOOD)
    # Pie case truth: one slice already out, on a plate beside it.
    make_cyl("Pie_Slice_Plate", (-0.35, 4.65, 1.005), 0.09, 0.015, (0.90, 0.88, 0.84, 1.0), segments=10)
    make_box("Pie_Slice", (-0.35, 4.65, 1.035), (0.09, 0.06, 0.045), (0.78, 0.56, 0.30, 1.0))
    # The trash tells the truth: two crumples NEAR the can.
    for ci, (cxo, cyo) in enumerate([(-0.35, 0.15), (0.28, -0.22)]):
        make_box(f"Trash_Crumple_{ci}", (4.9+cxo, 0.9+cyo, 0.035), (0.07, 0.06, 0.06), (0.88, 0.87, 0.82, 1.0))
    # Second milk crate stacked askew by the walk-in (Jesse's seat
    # has a spare — crates accumulate).
    make_box("Milk_Crate_2", (-3.30, 6.245, 0.50), (0.35, 0.35, 0.33), (0.24, 0.36, 0.62, 1.0))   # stacked on the first, which moved (2026-09-25)
    # Swing-door wedge kicked half under the door.
    make_box("Swing_Door_Wedge", (3.35, PART_Y-0.18, 0.03), (0.10, 0.14, 0.06), (0.52, 0.40, 0.28, 1.0))


def build_beyond_glass_2026_08():
    """D5 · something through every window. W + N glass show the
    PARKING LOT — including the Louisiana pickup that sits in the
    Pit Stop lot with a driver who never enters (Ben's list, item
    2, vol6_ch3). S glass shows the road + the strip across it.
    Cheap silhouette band geometry; fog and glass do the rest."""
    # ── The lot, west of the building (out the booth windows) ──
    make_box("Lot_Asphalt_W", (-9.5, 8.05, -0.02), (7.6, 18.1, 0.04), (0.30, 0.30, 0.32, 1.0))
    # (pass 800) stalls 3.0 m on centre with the cars IN them: the stripes ran
    # under the cars (2.0 / 4.4 / 6.8 against cars at 1.9 / 4.35 / 6.6) and
    # the three stood 0.5-0.7 m apart
    for si, sy in enumerate([-0.1, 2.9, 5.9, 8.9]):
        # (dividers run with the cars, nose-in toward the building: along x)
        make_box(f"Lot_Stripe_W_{si}", (-8.2, sy, 0.005), (5.0, 0.10, 0.01), (0.86, 0.84, 0.78, 1.0))
    # Two parked cars + THE LOUISIANA PICKUP (nose-in, engine cold,
    # driver never enters) framed by the W_Mid booth window.
    # (pass 71, 2026-10-11) the two cars and THE LOUISIANA PICKUP ("a black pickup with
    # Louisiana plates", vol6_ch2 — the driver never enters) as vehicles, nose-in to
    # the building, where the booth windows look at them (they were box silhouettes)
    make_car("Lot_Car_A", -7.95, 1.4, 4.2, (0.32, 0.34, 0.40, 1.0), along="X", background=True)
    make_car("Lot_Car_B", -7.95, 7.4, 4.2, (0.62, 0.60, 0.56, 1.0), along="X", hatch=True, background=True)
    make_car("Lot_LA_Pickup", -8.3, 4.4, 4.8, (0.10, 0.10, 0.11, 1.0), pickup=True, along="X")
    # Lot light pole + far treeline wall (edge-of-set).
    make_cyl("Lot_Pole", (-11.5, 4.5, 3.0), 0.09, 6.0, (0.40, 0.40, 0.42, 1.0), segments=8)
    make_box("Lot_Pole_Head", (-11.2, 4.5, 6.0), (0.7, 0.25, 0.18), (0.30, 0.30, 0.32, 1.0))
    # (2026-10-07: the windows are cut — a 4.4 m slab at 8 m filled them;
    # a field past the lot and a low treeline far enough back for sky)
    make_box("Lot_Field_W", (-23.95, 10.5, -0.03), (21.1, 52.0, 0.04), (0.36, 0.40, 0.26, 1.0))
    make_box("Lot_Treeline_W", (-34.6, 10.5, 1.0), (0.6, 52.0, 2.0), (0.22, 0.28, 0.19, 1.0))
    # ── North strip (out the kitchen window): the lot corner Ben
    # catalogues + the same treeline running behind ──
    # (2026-10-09: the building runs 2 m further N; the back lot with it)
    make_box("Lot_Asphalt_N", (0.65, ROOM_D + 5.6, -0.02), (14.0, 11.0, 0.04), (0.30, 0.30, 0.32, 1.0))   # (pass 65) y 11.1..22.1
    make_box("Lot_Field_N", (-0.15, ROOM_D + 17.6, -0.03), (26.5, 13.0, 0.04), (0.36, 0.40, 0.26, 1.0))   # (pass 65) past the fence at 22.1
    make_box("Lot_Treeline_N", (-2.0, ROOM_D + 24.3, 1.0), (30.0, 0.6, 2.0), (0.22, 0.28, 0.19, 1.0))
    # "Dumpster at two-fifteen": the enclosure out back, framed by Ben's window
    dmx, dmy = -1.0, ROOM_D + 3.0
    make_box("Lot_Dumpster_Body", (dmx, dmy, 0.65), (1.9, 1.1, 1.3), (0.22, 0.36, 0.26, 1.0))
    make_box("Lot_Dumpster_Lid", (dmx, dmy, 1.33), (1.95, 1.15, 0.06), (0.12, 0.12, 0.12, 1.0))
    make_box("Lot_Enclosure_N", (dmx, dmy + 0.85, 0.9), (3.0, 0.2, 1.8), (0.60, 0.58, 0.54, 1.0))
    for nm, ox in (("W", -1.40), ("E", 1.40)):
        make_box(f"Lot_Enclosure_{nm}", (dmx + ox, dmy + 0.10, 0.9), (0.2, 1.3, 1.8), (0.60, 0.58, 0.54, 1.0))
    make_box("Lot_Pallet", (dmx + 2.2, dmy + 0.3, 0.07), (1.2, 1.0, 0.14), (0.58, 0.46, 0.30, 1.0))
    # a sedan nose-in to the back wall, the NexCorp van's empty bay beside it
    cx_, cy_ = -6.6, ROOM_D + 3.6
    make_box("Lot_Car_C_Body", (cx_, cy_, 0.55), (1.75, 4.2, 0.55), (0.56, 0.54, 0.50, 1.0))
    make_box("Lot_Car_C_Cabin", (cx_, cy_ + 0.30, 1.02), (1.6, 2.2, 0.45), (0.56, 0.54, 0.50, 1.0))
    for wx_ in (-0.80, 0.80):
        for wy_ in (-1.45, 1.45):
            make_cyl(f"Lot_Car_C_Wheel_{wx_:+.1f}_{wy_:+.1f}", (cx_ + wx_, cy_ + wy_, 0.30), 0.30, 0.24, (0.10, 0.10, 0.11, 1.0), axis='X', segments=10)
    for si, sx_ in enumerate((-7.8, -5.4, 2.2)):
        make_box(f"Lot_Stripe_N_{si}", (sx_, ROOM_D + 3.4, 0.005), (0.10, 4.4, 0.01), (0.86, 0.84, 0.78, 1.0))
    # ── South: the state-highway strip + the building across it ──
    make_box("Road_S", (0.0, -3.2, -0.02), (16.0, 3.0, 0.04), (0.26, 0.26, 0.28, 1.0))
    make_box("Road_S_Centerline", (0.0, -3.2, 0.005), (14.0, 0.10, 0.01), (0.85, 0.76, 0.30, 1.0))
    make_box("Strip_Across", (1.5, -6.4, 1.7), (10.0, 0.8, 3.4), (0.42, 0.38, 0.34, 1.0))
    make_box("Strip_Across_Sign", (-2.0, -5.94, 3.0), (1.6, 0.12, 0.7), (0.66, 0.58, 0.42, 1.0))   # on the facade (2026-09-23: 4 cm off it)


def build_back_lot_2026_10():
    """THE BACK LOT (pass 65, 2026-10-11): vol6 ch2 Dumpster — a whole
    chapter at the dumpster behind the kitchen, played on the diner's
    interior. "Ben has been off shift for four minutes. He is at the
    dumpster... Jesse leans against the dumpster... slides down the side of
    the dumpster until he is crouched at the base of it... At the back door
    he paused... The screen door slapped shut behind him. Ben stood at the
    dumpster for another minute... crushed the Powerade bottle one more
    time... and walked to his truck."
    The BACK DOOR in the N wall's east end (the steel leaf standing open
    outward, the screen door closed in the opening, the wall-pack light
    over it, the rubber mat, the crates and the bread rack beside it); the
    ENCLOSURE's gates swung open, a second (recycling) dumpster, the grease
    bin, the crushed Powerade bottle, the butt can; BEN'S TRUCK in the
    employee spots; the parapet and the roof units (the hood's exhaust fan,
    the condenser); the pole with its transformer; the slatted fence on the
    lot's north edge. Draft 2 targets: the dumpster's stencil and sliding
    side door; the screen door's spring and the latch; the kitchen's exhaust
    fan over the window; a delivery truck's tire marks; the heat shimmer
    (a mood); the lot at night for the ch4 rain scene if it ever cuts out.
    PASS 366 (2026-11-13): the three prints and the bag lie on the bread
    rack's top tray in this preset (build_prints_2026_09); ch2's print
    inserts had cut indoors. Next: the prints as pictures (the dreadlocked
    woman, the small figure in the hat, the man in the charcoal suit) —
    three hero-art entries for Andy to generate."""
    steel, steel_dk = (0.60, 0.62, 0.64, 1.0), (0.30, 0.31, 0.34, 1.0)
    dmx, dmy = -1.0, ROOM_D + 3.0
    # ── the back door: steel leaf open outward on its W hinge, the screen door shut in the opening ──
    dx = 4.70
    make_box("Back_Door_Frame_Head", (dx, ROOM_D, 2.13), (1.07, 0.24, 0.06), steel_dk)
    for e, nm in ((-1, "W"), (1, "E")):
        make_box(f"Back_Door_Jamb_{nm}", (dx + e * 0.505, ROOM_D, 1.05), (0.06, 0.24, 2.10), steel_dk)
    make_box("Back_Door", (dx - 0.475 + 0.025, ROOM_D + 0.12 + 0.475, 1.05), (0.045, 0.95, 2.10), (0.52, 0.54, 0.50, 1.0))   # open to 90, out
    make_box("Back_Door_Push_Bar", (dx - 0.475 + 0.06, ROOM_D + 0.12 + 0.475, 1.02), (0.03, 0.70, 0.05), steel)
    make_frame_ring("Screen_Door_Frame", (dx, ROOM_D + 0.13, 1.05), (0.95, 0.04, 2.10), (0.42, 0.42, 0.44, 1.0), bar=0.05)
    make_box("Screen_Door_Mesh", (dx, ROOM_D + 0.13, 1.05), (0.85, 0.006, 2.00), (0.16, 0.16, 0.18, 0.35))
    make_box("Screen_Door_Kick", (dx, ROOM_D + 0.125, 0.30), (0.85, 0.02, 0.40), (0.42, 0.42, 0.44, 1.0))
    make_box("Back_Door_Mat", (dx, ROOM_D + 0.70, -0.005), (1.10, 0.80, 0.03), (0.14, 0.14, 0.15, 1.0))
    make_box("Back_Door_Light", (dx, ROOM_D + 0.17, 2.45), (0.26, 0.14, 0.18), (1.0, 0.92, 0.70, 1.0))
    make_box("Back_Door_Light_Hood", (dx, ROOM_D + 0.19, 2.56), (0.30, 0.20, 0.03), steel_dk)
    # milk crates and the bread rack beside the door
    for ci, (cx_, cy_, cz_, col) in enumerate(((3.0, ROOM_D + 0.275, 0.17, (0.68, 0.30, 0.14, 1.0)), (3.0, ROOM_D + 0.275, 0.49, (0.30, 0.40, 0.62, 1.0)), (3.0, ROOM_D + 0.665, 0.17, (0.68, 0.30, 0.14, 1.0)))):
        make_box(f"Milk_Crate_{ci}", (cx_, cy_, cz_), (0.33, 0.33, 0.32), col)
    make_box("Bread_Rack_Base", (2.3, ROOM_D + 0.55, 0.02), (0.70, 0.60, 0.04), steel)
    for pi_, (ox, oy) in enumerate(((-0.32, -0.27), (0.32, -0.27), (-0.32, 0.27), (0.32, 0.27))):
        make_cyl(f"Bread_Rack_Post_{pi_}", (2.3 + ox, ROOM_D + 0.55 + oy, 0.81), 0.012, 1.54, steel, segments=6)
    for zi, z in enumerate((0.45, 0.85, 1.25)):
        make_box(f"Bread_Rack_Tray_{zi}", (2.3, ROOM_D + 0.55, z), (0.66, 0.56, 0.02), steel)
    # ── the enclosure's gates swung open against its sides; a second dumpster; the grease bin ──
    # (the enclosure is three-sided, open to the lot: gates here corralled every closeup)
    make_box("Lot_Dumpster_Skid_W", (dmx - 0.80, dmy, 0.05), (0.10, 1.0, 0.10), (0.12, 0.12, 0.12, 1.0))
    make_box("Lot_Dumpster_Skid_E", (dmx + 0.80, dmy, 0.05), (0.10, 1.0, 0.10), (0.12, 0.12, 0.12, 1.0))
    make_box("Lot_Recycling_Body", (dmx + 3.6, dmy, 0.55), (1.4, 1.0, 1.1), (0.26, 0.34, 0.52, 1.0))
    make_box("Lot_Recycling_Lid", (dmx + 3.6, dmy, 1.13), (1.45, 1.05, 0.06), (0.14, 0.18, 0.30, 1.0))
    # (2026-12-20, fit: the bin stood IN the pallet, 14 cm into its deck; now on top of it: z 0.50->0.64, lid 1.03->1.17)
    make_box("Grease_Bin", (dmx + 2.3, dmy + 0.2, 0.64), (0.80, 0.80, 1.00), (0.20, 0.18, 0.14, 1.0))
    make_box("Grease_Bin_Lid", (dmx + 2.3, dmy + 0.2, 1.17), (0.84, 0.84, 0.06), (0.14, 0.12, 0.10, 1.0))
    make_box("Grease_Bin_Stain", (dmx + 2.3, dmy - 0.5, 0.0015), (0.9, 0.6, 0.003), (0.20, 0.18, 0.14, 1.0))   # (pass 386) on the asphalt, not under it
    # the crushed Powerade bottle by the dumpster's foot; the butt can by the door
    make_cyl("Powerade_Bottle", (dmx + 0.6, dmy - 0.85, 0.03), 0.034, 0.20, (0.30, 0.46, 0.80, 0.8), segments=8, axis='X')
    make_cyl("Butt_Can", (1.7, ROOM_D + 0.30, 0.08), 0.07, 0.16, (0.72, 0.60, 0.42, 1.0), segments=10)
    # ── Ben's truck in the employee spots east of the door ──
    make_car("Pickup_Truck", 3.4, ROOM_D + 6.6, 5.2, (0.40, 0.44, 0.40, 1.0), pickup=True, along="Y")
    make_box("Lot_Stripe_N_3", (5.4, ROOM_D + 6.6, 0.005), (0.10, 5.0, 0.01), (0.86, 0.84, 0.78, 1.0))
    make_box("Lot_Stripe_N_4", (1.4, ROOM_D + 6.6, 0.005), (0.10, 5.0, 0.01), (0.86, 0.84, 0.78, 1.0))
    make_box("Lot_Wheel_Stop_0", (3.4, ROOM_D + 3.9, 0.07), (1.6, 0.18, 0.14), (0.56, 0.55, 0.52, 1.0))
    make_box("Lot_Wheel_Stop_1", (-6.6, ROOM_D + 1.3, 0.07), (1.6, 0.18, 0.14), (0.56, 0.55, 0.52, 1.0))
    # ── the parapet and the roof units ──
    make_box("Parapet_N", (0.0, ROOM_D + 0.05, CEIL + 0.40), (ROOM_W + 0.4, 0.30, 0.60), PAL_WALL["wall"])
    make_box("Parapet_N_Cap", (0.0, ROOM_D + 0.05, CEIL + 0.72), (ROOM_W + 0.5, 0.36, 0.04), steel_dk)
    make_box("Roof_Condenser", (3.6, ROOM_D - 1.6, CEIL + 0.10 + 0.45), (1.10, 1.10, 0.90), (0.62, 0.62, 0.60, 1.0))
    make_cyl("Roof_Condenser_Fan", (3.6, ROOM_D - 1.6, CEIL + 0.10 + 0.905), 0.42, 0.01, (0.20, 0.20, 0.22, 1.0), segments=16)
    make_lathe("Roof_Hood_Fan", (0.25, ROOM_D - 0.9, CEIL + 0.10),
               [(0.45, 0.0), (0.45, 0.25), (0.55, 0.42), (0.50, 0.55), (0.0, 0.55)], (0.52, 0.52, 0.50, 1.0), segments=14)
    make_box("Roof_Vent_Pipe", (-3.2, ROOM_D - 0.6, CEIL + 0.10 + 0.40), (0.14, 0.14, 0.80), steel_dk)
    # ── the pole, the fence on the lot's north edge, what the fence keeps out ──
    make_cyl("Lot_Pole_N", (6.9, ROOM_D + 7.5, 3.6), 0.14, 7.2, (0.38, 0.32, 0.26, 1.0), segments=8)
    make_box("Lot_Pole_N_Crossarm", (6.9, ROOM_D + 7.5, 6.6), (1.60, 0.10, 0.10), (0.38, 0.32, 0.26, 1.0))
    make_cyl("Lot_Pole_N_Transformer", (6.9, ROOM_D + 7.1, 5.6), 0.28, 0.70, (0.40, 0.42, 0.40, 1.0), segments=10)
    fy = ROOM_D + 11.0
    for pi_, px in enumerate([-6.4 + 2.3 * i for i in range(7)]):
        make_cyl(f"Lot_Fence_Post_{pi_}", (px, fy, 0.9), 0.03, 1.8, (0.50, 0.52, 0.54, 1.0), segments=6)
    make_box("Lot_Fence_Rail", (0.5, fy, 1.78), (13.9, 0.03, 0.03), (0.50, 0.52, 0.54, 1.0))
    make_box("Lot_Fence_Slats", (0.5, fy, 0.88), (13.9, 0.02, 1.72), (0.36, 0.40, 0.34, 0.6))
    for bi, (bx, by, br) in enumerate(((-4.0, fy + 2.6, 1.1), (2.6, fy + 3.1, 1.3), (6.8, fy + 2.4, 0.9))):
        make_blob(f"Lot_Scrub_{bi}", (bx, by, -0.03 + br * 0.55), br, (0.28, 0.36, 0.22, 1.0), noise=0.3, seed=50 + bi, squash=0.6)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    The pit_stop_kitchen preset fires five distinct cues; grill and
    the kitchen window existed (markers only). Built here:

    - THE DINER DOOR + BELL ("the bell over the diner door
      chimes"): the centred entry gap had NO DOOR — a glass diner
      door now fills it (stiles, rails, glass, push bar) with the
      brass bell on a bracket at the transom, inside.
    - THE TEN ("Ben ... picks up the ten-dollar bill. On the back
      of it, in pencil: The red light lies. I am sorry. I will
      come back when I can."): flat on the lunch counter where the
      stranger left it, one faint pencil line showing.
    - BEN'S PHONE ("The phone, at 09:18, buzzes."): face-up on the
      prep line.

    Draft note: draft N+1 could swing the door ajar the day the
    pipeline gets rotation, and give the bell its leather strap.
    """
    steel = COL_STEEL
    door_al = (0.55, 0.57, 0.60, 1.0)
    glass = (0.62, 0.72, 0.76, 0.45)
    brass = (0.72, 0.58, 0.28, 1.0)
    # ── THE DINER DOOR · centred gap, south wall ──
    for sgn in (-1, 1):
        make_box(f"Diner_Door_Stile_{'L' if sgn < 0 else 'R'}",
                 (0.42 * sgn, 0.06, 1.02), (0.05, 0.05, 2.04), door_al)
    make_box("Diner_Door_Rail_T", (0.0, 0.06, 2.01), (0.79, 0.05, 0.06), door_al)
    make_box("Diner_Door_Rail_B", (0.0, 0.06, 0.14), (0.79, 0.05, 0.20), door_al)
    make_box("Diner_Door_Glass", (0.0, 0.06, 1.11), (0.79, 0.02, 1.74), glass)
    make_box("Diner_Door_PushBar", (0.0, 0.085, 1.05), (0.70, 0.030, 0.050), steel)
    # The bell over the door, on its bracket at the transom
    make_box("Door_Bell_Bracket", (0.30, 0.14, 2.45), (0.030, 0.080, 0.030), door_al)
    make_cyl("Door_Bell", (0.30, 0.18, 2.41), 0.035, 0.050, brass, segments=8)
    make_cyl("Door_Bell_Clapper", (0.30, 0.18, 2.375), 0.008, 0.020,
             (0.30, 0.26, 0.20, 1.0), segments=6)
    # ── THE TEN (pass 601) · on the BACK BOOTH's table, in the lines that have it there ──
    # It lay "flat on the lunch counter where the stranger left it", in all six
    # chapters this diner is in. The text: Mr. Henderson "walks directly to the back
    # booth by the window ... He leaves a ten-dollar bill on the table" (ch4 n46-49;
    # Ben picks it up, n51) — view pit_stop_kitchen_ten; and three days later Ben
    # "takes the bill out of his front pocket. It has been folded in thirds ... He
    # sets it on the table between them, fold up" (ch7 n39; into her purse, n45) —
    # view pit_stop_back_booth_bill. The booth's table top is at 0.765 (centre 0.74, 0.05
    # thick — a two-decimal listing read 0.76, and the first build put the bill inside it).
    def _bill(tag, cx, cy, top):
        make_box("Ten_Dollar_Bill" + tag, (cx, cy, top + 0.0013), (0.156, 0.066, 0.0015), (0.66, 0.66, 0.58, 1.0))
        make_box("Bill_Pencil_Line" + tag, (cx, cy - 0.012, top + 0.0031), (0.100, 0.006, 0.0005), (0.38, 0.37, 0.36, 1.0))
        # (pass 458) a BANKNOTE: a pale border, the oval, the seal, four corner numerals
        make_box("Ten_Dollar_Bill_Border" + tag, (cx, cy, top + 0.00215), (0.150, 0.060, 0.0004), (0.70, 0.78, 0.66, 1.0))
        make_box("Ten_Dollar_Bill_Field" + tag, (cx, cy, top + 0.00245), (0.140, 0.050, 0.0004), (0.36, 0.52, 0.38, 1.0))
        make_cyl("Ten_Dollar_Bill_Oval" + tag, (cx, cy, top + 0.00285), 0.019, 0.0006, (0.74, 0.80, 0.70, 1.0), segments=12)
        make_cyl("Ten_Dollar_Bill_Seal" + tag, (cx + 0.045, cy, top + 0.00285), 0.008, 0.0006, (0.22, 0.40, 0.26, 1.0), segments=8)
        for _k, (_ux, _uy) in enumerate(((-0.062, 0.018), (0.062, 0.018), (-0.062, -0.018), (0.062, -0.018))):
            make_box(f"Ten_Dollar_Bill_Num_{_k}" + tag, (cx + _ux, cy + _uy, top + 0.00285), (0.010, 0.010, 0.0006), (0.86, 0.90, 0.80, 1.0))
    BT = 0.765
    _bill("__pit_stop_kitchen_ten", -4.75, 0.85, BT)
    # folded in thirds, fold up, the pencil showing on the outer third
    FB = "__pit_stop_back_booth_bill"
    make_box("Ten_Dollar_Bill_Folded" + FB, (-4.72, 0.85, BT + 0.0025), (0.054, 0.066, 0.005), (0.66, 0.66, 0.58, 1.0))
    make_box("Ten_Dollar_Bill_Folded_Face" + FB, (-4.72, 0.85, BT + 0.0052), (0.048, 0.060, 0.0005), (0.80, 0.82, 0.74, 1.0))
    make_box("Ten_Dollar_Bill_Folded_Pencil" + FB, (-4.72, 0.86, BT + 0.0057), (0.036, 0.004, 0.0005), (0.38, 0.37, 0.36, 1.0))
    make_box("Ten_Dollar_Bill_Folded_Pencil_2" + FB, (-4.724, 0.848, BT + 0.0057), (0.028, 0.004, 0.0005), (0.38, 0.37, 0.36, 1.0))
    # ── BEN'S PHONE · on the prep line (top 0.95) — ch6 only (pass 601): "His phone, in the
    # pocket of his apron ... The phone, at 09:18, buzzes. Ben takes it out" (n6-8). It lay
    # here in every chapter; the stand-in stays for that chapter's two `insert phone` lines ──
    make_smartphone("Island_Phone__pit_stop_kitchen_phone", 1.15, 8.12, (0.9555) - 0.0055, state="lock", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab


def build_prints_2026_09():
    """THE PRINTS ("Jesse opens the paper bag. He takes out three
    eight-by-tens. He hands them to Ben.") — in the back lot, where the
    scene plays. (pass 368) The 2026-09 set on the lunch counter indoors is
    gone: it predated the back lot, no line cut to it any more, and it lay
    on the counter in every other Pit Stop scene of the book."""
    # (pass 366) vol6 ch2 plays at the dumpster, and its three `insert prints`
    # cut INDOORS to the lunch counter. In the back lot the prints lie
    # fanned on the bread rack's top tray by the back door ("Ben takes out
    # his phone. He photographs all three"), the bag beside them. Suffixed:
    # the lot's rack is bare in every other view.
    # (pass 368) the roster lays the third print's picture on print 2 and the
    # bag's on the bag's north face (meshy_roster: pit_stop_interior_print /
    # _prints, back-lot view only): print 2 lies square, the bag broad to the lot.
    ry, rz = ROOM_D + 0.55, 1.26
    for pi, (px, yaw) in enumerate(((2.07, 0.10), (2.20, -0.06), (2.33, 0.0))):
        make_rot_box(f"Lot_Print_8x10_{pi}__pit_stop_back_lot", (px, ry + 0.01 * pi, rz + 0.00075 + pi * 0.0016),
                     (0.20, 0.25, 0.0015), (0.30, 0.30, 0.32, 1.0), yaw=yaw)
        make_rot_box(f"Lot_Print_8x10_{pi}_Border__pit_stop_back_lot", (px, ry + 0.01 * pi, rz + 0.0003 + pi * 0.0016),
                     (0.215, 0.265, 0.0006), (0.92, 0.91, 0.88, 1.0), yaw=yaw)
    make_box("Lot_Prints_Paper_Bag__pit_stop_back_lot", (2.52, ry - 0.05, rz + 0.11), (0.16, 0.10, 0.22), (0.72, 0.60, 0.42, 1.0))


# ════════════════════════════════════════════════════════════════
# KITCHEN DRAFT 3 (2026-12-24) · the set as something a painter paints from every side and a camera walks
# through. Short words for shaped parts. A part name with "_Stock_" in it is folded at the export into one mesh
# per fixture (geometry.join_stock); _one() does the same for a thing that must keep its own name.
KN, KS, KE, KW = ROOM_D - 0.10, PART_Y + 0.10, ROOM_W / 2.0 - 0.10, -ROOM_W / 2.0 + 0.10   # the kitchen's four wall faces
ST, ST_LT, ST_MD, ST_DK = (0.68, 0.70, 0.72, 1.0), (0.78, 0.80, 0.81, 1.0), (0.58, 0.60, 0.62, 1.0), (0.44, 0.46, 0.48, 1.0)
IRON, BLACK = (0.17, 0.16, 0.16, 1.0), (0.11, 0.11, 0.12, 1.0)
CHINA, CARD, CARD_DK, TAPE = (0.93, 0.91, 0.86, 1.0), (0.68, 0.54, 0.36, 1.0), (0.58, 0.45, 0.30, 1.0), (0.80, 0.70, 0.50, 1.0)
FRP, FRP_CAP = (0.62, 0.68, 0.58, 1.0), (0.48, 0.52, 0.46, 1.0)
QUARRY, GROUT = (0.50, 0.30, 0.22, 1.0), (0.38, 0.25, 0.19, 1.0)
PANE = (0.66, 0.76, 0.80, 0.16)
ALU = (0.62, 0.64, 0.66, 1.0)



def _one(name, build):
    """run build() and fold everything it made into ONE mesh called `name`"""
    try:
        import bpy
        had = {o.name for o in bpy.data.objects}
    except Exception:
        build(); return
    build()
    join_named(name, [o.name for o in bpy.data.objects if o.name not in had])


def _pull(name, a, b, out, col=ST_DK, r=0.013):
    """a bar handle from a to b standing `out` (x, y, z) off its door, on two posts"""
    f = lambda p: tuple(q + o for q, o in zip(p, out))
    make_tube(name, [a, f(a), f(b), b], r, col, segments=6)


def _knobs(name, xs, y, z, col=IRON):
    for i, x in enumerate(xs):
        make_taper_cyl(f"{name}_Stock_{i}_a", (x, y - 0.012, z), 0.034, 0.030, 0.024, ST_DK, segments=10, axis='Y')
        make_taper_cyl(f"{name}_Stock_{i}_b", (x, y - 0.036, z), 0.022, 0.026, 0.030, col, segments=10, axis='Y')
        make_rot_box(f"{name}_Stock_{i}_c", (x, y - 0.050, z), (0.012, 0.020, 0.046), ST_LT, pitch=0.5 * (i % 3) - 0.4)


def _open_box(name, x0, x1, y0, y1, z0, z1, t, col, inner=None, skip=""):
    """a tray, a pan, a tub: a floor and four sides, open on top"""
    bx(f"{name}_f", x0, x1, y0, y1, z0, z0 + t, inner or col)
    if "S" not in skip: bx(f"{name}_s", x0, x1, y0, y0 + t, z0 + t, z1, col)
    if "N" not in skip: bx(f"{name}_n", x0, x1, y1 - t, y1, z0 + t, z1, col)
    if "W" not in skip: bx(f"{name}_w", x0, x0 + t, y0 + t, y1 - t, z0 + t, z1, col)
    if "E" not in skip: bx(f"{name}_e", x1 - t, x1, y0 + t, y1 - t, z0 + t, z1, col)


def _plates(name, x, y, z, r, n, col=CHINA, seg=14):
    """a stack of n plates (n = 1: one plate, dished); a tall stack shows a rim for every second plate"""
    p, h, m = [(0.0, 0.0), (r * 0.60, 0.0)], 0.014 * n, (n + 1) // 2 if n > 3 else n
    d = h / m
    for i in range(m):
        p += [(r, d * i + d * 0.55), (r, d * i + d * 0.95)] + ([(r * 0.91, d * i + d * 1.05)] if i < m - 1 else [])
    make_lathe(name, (x, y, z), p + [(r * 0.62, h - 0.002), (0.0, h - 0.003)], col, segments=seg)
    return z + h - 0.003


def _mug(name, x, y, z, col=CHINA, down=False):
    a = [(0.0, 0.0), (0.034, 0.0), (0.040, 0.010), (0.041, 0.088), (0.036, 0.090), (0.034, 0.012), (0.0, 0.010)]
    make_lathe(name, (x, y, z), [(0.0, 0.0), (0.041, 0.002), (0.040, 0.080), (0.032, 0.090), (0.0, 0.090)] if down else a, col, segments=9)


def _can(name, x, y, z, r, h, label):
    make_lathe(f"{name}_m", (x, y, z), [(0.0, 0.0), (r, 0.0), (r, h * 0.12), (r * 0.94, h * 0.13), (r * 0.94, h * 0.87), (r, h * 0.88), (r, h), (r * 0.90, h - 0.006), (0.0, h - 0.006)], ST_LT, segments=10)
    make_cyl(f"{name}_l", (x, y, z + h / 2.0), r * 0.97, h * 0.74, label, segments=10)


def _carton(name, x0, x1, y0, y1, z0, z1, col=CARD, front="S", tape=True):
    """a shipping carton: its taped seam over the top and down the front, the flap's edge, a paper label"""
    bx(f"{name}_b", x0, x1, y0, y1, z0, z1, col)
    if not tape: return
    ns = front in "NS"; cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0; k = 0.028
    e = {"S": y0, "N": y1, "W": x0, "E": x1}[front]; o = -0.004 if front in "SW" else 0.004
    if ns:
        bx(f"{name}_t", cx - k, cx + k, y0, y1, z1, z1 + 0.004, TAPE); bx(f"{name}_u", cx - k, cx + k, min(e, e + o), max(e, e + o), z1 - 0.07, z1, TAPE)
        bx(f"{name}_p", x0 + 0.03, x0 + 0.13, min(e, e + o), max(e, e + o), z0 + 0.04, z0 + 0.12, CHINA)
    else:
        bx(f"{name}_t", x0, x1, cy - k, cy + k, z1, z1 + 0.004, TAPE); bx(f"{name}_u", min(e, e + o), max(e, e + o), cy - k, cy + k, z1 - 0.07, z1, TAPE)
        bx(f"{name}_p", min(e, e + o), max(e, e + o), y0 + 0.03, y0 + 0.13, z0 + 0.04, z0 + 0.12, CHINA)


def _tub(name, x0, x1, y0, y1, z0, h, col, lid):
    """a food tub with its lid's thick rim"""
    k = 0.012
    bx(f"{name}_b", x0 + k, x1 - k, y0 + k, y1 - k, z0, z0 + h - 0.02, col)
    bx(f"{name}_l", x0, x1, y0, y1, z0 + h - 0.026, z0 + h, lid)


def _crate(name, x, y, z, col, yaw=0.0):
    """a milk crate, open top up: a rim, a foot, corner posts and a lattice standing out from the solid panel behind it"""
    s, h = 0.33, 0.30; in_ = tuple(c * 0.72 for c in col[:3]) + (1.0,); c, q = math.cos(yaw), math.sin(yaw)
    P = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
    def b(n, u, v, w, su, sv, sw, k): make_rot_box(f"{name}_{n}", P(u, v) + (z + w,), (su, sv, sw), k, yaw=yaw)
    def go():
        b("f", 0, 0, 0.02, s - 0.03, s - 0.03, 0.02, in_)
        for i, (u, v) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
            ns = u == 0; d = s / 2.0
            b(f"p{i}", u * (d - 0.022), v * (d - 0.022), 0.15, (s - 0.05) if ns else 0.014, 0.014 if ns else (s - 0.05), 0.27, in_)
            for j, (w, t) in enumerate(((0.018, 0.036), (0.105, 0.022), (0.175, 0.022), (h - 0.022, 0.044))):
                b(f"r{i}{j}", u * (d - 0.011), v * (d - 0.011), w, s if ns else 0.022, 0.022 if ns else s, t, col)
            for j in (-1, 0, 1):
                b(f"v{i}{j}", u * (d - 0.011) + (j * 0.075 if ns else 0), v * (d - 0.011) + (0 if ns else j * 0.075), 0.11, 0.022, 0.022, 0.16, col)
        for u in (-1, 1):
            for v in (-1, 1): b(f"c{u}{v}", u * (s / 2.0 - 0.016), v * (s / 2.0 - 0.016), h / 2.0, 0.032, 0.032, h, col)
    _one(name, go)


def _hung(name, x, y, z, w, h, col, side="N", seed=0, bunch=0.35):
    """cloth hung from one hook (an apron, a towel): gathered at the top, wider and folded below; `side` is the way it faces off its wall"""
    n, rings = 9, []; sg = 1 if side == "N" else -1
    for i in range(7):
        t = i / 6.0; hw = w / 2.0 * (bunch + (1 - bunch) * min(1.0, t * 1.7) ** 0.7); zz = z - h * t; d = 0.030 + 0.030 * t
        f = [(x + hw * (2 * k / (n - 1) - 1) + 0.012 * math.sin(seed + i), y + sg * (0.020 + d * (0.62 + 0.38 * math.cos(k * 2.1 + seed + i * 0.35))), zz - 0.02 * math.sin(k * 1.3 + seed)) for k in range(n)]
        rings.append(f + [(p[0], y + sg * 0.004, p[2]) for p in reversed(f)])
    loft(name, rings, col)


def _spill(name, x, y, rx, ry, z, col, seed=0, n=22, t=0.002):
    """a stain or a worn patch with a soft uneven edge, lying on a floor or a worktop"""
    p = []
    for i in range(n):
        a = math.tau * i / n; k = 0.88 + 0.08 * math.sin(2 * a + seed) + 0.05 * math.sin(3 * a + 1.7 * seed)
        p.append((rx * k * math.cos(a), ry * k * math.sin(a)))
    make_prism(name, (x, y, z + t / 2.0), p, t, col, axis="Z")


def _shelf_unit(name, x0, x1, y0, y1, levels, top, col=ST, slab=0.03):
    """a wire shelving unit as solid slabs on four posts with feet and collars"""
    for i, (x, y) in enumerate(((x0 + 0.018, y0 + 0.018), (x1 - 0.018, y0 + 0.018), (x0 + 0.018, y1 - 0.018), (x1 - 0.018, y1 - 0.018))):
        make_cyl(f"{name}_Stock_Post_{i}", (x, y, top / 2.0), 0.016, top, col, segments=8)
        make_cyl(f"{name}_Stock_Foot_{i}", (x, y, 0.015), 0.026, 0.03, IRON, segments=8)
    for i, z in enumerate(levels):
        bx(f"{name}_Stock_Deck_{i}", x0, x1, y0, y1, z - slab, z, col)
        for j, (a, b, c, d) in enumerate(((x0, x1, y0 - 0.006, y0 + 0.012), (x0, x1, y1 - 0.012, y1 + 0.006))):
            bx(f"{name}_Stock_Lip_{i}{j}", a, b, c, d, z - slab - 0.012, z + 0.010, tuple(k * 0.86 for k in col[:3]) + (1.0,))


def _slab(name, x0, x1, y0, y1, z0, z1, holes, col):
    """a worktop with rectangular holes in it (x0, x1 of each; all the same y0..y1): (hx0, hx1) list plus the holes' y range"""
    hs, hy0, hy1 = holes
    bx(f"{name}_f", x0, x1, y0, hy0, z0, z1, col); bx(f"{name}_b", x0, x1, hy1, y1, z0, z1, col); cur = x0
    for i, (a, b) in enumerate(hs + [(x1, x1)]):
        if a - cur > 0.004: bx(f"{name}_m{i}", cur, a, hy0, hy1, z0, z1, col)
        cur = b


def _burger(name, x, y, z, top=True):
    make_lathe(f"{name}_a", (x, y, z), [(0.0, 0.0), (0.052, 0.0), (0.058, 0.010), (0.054, 0.020), (0.0, 0.020)], (0.82, 0.64, 0.38, 1.0), segments=12)
    make_blob(f"{name}_g", (x, y, z + 0.024), 0.064, (0.44, 0.62, 0.28, 1.0), noise=0.28, seed=3, rings=4, segments=10, squash=0.14)
    make_lathe(f"{name}_p", (x, y, z + 0.028), [(0.0, 0.0), (0.056, 0.0), (0.060, 0.010), (0.054, 0.020), (0.0, 0.022)], (0.34, 0.20, 0.13, 1.0), segments=12)
    make_rot_box(f"{name}_c", (x, y, z + 0.052), (0.098, 0.098, 0.007), (0.92, 0.68, 0.24, 1.0), yaw=0.5)
    if top: make_lathe(f"{name}_t", (x, y, z + 0.055), [(0.0, 0.0), (0.056, 0.0), (0.060, 0.012), (0.050, 0.034), (0.026, 0.046), (0.0, 0.049)], (0.78, 0.54, 0.28, 1.0), segments=12)


def _fries(name, x, y, z, r, seed=0):
    rnd = random.Random(seed)
    for i in range(13):
        a = rnd.uniform(0, math.tau); d = r * math.sqrt(rnd.random())
        make_rot_box(f"{name}_{i}", (x + d * math.cos(a), y + d * math.sin(a), z + 0.010 + 0.030 * (1 - d / r) * rnd.uniform(0.6, 1.2)), (0.075, 0.013, 0.013), (0.90, 0.74 - 0.08 * (i % 3), 0.34, 1.0), yaw=rnd.uniform(0, 3.1), pitch=rnd.uniform(-0.35, 0.35))


def build_shell_k3():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # (2026-10-07) Wall_W out of the loop: its window is cut
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=+1, openings=[(1.55, 1.60, 1.54, 1.40), (3.55, 1.60, 1.54, 1.40)])
    make_wall("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',   # cut 2026-10-07: its window was a pane on a solid wall
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(-3.2, 1.65, 1.40, 1.10), (4.70, 1.06, 1.01, 2.12)])   # (pass 65) the back door, E end; 3 cm wider than its steel jambs' faces, which lay in one plane with the wall's
    # South wall with a centred entry-door gap.
    make_wall_with_openings("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL,   # cut 2026-10-07: its window was a pane on a solid wall
              axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-3.18, 1.60, 1.96, 1.50)])
    make_wall_with_openings("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL,   # cut 2026-10-07: its window was a pane on a solid wall
              axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(3.18, 1.60, 1.96, 1.50)])
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    # (draft 3, 2026-12-24) THE ENTRY: a 0.89 m glass door stood alone in a 2.0 m hole, open air on both sides of
    # it and over it. Posts, a transom bar, a kick panel under each sidelight, glass in the four lights.
    for sg in (-1, 1):
        bx(f"Entry_Stock_Post_{sg}", sg * 0.446, sg * 0.535, 0.0, 0.10, 0.0, 2.36, ALU)     # up to the door's stile
        bx(f"Entry_Stock_Jamb_{sg}", sg * 0.94, sg * 1.0, 0.0, 0.10, 0.0, 2.36, ALU)
        bx(f"Entry_Stock_Kick_{sg}", sg * 0.535, sg * 0.94, 0.025, 0.075, 0.0, 0.42, ST_MD)
        bx(f"Entry_Stock_Kick_Rail_{sg}", sg * 0.535, sg * 0.94, 0.015, 0.085, 0.42, 0.48, ALU)
        bx(f"Entry_Glass_{sg}", sg * 0.535, sg * 0.94, 0.045, 0.057, 0.48, 2.06, PANE)
    bx("Entry_Stock_Transom_Bar", -0.94, 0.94, 0.005, 0.095, 2.042, 2.125, ALU)
    bx("Entry_Stock_Head", -1.0, 1.0, 0.0, 0.10, 2.34, 2.40, ALU)
    bx("Entry_Glass_Transom", -0.94, 0.94, 0.045, 0.057, 2.125, 2.34, PANE)
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    # the wood crown is the dining room's; the kitchen has a plain cove (draft 3: brown wood ran round the kitchen)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', PART_Y - 0.10, -ROOM_W/2.0+0.10, (PART_Y - 0.10)/2.0),
            ("Crown_E", 'Y', PART_Y - 0.10, +ROOM_W/2.0-0.10, (PART_Y - 0.10)/2.0),
            ("Crown_S", 'X', ROOM_W - 0.2, 0.0, 0.10), ("Crown_Part", 'X', ROOM_W - 0.2, 0.0, PART_Y - 0.10)]:
        _one(nm, lambda: make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax,
                           ceil_z=CEIL, palette={"wood": COL_WOOD}))
    for i, (a, b, c, d) in enumerate(((KW, KE, KN - 0.05, KN), (KW, KE, KS, KS + 0.05), (KW, KW + 0.05, KS + 0.05, KN - 0.05), (KE - 0.05, KE, KS + 0.05, KN - 0.05))):
        bx(f"Kitchen_Cove_Stock_{i}", a, b, c, d, CEIL - 0.06, CEIL, (0.84, 0.82, 0.76, 1.0))
    # the dining room's wainscot: boards and a chair rail round the three walls the pass and the door look at
    wd, wl = (0.72, 0.66, 0.55, 1.0), (0.50, 0.38, 0.27, 1.0)
    for i, (side, at, a, b) in enumerate((("S", 0.10, KW, -1.0), ("S", 0.10, 1.0, KE), ("E", KE, 0.10, 4.62), ("E", KE, 5.60, PART_Y - 0.10), ("N", PART_Y - 0.10, KW, -1.02), ("N", PART_Y - 0.10, 2.24, 2.98))):
        flat(f"Wainscot_{i}", side, at, a, b, 0.0, 0.014, 0.16, 0.76, wd); flat(f"Wainscot_Rail_Stock_{i}", side, at, a, b, 0.0, 0.035, 0.76, 0.82, wl)
        n = max(1, int(round((b - a) / 0.30)))
        for k in range(1, n):
            flat(f"Wainscot_Batten_Stock_{i}_{k}", side, at, a + (b - a) * k / n - 0.016, a + (b - a) * k / n + 0.016, 0.014, 0.024, 0.16, 0.76, shade(wd, 0.88))


def build_windows_k3():
    # (draft 3, 2026-12-24) every window a sash with a pane of glass in it (vertex alpha: LocaleGlass.gd): the
    # old frames held two white 4 mm "glint" sticks standing in the open air where the glass would be, and the
    # splat painted them as poles.
    for tag, wx in [("SW", -3.18), ("SE", 3.18)]:
        window(f"Win_{tag}", "S", 0.10, wx, 0.85, 2.35, 1.96, ALU, cols=2, rows=1, glass=PANE, casing=0.07, sill=0.0)
        flat(f"Win_{tag}_Sill", "S", 0.10, wx - 1.08, wx + 1.08, -0.10, 0.06, 0.805, 0.858, ALU)
    # W wall windows beside the booth row — the lot is out the W glass.
    for tag, wy in [("W_Front", 1.55), ("W_Mid", 3.55)]:
        window(f"Win_{tag}", "W", KW, wy, 0.90, 2.30, 1.54, COL_WOOD, cols=2, rows=1, glass=PANE, casing=0.07, sill=0.0)
        flat(f"Win_{tag}_Sill", "W", KW, wy - 0.87, wy + 0.87, -0.10, 0.028, 0.855, 0.908, COL_WOOD)
    # Kitchen window on the N wall — Ben catalogues the parking-lot cars through this from the grill (vol6_ch2):
    # a steel slider, the mullion in the middle and nothing across the horizon
    window("Win_Kitchen", "N", KN, -3.2, 1.10, 2.20, 1.40, ST, cols=2, rows=1, glass=PANE, casing=0.0, sill=0.0)
    flat("Win_Kitchen_Sill", "N", KN, -3.955, -2.445, -0.10, 0.10, 1.050, 1.108, ST_LT)
    for sg in (-1, 1):
        flat(f"Win_Kitchen_Trim_Stock_{sg}", "N", KN, -3.2 + sg * 0.70, -3.2 + sg * 0.755, 0.0, 0.025, 1.108, 2.255, ST_MD)
    flat("Win_Kitchen_Trim_Stock_T", "N", KN, -3.9, -2.5, 0.0, 0.025, 2.20, 2.255, ST_MD)
    flat("Win_Kitchen_Latch", "N", KN, -3.265, -3.21, -0.085, -0.040, 1.58, 1.70, ST_DK)


def _booth_k3(tag, by, corner=False):
    """One W-wall booth: two facing vinyl benches + formica table."""
    bx_ = -ROOM_W/2.0 + 0.68   # flush with the window frames (2026-09-23: the backs sat 10 cm in the wall, 13 in the frames)
    # (2026-12-21) 1.43 back to back (was 1.54): three booths and the corner one
    # fit the W wall between the S wall and the partition (Part_W, y 5.90)
    # (draft 3, 2026-12-24) upholstered: a cushion, a back of padded rolls under a top roll, end boards, a toe space
    for si, (yo, back_yo) in enumerate([(-0.48, -0.665), (0.48, 0.665)]):
        f = 1 if yo > 0 else -1                        # the back is on this side of the seat
        make_soft_box(f"Booth_{tag}_Seat_{si}", (bx_, by+yo-0.012*f, 0.435), (1.09, 0.43, 0.13), COL_BOOTH, round=0.22, puff=0.10, rings=8, segments=16)
        def back():
            for k in range(5): make_soft_box(f"bb{k}", (bx_ - 0.44 + k*0.22, by+back_yo-0.012*f, 0.80), (0.224, 0.085, 0.64), COL_BOOTH, round=0.45, rings=6, segments=8)
            make_soft_box("bbt", (bx_, by+back_yo, 1.165), (1.10, 0.10, 0.11), shade(COL_BOOTH, 0.88), round=0.45, rings=6, segments=12)
            bx("bbs", bx_-0.55, bx_+0.55, by+back_yo+0.028*f-0.018, by+back_yo+0.028*f+0.018, 0.10, 1.14, (0.36, 0.17, 0.15, 1.0))
        _one(f"Booth_{tag}_Back_{si}", back)
        make_box(f"Booth_{tag}_Base_{si}", (bx_-0.01, by+yo, 0.235), (1.06, 0.40, 0.27), (0.42, 0.30, 0.22, 1.0)); bx(f"Booth_{tag}_Toe_Stock_{si}", bx_-0.54, bx_+0.49, by+yo-0.17, by+yo+0.17, 0.0, 0.11, (0.16, 0.13, 0.12, 1.0))
    make_box(f"Booth_{tag}_Table", (bx_+0.10, by, 0.74), (1.30, 0.70, 0.05), COL_TABLETOP)
    make_box(f"Booth_{tag}_TableEdge", (bx_+0.10, by, 0.738), (1.325, 0.725, 0.034), COL_STEEL)
    make_lathe(f"Booth_{tag}_Ped", (bx_+0.10, by, 0.0), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.015), (0.10, 0.045), (0.045, 0.09), (0.042, 0.64), (0.13, 0.70), (0.13, 0.715), (0.0, 0.715)], COL_STEEL_DK, segments=14)
    # Table dress: napkin dispenser + ketchup.
    make_box(f"Booth_{tag}_Napkins", (bx_-0.25, by+0.18, 0.825), (0.14, 0.075, 0.12), COL_STEEL)
    make_lathe(f"Booth_{tag}_Ketchup", (bx_-0.22, by-0.18, 0.765), [(0.0, 0.0), (0.030, 0.0), (0.033, 0.010), (0.033, 0.110), (0.022, 0.135), (0.016, 0.160), (0.020, 0.162), (0.020, 0.185), (0.0, 0.187)], (0.72, 0.14, 0.10, 1.0), segments=12)
    if corner:
        # The back corner booth (vol6_ch7): a water glass + the
        # check folder Lydia leaves without being asked.
        make_cyl(f"Booth_{tag}_WaterGlass", (bx_+0.35, by+0.20, 0.83), 0.04, 0.13, (0.80, 0.86, 0.88, 0.7), segments=8)
        make_box(f"Booth_{tag}_CheckFolder", (bx_+0.30, by-0.22, 0.775), (0.16, 0.22, 0.015), (0.16, 0.16, 0.18, 1.0))
        # (pass 390) the two coffees (vol 6 ch7: "Eileen orders the egg-white
        # scramble and a coffee. Ben orders the short stack and a coffee";
        # "Lydia arrives with the coffee … Lydia pours"; "She drinks her
        # coffee"). There were none: that close-up looked across the room at
        # the pots behind the pie case. A diner mug on a saucer at each bench
        # (the top's surface is 0.765), Eileen's south. (Parts are named by
        # BENCH: a person's name in a part name is read as that person by the
        # close-up tools — shot_closeup_ben aimed at "…_Ben_Handle".)
        for k, (who, cy_) in enumerate((("S", by - 0.18), ("N", by + 0.18))):
            make_cyl(f"Booth_{tag}_Coffee_{who}_Saucer", (bx_ + 0.05, cy_, 0.769), 0.075, 0.008, (0.94, 0.92, 0.86, 1.0), segments=14)
            make_cyl(f"Booth_{tag}_Coffee_{who}_Cup", (bx_ + 0.05, cy_, 0.813), 0.042, 0.08, (0.94, 0.92, 0.86, 1.0), segments=12)
            make_cyl(f"Booth_{tag}_Coffee_{who}_Surface", (bx_ + 0.05, cy_, 0.8535), 0.036, 0.001, (0.22, 0.13, 0.08, 1.0), segments=12)
            make_box(f"Booth_{tag}_Coffee_{who}_Handle", (bx_ + 0.05 + 0.050, cy_, 0.815), (0.016, 0.010, 0.045), (0.94, 0.92, 0.86, 1.0))


def build_booths_k3():
    # Booth row down the W wall. The SW one is THE back corner booth
    # — "the corner one, three from the kitchen, with a window"
    # (vol6_ch7); its bench sightline runs N to the pass-through
    # (how Jim Wagner could see the grill in vol6_ch4).
    # (2026-12-20, fit: the booths stood 1.35 apart but each runs 1.54 back to
    # back, so every bench sat through its neighbour's backrest (the corner
    # booth's N bench 10 cm into Booth S). The corner booth stays against the
    # S wall; the row now steps 1.52 north of it: S 2.20->2.37, Mid 3.55->3.89,
    # N 4.90->5.41, the N back still short of the walk-in at y 6.20)
    # (2026-12-21) …but at 5.41 Booth N's back stood 24 cm into the partition
    # (Part_W, y 5.90-6.10; prop_overlap_audit, once the pack-props stubs let it
    # measure this room again). Each booth is 1.43 deep now and the row steps
    # 1.43 from the corner booth: S 2.28, Mid 3.71, N 5.14 (its back at 5.855).
    _booth_k3("N", 5.14)
    _booth_k3("Mid", 3.71)
    _booth_k3("S", 2.28)
    _booth_k3("Back_Corner", 0.85, corner=True)


def build_counter_k3():
    # Lunch counter parallel to the partition, register at the E end.
    ccy = 4.55
    # make_counter's `depth` is X and `length` is Y. This counter's
    # stools, register, pie case and cup stack all spread along X,
    # so it was authored 90 DEGREES ROTATED: a 6m counter running
    # north-south through the pass-through partition and the prep
    # table, with the dining chairs inside its flank. Same bug as
    # the New Orleans bar (2026-08-12).
    top_z = make_counter("Lunch", (1.4, ccy, 0.0), length=0.75, depth=6.0, height=0.95,
                         palette={"formica": (0.74, 0.68, 0.58, 1.0),
                                  "top": COL_TABLETOP,
                                  "kick": (0.30, 0.26, 0.24, 1.0)})
    # (draft 3, 2026-12-24) its two faces: steel-banded panels and a foot rail to the stools, doors and pulls to the server's side
    yf, yb = ccy - 0.375, ccy + 0.375; x0, x1 = -1.6, 4.4
    make_tube("Lunch_Bullnose", [(x0 - 0.05, yf - 0.05, top_z - 0.03), (x1 + 0.05, yf - 0.05, top_z - 0.03)], 0.030, COL_STEEL, segments=8); make_tube("Lunch_Bullnose_N", [(x0 - 0.05, yb + 0.05, top_z - 0.03), (x1 + 0.05, yb + 0.05, top_z - 0.03)], 0.030, COL_STEEL, segments=8)
    for k in range(10):
        a = x0 + 0.6 * k; bx(f"Lunch_Panel_Stock_{k}", a + 0.035, a + 0.565, yf - 0.018, yf, 0.24, 0.80, (0.60, 0.27, 0.23, 1.0)); bx(f"Lunch_Rib_Stock_{k}", a - 0.015, a + 0.015, yf - 0.030, yf, 0.10, 0.89, COL_STEEL)
    bx("Lunch_Kick_Front", x0, x1, yf - 0.012, yf, 0.0, 0.16, (0.24, 0.21, 0.20, 1.0))
    make_tube("Lunch_Foot_Rail", [(x0 + 0.05, yf - 0.01, 0.20), (x0 + 0.05, yf - 0.16, 0.20), (x1 - 0.05, yf - 0.16, 0.20), (x1 - 0.05, yf - 0.01, 0.20)], 0.021, COL_STEEL, segments=8)
    for k in range(4): make_tube(f"Lunch_Foot_Rail_Stock_{k}", [(x0 + 1.2 * (k + 1), yf - 0.16, 0.20), (x0 + 1.2 * (k + 1), yf - 0.02, 0.10)], 0.016, COL_STEEL_DK, segments=6)
    for k in range(8):
        a = x0 + 0.03 + 0.7425 * k; bx(f"Lunch_Door_Stock_{k}", a, a + 0.72, yb, yb + 0.022, 0.12, 0.90, (0.66, 0.58, 0.47, 1.0) if k not in (2, 3) else COL_STEEL); _pull(f"Lunch_Door_Stock_p{k}", (a + 0.16, yb + 0.020, 0.80), (a + 0.56, yb + 0.020, 0.80), (0, 0.035, 0), COL_STEEL_DK, r=0.012)
    # Stools bolted along the customer side.
    for si in range(6):
        sx = -1.0 + si * 0.96
        make_lathe(f"Stool_{si}_Post", (sx, ccy-0.95, 0.0), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.012), (0.08, 0.035), (0.045, 0.07), (0.042, 0.50), (0.10, 0.545), (0.10, 0.56), (0.0, 0.56)], COL_STEEL, segments=14)
        make_lathe(f"Stool_{si}_Seat", (sx, ccy-0.95, 0.555), [(0.0, 0.0), (0.175, 0.0), (0.192, 0.010), (0.192, 0.040), (0.180, 0.046), (0.186, 0.060), (0.160, 0.090), (0.080, 0.100), (0.0, 0.102)], COL_BOOTH, segments=18)
        make_cyl(f"Stool_Band_Stock_{si}", (sx, ccy-0.95, 0.582), 0.196, 0.026, COL_STEEL, segments=18)
    make_register("RegisterMachine", (4.0, ccy+0.05, top_z), operator='+Y')   # (pass 453) the stools are the customers' side (-Y)
    make_credit_card_terminal("CardTerm", (3.4, ccy-0.25, top_z))
    # the pie case (draft 3): four posts, glass on all sides, three shelves of pies; the old one was a shut steel box to the kitchen
    px, py = -0.9, ccy + 0.05
    def case_():
        for i, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): bx(f"pcp{i}", px + u * 0.43 - 0.014, px + u * 0.43 + 0.014, py + v * 0.20 - 0.014, py + v * 0.20 + 0.014, top_z + 0.05, top_z + 0.59, COL_STEEL)
        bx("pcb", px - 0.45, px + 0.45, py - 0.22, py + 0.22, top_z, top_z + 0.05, COL_STEEL); bx("pct", px - 0.45, px + 0.45, py - 0.22, py + 0.22, top_z + 0.59, top_z + 0.625, COL_STEEL)
        for k in range(2): bx(f"pcs{k}", px - 0.42, px + 0.42, py - 0.19, py + 0.19, top_z + 0.225 + 0.18 * k, top_z + 0.243 + 0.18 * k, (0.84, 0.86, 0.86, 1.0))
        for k in range(3):
            for m in range(3 if k < 2 else 2): make_lathe(f"pcy{k}{m}", (px - 0.27 + 0.27 * m, py, top_z + 0.05 + (0.193 + 0.0 * k) * (k > 0) + 0.18 * (k > 1)), [(0.0, 0.0), (0.085, 0.0), (0.118, 0.032), (0.122, 0.042), (0.104, 0.046), (0.05, 0.062), (0.0, 0.064)], ((0.82, 0.60, 0.32, 1.0), (0.92, 0.84, 0.64, 1.0), (0.62, 0.34, 0.20, 1.0))[(k + m) % 3], segments=14)
    _one("PieCase", case_)
    for i, (a, b, c, d) in enumerate(((px - 0.416, px + 0.416, py - 0.204, py - 0.196), (px - 0.416, px + 0.416, py + 0.196, py + 0.204), (px - 0.434, px - 0.426, py - 0.186, py + 0.186), (px + 0.426, px + 0.434, py - 0.186, py + 0.186))): bx(f"PieCase_Glass_{i}", a, b, c, d, top_z + 0.05, top_z + 0.59, PANE)
    make_paper_cup_stack("CupStack", (0.2, ccy+0.10, top_z), count=12)
    def caddy():                                                       # a tray with three packs of sugar standing in it and the creamers (the kit's had 3 mm stirrers standing free)
        _open_box("ct", 1.22, 1.58, ccy - 0.28, ccy - 0.04, top_z, top_z + 0.045, 0.014, (0.90, 0.88, 0.80, 1.0))
        for j, c in enumerate((CHINA, (0.82, 0.58, 0.34, 1.0), (0.42, 0.60, 0.88, 1.0))): bx(f"cs{j}", 1.245 + 0.075 * j, 1.305 + 0.075 * j, ccy - 0.25, ccy - 0.07, top_z + 0.014, top_z + 0.095 + 0.008 * (j % 2), c)
        for j in range(2): make_taper_cyl(f"cc{j}", (1.515, ccy - 0.20 + 0.085 * j, top_z + 0.058), 0.026, 0.034, 0.088, CHINA, segments=10)
    _one("Caddy", caddy)
    for k, x in enumerate((0.62, 2.0, 2.95)):                          # napkins, salt and pepper, ketchup along the counter
        make_box(f"Counter_Set_Stock_{k}n", (x, ccy - 0.14, top_z + 0.065), (0.13, 0.10, 0.13), COL_STEEL)
        for j, c in enumerate((CHINA, (0.30, 0.26, 0.24, 1.0))): make_lathe(f"Counter_Set_Stock_{k}{j}", (x + 0.12 + 0.065 * j, ccy - 0.14, top_z), [(0.0, 0.0), (0.024, 0.0), (0.026, 0.06), (0.020, 0.066), (0.022, 0.085), (0.0, 0.092)], c, segments=10)
        make_lathe(f"Counter_Set_Stock_{k}k", (x - 0.13, ccy - 0.14, top_z), [(0.0, 0.0), (0.030, 0.0), (0.033, 0.010), (0.033, 0.110), (0.018, 0.150), (0.020, 0.180), (0.0, 0.182)], (0.72, 0.14, 0.10, 1.0), segments=12)
    # Coffee station on the back line between counter and partition.
    bz = make_counter("BackLine", (0.6, PART_Y-0.45, 0.0), length=0.60, depth=3.2, height=0.90,
                      palette={"formica": COL_STEEL_DK, "top": COL_STEEL,
                               "kick": (0.26, 0.26, 0.28, 1.0)})
    # the brewer (draft 3): two warmers side by side along the counter; the kit's machine ran across it, one pot out over the floor
    mx, my = 0.08, PART_Y - 0.42
    def brewer():
        bx("cb0", mx - 0.26, mx + 0.26, my - 0.17, my + 0.17, bz, bz + 0.055, ST_MD); bx("cb1", mx - 0.26, mx + 0.26, my + 0.03, my + 0.17, bz + 0.05, bz + 0.34, ST); bx("cb2", mx - 0.26, mx + 0.26, my - 0.17, my + 0.17, bz + 0.33, bz + 0.47, ST_LT)
        for sg in (-1, 1): make_cyl(f"cbw{sg}", (mx + sg * 0.125, my - 0.07, bz + 0.062), 0.085, 0.014, BLACK, segments=14); make_taper_cyl(f"cbf{sg}", (mx + sg * 0.125, my - 0.07, bz + 0.30), 0.050, 0.080, 0.065, BLACK, segments=12); bx(f"cbs{sg}", mx + sg * 0.125 - 0.03, mx + sg * 0.125 + 0.03, my - 0.178, my - 0.168, bz + 0.38, bz + 0.42, (0.72, 0.24, 0.18, 1.0))
        for k in range(4): bx(f"cbv{k}", mx - 0.16, mx + 0.16, my + 0.168, my + 0.176, bz + 0.12 + 0.045 * k, bz + 0.14 + 0.045 * k, ST_DK)
    _one("CoffeePots_Brewer", brewer)
    for i, (x, y, z) in enumerate(((mx - 0.125, my - 0.07, bz + 0.069), (mx + 0.125, my - 0.07, bz + 0.069), (mx + 0.46, my - 0.02, bz + 0.012))):
        def pot():
            make_lathe("cp", (x, y, z), [(0.0, 0.0), (0.066, 0.0), (0.078, 0.030), (0.072, 0.085), (0.046, 0.125), (0.050, 0.145), (0.0, 0.146)], (0.24, 0.15, 0.10, 1.0), segments=14); make_cyl("cpl", (x, y, z + 0.150), 0.050, 0.022, BLACK if i != 1 else (0.80, 0.42, 0.16, 1.0), segments=12)
            _pull("cph", (x, y - 0.050, z + 0.140), (x, y - 0.066, z + 0.035), (0, -0.055, 0), BLACK if i != 1 else (0.80, 0.42, 0.16, 1.0), r=0.012)
        _one(f"CoffeePots_Pot_{i}", pot)
    # an iced-tea urn, mugs and glasses upside down on their trays: what the kitchen sees first through the pass
    make_lathe("Tea_Urn", (0.95, PART_Y - 0.42, bz), [(0.0, 0.0), (0.11, 0.0), (0.11, 0.06), (0.13, 0.08), (0.13, 0.30), (0.12, 0.33), (0.03, 0.345), (0.03, 0.37), (0.0, 0.375)], COL_STEEL, segments=16); make_box("Tea_Urn_Tap", (0.95, PART_Y - 0.57, bz + 0.11), (0.03, 0.06, 0.05), BLACK)
    for t, (x, n, k) in enumerate(((1.45, 4, 3), (1.92, 4, 3))):
        bx(f"BackLine_Tray_Stock_{t}", x - 0.20, x + 0.20, PART_Y - 0.62, PART_Y - 0.28, bz, bz + 0.018, (0.44, 0.31, 0.22, 1.0))
        for i in range(n * k):
            if t == 0: _mug(f"BackLine_Mug_Stock_{i}", x - 0.14 + 0.095 * (i % n), PART_Y - 0.55 + 0.105 * (i // n), bz + 0.018, down=True)
            else: make_lathe(f"BackLine_Glass_Stock_{i}", (x - 0.14 + 0.095 * (i % n), PART_Y - 0.55 + 0.105 * (i // n), bz + 0.018), [(0.0, 0.0), (0.038, 0.0), (0.032, 0.14), (0.0, 0.142)], (0.80, 0.87, 0.90, 1.0), segments=9)
    for k in range(4):
        a = -0.98 + 0.79 * k; bx(f"BackLine_Door_Stock_{k}", a + 0.02, a + 0.77, PART_Y - 0.772, PART_Y - 0.75, 0.12, 0.86, COL_STEEL); _pull(f"BackLine_Door_Stock_p{k}", (a + 0.18, PART_Y - 0.770, 0.76), (a + 0.60, PART_Y - 0.770, 0.76), (0, -0.035, 0), COL_STEEL_DK, r=0.012)


def build_partition_k3():
    # FOH/kitchen partition: pass-through + swing door + menu board.
    # Pass-through opening spans x -0.6..+2.0, sill 1.05, head 1.95.
    # (draft 3, 2026-12-24) the swing door's opening is x 3.00..4.30 with a steel frame round 1.08 m of doorway:
    # the leaf hung 17 cm in front of Part_E with a slit beside it and a hole over its corner.
    make_wall("Part_W", (-3.05, PART_Y, 0), length=4.9, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Part_UnderPass", (0.7, PART_Y, 0.525), (2.6, 0.20, 1.05), PAL_WALL["wall"])
    make_box("Part_AbovePass", (0.7, PART_Y, (1.95+CEIL)/2.0), (2.6, 0.20, CEIL-1.95), PAL_WALL["wall"])
    make_wall("Part_Mid", (2.50, PART_Y, 0), length=1.0, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Part_E", (4.90, PART_Y, 0), length=1.2, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Part_AboveSwing", (3.65, PART_Y, (2.20 + CEIL) / 2.0), (1.3, 0.20, CEIL - 2.20), PAL_WALL["wall"])
    fr = ST_MD
    bx("Swing_Frame_Stock_W", 3.0, 3.11, PART_Y - 0.125, PART_Y + 0.125, 0.0, 2.20, fr); bx("Swing_Frame_Stock_E", 4.19, 4.30, PART_Y - 0.125, PART_Y + 0.125, 0.0, 2.20, fr)
    bx("Swing_Frame_Stock_T", 3.11, 4.19, PART_Y - 0.125, PART_Y + 0.125, 2.11, 2.20, fr); bx("Swing_Frame_Stock_Sill", 3.11, 4.19, PART_Y - 0.11, PART_Y + 0.11, 0.0, 0.014, ST_DK)
    # Pass-through dress: stainless sill shelf, ticket rail, and THE
    # BELL (vol6 kitchen rhythm — order up).
    make_box("Pass_Sill", (0.7, PART_Y, 1.08), (2.7, 0.44, 0.05), COL_STEEL)
    for nm, a, b in (("W", -0.60, -0.55), ("E", 1.95, 2.0)):
        bx(f"Pass_Trim_Stock_{nm}", a, b, PART_Y - 0.115, PART_Y + 0.115, 1.105, 1.95, ST_MD)
    bx("Pass_Trim_Stock_T", -0.55, 1.95, PART_Y - 0.115, PART_Y + 0.115, 1.91, 1.95, ST_MD)
    # the rail is on the wall over the opening and the tickets lie on the wall under it (they hung free in the opening, 5 mm thick)
    make_box("Pass_TicketRail", (0.7, PART_Y-0.12, 2.125), (2.5, 0.04, 0.035), COL_STEEL_DK)
    for ti, tx in enumerate([-0.2, 0.5, 1.2]):
        make_box(f"Pass_Ticket_{ti}", (tx, PART_Y-0.108, 2.04), (0.12, 0.016, 0.16), (0.94, 0.92, 0.84, 1.0))
    make_lathe("Service_Bell_Base", (1.75, PART_Y-0.16, 1.105), [(0.0, 0.0), (0.052, 0.0), (0.052, 0.012), (0.044, 0.020), (0.0, 0.020)], COL_STEEL_DK, segments=14)
    make_lathe("Service_Bell_Dome", (1.75, PART_Y-0.16, 1.122), [(0.0, 0.0), (0.046, 0.0), (0.044, 0.016), (0.032, 0.036), (0.012, 0.046), (0.010, 0.058), (0.0, 0.060)], (0.85, 0.80, 0.55, 1.0), segments=14)
    # THE SWING DOOR, propped open into the kitchen on its E jamb with the wedge under it: the dining room shows
    # through a whole doorway, and "he pushed back out through the swinging door" has somewhere to go
    dcol = (0.58, 0.56, 0.52, 1.0); x0, x1, y0 = 4.120, 4.165, PART_Y + 0.13
    def leaf():
        for nm, a, b, c, d in (("Low", 0.0, 1.05, 0.015, 1.36), ("Top", 0.0, 1.05, 1.78, 2.10), ("In", 0.0, 0.36, 1.36, 1.78), ("Out", 0.69, 1.05, 1.36, 1.78)):
            bx(f"Swing_Door_{nm}", x0, x1, y0 + a, y0 + b, c, d, dcol, chamfer=0.0)
    _one("Swing_Door", leaf)
    def ring():
        for s, a, b in (("w", x0 - 0.016, x0), ("e", x1, x1 + 0.016)):
            for nm, c, d, e, f in (("b", 0.33, 0.72, 1.33, 1.365), ("t", 0.33, 0.72, 1.775, 1.81), ("i", 0.33, 0.365, 1.365, 1.775), ("o", 0.685, 0.72, 1.365, 1.775)):
                bx(f"Swing_Door_Ring_{s}{nm}", a, b, y0 + c, y0 + d, e, f, ST_MD)
    _one("Swing_Door_Porthole_Ring", ring)
    bx("Swing_Door_Porthole", (x0 + x1) / 2.0 - 0.006, (x0 + x1) / 2.0 + 0.006, y0 + 0.36, y0 + 0.69, 1.36, 1.78, PANE)
    def kick():
        for s, a, b in (("w", x0 - 0.008, x0), ("e", x1, x1 + 0.008)):
            bx(f"Swing_Door_Kick_{s}", a, b, y0 + 0.03, y0 + 1.02, 0.05, 0.62, COL_STEEL); bx(f"Swing_Door_Push_{s}", a, b, y0 + 0.86, y0 + 1.00, 0.98, 1.30, COL_STEEL)
    _one("Swing_Door_Kick", kick)
    for z in (0.25, 1.05, 1.90): make_cyl(f"Swing_Door_Hinge_Stock_{z}", (4.178, PART_Y + 0.128, z), 0.022, 0.16, ST_DK, segments=8)
    make_wedge("Swing_Door_Wedge", (4.07, y0 + 0.86, 0.035), (0.16, 0.08, 0.07), (0.52, 0.40, 0.28, 1.0), high_end='+X')
    # Menu board over the pass-through, FOH side.
    make_box("MenuBoard", (0.7, PART_Y-0.12, 2.45), (2.8, 0.04, 0.60), (0.14, 0.14, 0.14, 1.0))
    for mi in range(4):
        make_box(f"MenuBoard_Line_{mi}", (0.7-1.0+mi*0.7, PART_Y-0.145, 2.45),
                 (0.55, 0.005, 0.42), (0.86, 0.84, 0.76, 1.0))


def build_kitchen_k3():
    """KITCHEN DRAFT 3 (2026-12-24). Kitchen y 6.1..10.9 (partition N face to N wall face), x -5.4..5.4, the
    layout of draft 2 (2026-10-09): cook line N, window NW, walk-in W, pass and swing door S, dish pit E,
    island in the middle. See the module docstring."""
    _kitchen_surfaces()
    _cook_line()
    _hood()
    _window_corner()
    _walk_in()
    _south_wall()
    _pass_side()
    _island()
    _east_side()


def _store(name, x0, x1, yf, depth, h, wall, trim, bays, awning=None, roof=0):
    """a one-storey shop across the highway, its front toward us (+y): plinth, piers, glazed or roll-up bays with real
    frames, a canopy, a blank fascia, a coped parapet and the units on its roof. bays = [(u0, u1, kind)]"""
    n = name
    bx(f"{n}_Body", x0, x1, yf - depth, yf, 0.0, h, wall); bx(f"{n}_Stock_Plinth", x0 - 0.05, x1 + 0.05, yf - depth, yf + 0.06, 0.0, 0.45, shade(wall, 0.72))
    bx(f"{n}_Stock_Cope", x0 - 0.12, x1 + 0.12, yf - depth - 0.12, yf + 0.14, h - 0.10, h + 0.14, trim); bx(f"{n}_Stock_Fascia", x0 + 0.2, x1 - 0.2, yf, yf + 0.10, h - 1.20, h - 0.32, trim)
    k = max(2, int((x1 - x0) / 4.0))
    for i in range(k + 1): u = x0 + 0.25 + (x1 - x0 - 0.5) * i / k; bx(f"{n}_Stock_Pier_{i}", u - 0.24, u + 0.24, yf, yf + 0.12, 0.0, h - 1.20, shade(wall, 0.88))
    for i, (a, b, kind) in enumerate(bays):
        if kind == "roll":                                             # a roll-up service door, ribbed, a window course across it
            bx(f"{n}_Stock_Roll_{i}", a, b, yf, yf + 0.05, 0.0, 2.95, (0.80, 0.79, 0.74, 1.0))
            for j in range(5): bx(f"{n}_Stock_Roll_{i}_{j}", a, b, yf + 0.05, yf + 0.08, 0.10 + 0.59 * j, 0.60 + 0.59 * j, (0.74, 0.73, 0.68, 1.0) if j != 2 else (0.26, 0.30, 0.33, 1.0))
            for u in (a - 0.10, b): bx(f"{n}_Stock_Roll_{i}_{u:.1f}", u, u + 0.10, yf, yf + 0.13, 0.0, 3.05, trim)
            bx(f"{n}_Stock_Roll_{i}_t", a - 0.10, b + 0.10, yf, yf + 0.13, 2.95, 3.10, trim)
        else:                                                          # plate glass: a dim room behind it, a sill, mullions, a door in the last light
            bx(f"{n}_Stock_Pane_{i}", a, b, yf, yf + 0.03, 0.42, 2.70, (0.24, 0.29, 0.32, 1.0)); bx(f"{n}_Stock_Shade_{i}", a, b, yf + 0.03, yf + 0.04, 1.95, 2.70, (0.33, 0.39, 0.42, 1.0)); m = max(2, int((b - a) / 1.4))
            for j in range(m + 1): u = a + (b - a) * j / m; bx(f"{n}_Stock_Mull_{i}_{j}", u - 0.045, u + 0.045, yf, yf + 0.09, 0.0, 2.78, ALU)
            for z in (0.42, 2.05, 2.72): bx(f"{n}_Stock_Rail_{i}_{z}", a, b, yf, yf + 0.09, z - 0.04, z + 0.05, ALU)
            if kind == "door": bx(f"{n}_Stock_Door_{i}", a + (b - a) * (m - 1) / m + 0.05, b - 0.05, yf + 0.03, yf + 0.07, 0.05, 2.0, (0.30, 0.36, 0.40, 1.0)); bx(f"{n}_Stock_DoorPull_{i}", a + (b - a) * (m - 1) / m + 0.12, a + (b - a) * (m - 1) / m + 0.18, yf + 0.07, yf + 0.13, 0.85, 1.30, ALU)
    if awning: make_prism(f"{n}_Awning", ((x0 + x1) / 2.0, yf, 3.02), [(0.0, -0.10), (1.70, -0.10), (1.70, 0.06), (0.0, 0.46)], x1 - x0 - 0.3, awning, axis="X")
    if awning:
        for i in range(k + 1): u = x0 + 0.30 + (x1 - x0 - 0.6) * i / k; make_cyl(f"{n}_Stock_Post_{i}", (u, yf + 1.55, 1.46), 0.06, 2.92, ALU, segments=8)
    for i in range(roof): u = x0 + (x1 - x0) * (i + 0.6) / (roof + 0.3); bx(f"{n}_Stock_Unit_{i}", u - 0.9, u + 0.9, yf - depth * 0.55 - 0.7, yf - depth * 0.55 + 0.7, h, h + 1.05, (0.66, 0.66, 0.63, 1.0)); bx(f"{n}_Stock_Unit_{i}g", u - 0.7, u + 0.7, yf - depth * 0.55 + 0.7, yf - depth * 0.55 + 0.74, h + 0.25, h + 0.85, (0.34, 0.35, 0.36, 1.0))


def build_front_street_2026_12():
    """THE STATE HIGHWAY past the front windows (kitchen draft 3, 2026-12-24): "the occasional salesman passing through
    New Auburn on the state highway". From the kitchen it is what stands at the end of the dining room, through the
    pass and the swing door. It was a 16 x 3 m strip of road under a second street, with a 10 x 0.8 x 3.4 m brown slab
    (Strip_Across) standing IN the traffic lanes 6 m from the glass, and nothing behind it. Now, southward from the
    front wall: the walk and the shrubs under the windows, the verge, curb, five lanes, the far curb and walk, the
    shops' own lots with cars in them, three blocks of shops with depth (the one the set always had keeps its name and its
    sign), an alley of trees, the rooftops behind, two treelines to the horizon.
    South of y -0.1 only: what lies W, N and E of the building is the back lot's (build_back_lot_2026_10 and the
    lot's own landscape)."""
    CON, CURB, ASPH, GRASS = (0.64, 0.62, 0.57, 1.0), (0.58, 0.56, 0.52, 1.0), (0.31, 0.31, 0.32, 1.0), (0.42, 0.50, 0.28, 1.0)
    X = 95.0
    bx("Front_Walk", -14.0, 14.0, -2.60, -0.10, -0.08, 0.0, CON)
    for i in range(1, 19): bx(f"Front_Walk_Stock_Joint_{i}", -14.0 + 1.5 * i - 0.012, -14.0 + 1.5 * i + 0.012, -2.60, -0.10, 0.0, 0.002, shade(CON, 0.72))
    for sg in (-1, 1):                                                 # a bed of clipped shrubs under each window
        a, b = (-5.3, -1.45) if sg < 0 else (1.45, 5.3)
        bx(f"Front_Bed_{sg}", a, b, -0.98, -0.10, 0.0, 0.10, (0.36, 0.27, 0.20, 1.0)); bx(f"Front_Bed_Edge_Stock_{sg}", a - 0.06, b + 0.06, -1.06, -0.96, 0.0, 0.15, CURB)
        for i in range(6): make_blob(f"Front_Shrub_Stock_{sg}{i}", (a + 0.36 + (b - a - 0.72) * i / 5.0, -0.52, 0.34), 0.40, (0.27, 0.40, 0.22, 1.0) if i % 2 else (0.31, 0.44, 0.24, 1.0), noise=0.26, seed=40 + i + sg, rings=5, segments=8, squash=0.78)
    bx("Front_Verge_Mid", -7.6, 14.0, -5.0, -2.60, -0.10, -0.01, GRASS); bx("Front_Verge_E", 14.0, X, -5.0, -0.10, -0.10, -0.01, GRASS); bx("Front_Verge_W", -X, -12.2, -5.0, -1.00, -0.10, -0.01, GRASS); bx("Front_Drive", -12.2, -7.6, -5.2, -1.00, -0.10, -0.005, ASPH)
    bx("Highway", -X, X, -20.2, -5.2, -0.16, -0.10, ASPH)
    for nm, a, b in (("Near_W", -X, -12.2), ("Near_E", -7.6, X)): bx(f"Highway_Curb_{nm}", a, b, -5.2, -5.0, -0.16, 0.03, CURB)
    for i, (y, c) in enumerate(((-8.55, 0), (-11.05, 1), (-14.35, 1), (-16.85, 0))):   # two lanes each way and the turning lane
        if c:
            for d in (0.0, 0.26 if i == 1 else -0.26): bx(f"Highway_Stock_Yellow_{i}{d}", -X, X, y + d - 0.06, y + d + 0.06, -0.10, -0.095, (0.86, 0.72, 0.26, 1.0))
        else:
            for k in range(26): bx(f"Highway_Stock_Dash_{i}{k}", -78.0 + 6.0 * k, -75.0 + 6.0 * k, y - 0.06, y + 0.06, -0.10, -0.095, (0.88, 0.86, 0.80, 1.0))
    for i, (x, y, rx, ry, k) in enumerate(((-4.0, -7.1, 5.2, 0.5, 0.86), (7.0, -9.8, 6.8, 0.4, 0.90), (1.0, -15.6, 7.5, 0.55, 0.88), (-13.0, -12.7, 3.0, 0.8, 1.10))): _spill(f"Highway_Stock_Patch_{i}", x, y, rx, ry, -0.098, shade(ASPH, k), i * 2.0)
    # the far side: curb cuts, the walk, the shops' lots
    cuts = [(-27.0, -21.0), (-3.0, 4.0), (24.0, 30.0)]; cur = -X
    for i, (a, b) in enumerate(cuts + [(X, X)]): bx(f"Far_Curb_{i}", cur, a, -20.4, -20.2, -0.16, 0.03, CURB); cur = b
    for i, (a, b) in enumerate(cuts): bx(f"Far_Apron_{i}", a, b, -22.4, -20.2, -0.14, -0.03, CON)
    cur = -X
    for i, (a, b) in enumerate(cuts + [(X, X)]): bx(f"Far_Walk_{i}", cur, a, -22.4, -20.4, -0.12, 0.0, CON); cur = b
    bx("Far_Lot", -47.0, 45.0, -36.0, -22.4, -0.12, -0.02, (0.35, 0.35, 0.35, 1.0)); bx("Far_Ground_W", -X, -47.0, -36.0, -22.4, -0.12, -0.02, GRASS); bx("Far_Ground_E", 45.0, X, -36.0, -22.4, -0.12, -0.02, GRASS)
    for i in range(15): u = -18.0 + 2.8 * i; bx(f"Far_Lot_Stock_Stripe_{i}", u - 0.06, u + 0.06, -34.0, -29.4, -0.02, -0.015, (0.84, 0.82, 0.76, 1.0))
    bx("Far_Shop_Walk", -46.0, 44.0, -36.0, -34.4, -0.02, 0.12, CON)
    YF = -36.0
    _store("Strip_Across", -9.0, 5.0, YF, 14.0, 4.9, (0.56, 0.48, 0.38, 1.0), (0.44, 0.35, 0.28, 1.0), [(-8.2, -4.9, "roll"), (-4.3, -1.0, "roll"), (0.0, 4.2, "door")], roof=2)
    make_box("Strip_Across_Sign", (-2.0, YF + 0.17, 4.14), (1.6, 0.14, 0.7), (0.66, 0.58, 0.42, 1.0))   # its own sign, on its own fascia (roster: pit_stop_interior_strip_across_sign)
    _store("Across_East", 8.5, 33.0, YF, 13.0, 4.5, (0.80, 0.73, 0.62, 1.0), (0.60, 0.34, 0.26, 1.0), [(9.6, 15.2, "door"), (17.2, 23.0, "door"), (25.2, 31.6, "door")], awning=(0.44, 0.30, 0.24, 1.0), roof=4)
    _store("Across_West", -33.0, -13.0, YF - 2.0, 12.0, 4.2, (0.60, 0.36, 0.29, 1.0), (0.86, 0.82, 0.74, 1.0), [(-31.8, -26.4, "door"), (-24.6, -20.0, "glass"), (-18.6, -14.2, "door")], awning=(0.30, 0.38, 0.36, 1.0), roof=3)
    _store("Across_Far_East", 46.0, 64.0, YF - 3.0, 14.0, 5.4, (0.68, 0.66, 0.60, 1.0), (0.36, 0.42, 0.48, 1.0), [(48.0, 54.0, "door"), (56.0, 62.0, "glass")], roof=1)
    _store("Across_Far_West", -66.0, -48.0, YF - 1.0, 14.0, 5.0, (0.76, 0.72, 0.62, 1.0), (0.34, 0.36, 0.40, 1.0), [(-64.0, -58.0, "door"), (-56.0, -50.0, "roll")], roof=1)
    for i, (x, y, L, c, kw) in enumerate(((-13.8, -31.6, 4.5, (0.62, 0.63, 0.64, 1.0), {}), (6.9, -31.6, 4.3, (0.44, 0.18, 0.15, 1.0), {"hatch": True}), (18.1, -31.5, 5.2, (0.74, 0.72, 0.66, 1.0), {"pickup": True}))):
        def one_car(): make_car("fc", x, y, L, c, along="Y", z0=-0.02, glass_col=(0.17, 0.20, 0.23, 1.0), **kw)
        _one(f"Far_Car_{i}", one_car)
    # poles along the far walk (no wires: at this size they are only broken lines)
    for i, x in enumerate((-41.0, -15.0, 10.6, 37.0)): make_taper_cyl(f"Far_Pole_{i}", (x, -21.6, 4.5), 0.16, 0.11, 9.0, (0.40, 0.33, 0.26, 1.0), segments=8); bx(f"Far_Pole_Stock_Arm_{i}", x - 1.2, x + 1.2, -21.68, -21.52, 8.1, 8.26, (0.36, 0.29, 0.23, 1.0)); bx(f"Far_Pole_Stock_Arm2_{i}", x - 0.9, x + 0.9, -21.68, -21.52, 7.3, 7.44, (0.36, 0.29, 0.23, 1.0))
    # behind the shops: grass, trees, rooftops, more trees, the line where Texas stops
    bx("Back_Ground", -130.0, 130.0, -150.0, -36.0, -0.14, -0.03, (0.44, 0.48, 0.30, 1.0))
    rnd = random.Random(21); g = ((0.28, 0.40, 0.22, 1.0), (0.32, 0.44, 0.24, 1.0), (0.25, 0.36, 0.21, 1.0))
    def crown(n, x, y, r, z, c, s): make_blob(n, (x, y, z), r, c, noise=0.26, seed=s, rings=4, segments=7, squash=0.82)
    for i in range(20):
        x = -74.0 + 7.8 * i + rnd.uniform(-2, 2); y = -56.0 + rnd.uniform(-2.5, 2.5); h = rnd.uniform(6.5, 9.5)
        make_taper_cyl(f"Behind_Trees_Stock_t{i}", (x, y, h * 0.30), 0.26, 0.16, h * 0.6, (0.34, 0.27, 0.21, 1.0), segments=6)
        for j in range(3): crown(f"Behind_Trees_Stock_{i}{j}", x + (0, 1.7, -1.5)[j], y + (0, 0.7, -0.8)[j], h * (0.34, 0.25, 0.24)[j], h * (0.78, 0.62, 0.66)[j], g[(i + j) % 3], i * 5 + j)
    for i in range(9):
        x = -66.0 + 16.5 * i + rnd.uniform(-2, 2); y = -74.0 + rnd.uniform(-3, 3); w = rnd.uniform(11, 14); c = ((0.80, 0.74, 0.64, 1.0), (0.66, 0.44, 0.36, 1.0), (0.78, 0.76, 0.70, 1.0))[i % 3]
        bx(f"Behind_Houses_Stock_b{i}", x - w / 2, x + w / 2, y - 4.5, y + 4.5, 0.0, 3.1, c); make_gable(f"Behind_Houses_Stock_r{i}", (x, y, 3.1 + 1.35), (w + 1.0, 10.2, 2.7), (0.36, 0.33, 0.31, 1.0) if i % 2 else (0.42, 0.36, 0.32, 1.0), ridge_axis='X'); bx(f"Behind_Houses_Stock_c{i}", x + w * 0.24, x + w * 0.24 + 0.9, y - 1.4, y - 0.7, 4.0, 6.7, (0.52, 0.34, 0.28, 1.0))
    for row, (y, n, r, zz) in enumerate(((-94.0, 26, 6.4, 3.6), (-122.0, 24, 9.0, 5.6))):
        for i in range(n): x = -118.0 + 236.0 * i / (n - 1) + rnd.uniform(-2, 2); crown(f"Tree_Line_{row}_Stock_{i}", x, y + rnd.uniform(-3, 3), r * rnd.uniform(0.85, 1.2), zz, shade(g[i % 3], 0.92 - 0.10 * row), i + 90 * row)


def build_decor_k3():
    make_wall_clock("Clock", (-2.0, 5.900, CEIL-0.55), frozen_hour=9, frozen_min=18, facing='-Y')
    # the kitchen's calendar on the E wall by the office door (2026-10-09: the hood took the N wall); a photograph over a
    # ruled month (draft 3: the grid lay in the sheet's own plane and drew as a black square)
    cy, cz = 8.13, 1.55
    bx("Calendar_Kitchen_Body", KE - 0.020, KE - 0.010, cy - 0.14, cy + 0.14, cz - 0.24, cz + 0.24, CHINA); bx("Calendar_Kitchen_Stock_p", KE - 0.024, KE - 0.020, cy - 0.12, cy + 0.12, cz + 0.02, cz + 0.22, (0.56, 0.66, 0.68, 1.0)); bx("Calendar_Kitchen_Stock_q", KE - 0.026, KE - 0.020, cy - 0.12, cy + 0.12, cz + 0.02, cz + 0.09, (0.50, 0.48, 0.30, 1.0))
    for k in range(6): bx(f"Calendar_Kitchen_Stock_h{k}", KE - 0.022, KE - 0.020, cy - 0.12, cy + 0.12, cz - 0.215 + 0.040 * k, cz - 0.210 + 0.040 * k, (0.58, 0.58, 0.58, 1.0))
    for k in range(8): bx(f"Calendar_Kitchen_Stock_v{k}", KE - 0.022, KE - 0.020, cy - 0.12 + 0.0336 * k, cy - 0.116 + 0.0336 * k, cz - 0.215, cz - 0.012, (0.58, 0.58, 0.58, 1.0))
    make_faded_poster("Poster_E", (ROOM_W/2.0-0.05 - 0.0535, 2.6, 1.60), into_room=-1)
    make_trash_can("Trash", (4.9, 0.9, 0.0), branded=False,
                   palette={"body": (0.30, 0.30, 0.32, 1.0)})
    make_box("FloorMat", (0.0, 0.7, 0.02), (1.60, 1.00, 0.02), P.RUBBER_MAT)
    # Waitress station against the E wall — coffee refills, pads.
    wz = make_counter("WaitStation", (ROOM_W/2.0-0.45, 3.4, 0.0), length=1.10, depth=0.55, height=0.90,
                      palette={"formica": COL_WOOD, "top": COL_TABLETOP,
                               "kick": (0.30, 0.26, 0.24, 1.0)})
    for k in range(2): bx(f"WaitStation_Door_Stock_{k}", ROOM_W/2.0-0.75, ROOM_W/2.0-0.725, 2.89 + 0.52*k, 3.39 + 0.52*k, 0.22, 0.86, shade(COL_WOOD, 0.86)); make_blob(f"WaitStation_Door_Stock_k{k}", (ROOM_W/2.0-0.765, 3.33 + 0.14*k, 0.60), 0.020, (0.72, 0.66, 0.40, 1.0), noise=0.0, rings=4, segments=8, squash=1.0)
    make_box("WaitStation_Pads", (ROOM_W/2.0-0.45, 3.2, wz+0.02), (0.18, 0.13, 0.03), (0.94, 0.92, 0.84, 1.0))
    make_paper_cup_stack("WaitStation_Cups", (ROOM_W/2.0-0.45, 3.7, wz), count=8)
    # the washroom door in the dining room's NE corner, shut; three framed views and a rail of hats and coats on the E wall
    wd = (0.56, 0.44, 0.32, 1.0)
    for nm, a, b, c, d in (("L", 4.66, 4.74, 0.0, 2.16), ("R", 5.48, 5.56, 0.0, 2.16), ("T", 4.66, 5.56, 2.08, 2.16)): bx(f"Washroom_Frame_Stock_{nm}", KE - 0.050, KE, a, b, c, d, COL_WOOD)
    bx("Washroom_Door", KE - 0.030, KE, 4.74, 5.48, 0.012, 2.08, wd, chamfer=0.0)
    for i, (c, d) in enumerate(((0.22, 0.92), (1.08, 1.94))): bx(f"Washroom_Door_Stock_{i}", KE - 0.044, KE - 0.030, 4.85, 5.37, c, d, shade(wd, 0.86))
    make_blob("Washroom_Knob", (KE - 0.075, 4.81, 1.02), 0.032, (0.72, 0.66, 0.40, 1.0), noise=0.0, rings=6, segments=10, squash=1.0); make_cyl("Washroom_Knob_Neck", (KE - 0.045, 4.81, 1.02), 0.014, 0.05, (0.62, 0.56, 0.34, 1.0), segments=8, axis='X')
    for i, (sd, at, u, z, w, h) in enumerate((("E", KE, 1.55, 1.62, 0.62, 0.46), ("E", KE, 4.16, 1.66, 0.46, 0.58), ("N", PART_Y - 0.10, -3.6, 1.72, 0.80, 0.56))):
        flat(f"Diner_Picture_{i}", sd, at, u - w / 2, u + w / 2, 0.0, 0.032, z - h / 2, z + h / 2, (0.30, 0.22, 0.16, 1.0)); flat(f"Diner_Picture_Stock_{i}m", sd, at, u - w / 2 + 0.035, u + w / 2 - 0.035, 0.032, 0.036, z - h / 2 + 0.035, z + h / 2 - 0.035, (0.90, 0.88, 0.80, 1.0))
        a, b, c, d = u - w / 2 + 0.075, u + w / 2 - 0.075, z - h / 2 + 0.075, z + h / 2 - 0.075                       # a field under a sky, a low line of trees
        flat(f"Diner_Picture_Stock_{i}s", sd, at, a, b, 0.036, 0.039, c + (d - c) * 0.42, d, (0.66, 0.72, 0.74, 1.0)); flat(f"Diner_Picture_Stock_{i}f", sd, at, a, b, 0.036, 0.039, c, c + (d - c) * 0.42, (0.66, 0.58, 0.36, 1.0)); flat(f"Diner_Picture_Stock_{i}t", sd, at, a + (b - a) * 0.10, a + (b - a) * 0.72, 0.039, 0.042, c + (d - c) * 0.38, c + (d - c) * 0.54, (0.30, 0.36, 0.26, 1.0))


def build_ceiling_infra_k3():
    # Kitchen keeps commercial fluorescents; FOH gets warm pendants
    # over the booth row and the counter (it's a diner, not a store).
    for j, (fx_, fy_) in enumerate([(-2.6, 7.4), (1.8, 7.4), (-2.6, 9.1), (4.2, 9.4)]):
        make_fluorescent_tube_fixture(f"Fluor_K{j}", (fx_, fy_, CEIL), length=1.60, width=0.36)
    for pi, (px, py) in enumerate([(-4.4, 1.5), (-4.4, 3.6), (0.4, 3.9), (2.4, 3.9), (2.6, 1.7)]):
        make_cyl(f"Pendant_{pi}_Cord", (px, py, CEIL-0.15), 0.015, 0.30, (0.20, 0.20, 0.20, 1.0), segments=6)
        make_lathe(f"Pendant_{pi}_Shade", (px, py, CEIL-0.47), [(0.175, 0.0), (0.183, 0.004), (0.150, 0.085), (0.060, 0.150), (0.045, 0.185), (0.0, 0.187), (0.0, 0.140), (0.050, 0.138), (0.140, 0.075), (0.172, 0.004)], (0.30, 0.42, 0.30, 1.0), segments=16)
        make_blob(f"Pendant_{pi}_Bulb", (px, py, CEIL-0.43), 0.055, (0.98, 0.92, 0.72, 1.0), noise=0.0, rings=6, segments=10, squash=1.0)
    make_smoke_detector("Smoke", (-1.5, 4.5, CEIL))
    make_hvac_vent("HVAC", (3.5, 1.0, CEIL), width=0.80, depth=0.40)
    # (draft 3) the kitchen's ceiling: supply and return, a heat detector, conduit to the hood, tiles that have had water through them
    make_hvac_vent("HVAC_K0", (0.0, 8.5, CEIL), width=0.80, depth=0.60); make_hvac_vent("HVAC_K1", (3.6, 7.6, CEIL), width=0.80, depth=0.60)
    make_lathe("Heat_K", (2.0, 9.0, CEIL - 0.055), [(0.0, 0.0), (0.030, 0.002), (0.040, 0.020), (0.060, 0.034), (0.060, 0.055), (0.0, 0.055)], CHINA, segments=14)
    _pipe("Ceiling_Conduit", [(4.95, 9.98, CEIL - 0.035), (3.42, 9.98, CEIL - 0.035), (3.38, 10.02, CEIL - 0.035), (3.38, 10.30, CEIL - 0.035)], 0.018)
    for i, (x, y, rx, ry, k) in enumerate(((-1.35, 8.35, 0.34, 0.26, 1), (2.65, 8.40, 0.24, 0.30, 0), (-3.1, 8.2, 0.28, 0.20, 0))): _spill(f"Ceiling_Water_Stock_{i}", x, y, rx, ry, CEIL - 0.004, (0.78, 0.74, 0.63, 1.0), i * 1.9, t=0.003); _spill(f"Ceiling_Water_Stock_{i}b", x + 0.03, y, rx * 0.72, ry * 0.70, CEIL - 0.006, (0.83, 0.80, 0.70, 1.0), i * 1.9 + 0.6, t=0.003)


def build_detail_pass_2026_08_k3():
    """D2 surface breakup + D3 infrastructure (set-detail playbook).
    The diner's wear is 30 years of boots, kick scuffs, grease
    shadow at the grill, plugged-in everything. (Draft 3, 2026-12-24:
    the wear and the stains have uneven outlines; they were rectangles
    and octagons and painted as mats and lids lying on the floor.)"""
    wear, w2 = (0.788, 0.768, 0.708, 1.0), (0.782, 0.762, 0.702, 1.0)
    scuff = (0.20, 0.17, 0.16, 1.0)
    for i, (x, y, rx, ry, c) in enumerate(((0.1, 1.72, 0.55, 0.95, wear), (0.4, 3.12, 1.45, 0.32, w2), (3.1, 3.1, 1.05, 0.34, wear), (-2.3, 1.3, 1.20, 0.30, w2), (-3.0, 3.4, 0.34, 1.30, wear), (3.6, 5.42, 0.70, 0.26, wear), (1.2, 5.09, 1.2, 0.08, w2))):   # none over another
        _spill(f"Wear_Stock_{i}", x, y, rx, ry, 0.0025, c, i * 1.7)     # under the seams (their top is 5.5 mm)
    kw, kd = (0.482, 0.290, 0.214, 1.0), (0.468, 0.283, 0.210, 1.0)     # a shade off the tile: the traffic's polish, not a puddle
    for i, (x, y, rx, ry, c) in enumerate(((3.6, 6.92, 0.34, 0.60, kw), (2.62, 7.46, 0.50, 0.19, kw), (0.2, 7.38, 1.25, 0.19, kd), (-1.75, 8.1, 0.33, 0.85, kw), (-2.9, 9.7, 0.55, 0.34, kd), (3.92, 9.3, 0.20, 0.60, kd), (3.28, 9.5, 0.34, 0.42, kw), (-2.75, 7.3, 0.48, 0.24, kw))):
        _spill(f"Wear_Kitchen_Stock_{i}", x, y, rx, ry, 0.0079, c, i * 2.3, t=0.0010)     # under the grout lines, so the tile shows through
    # Stains: what the mop leaves by the fryer and the dish pit, the counter's coffee ring.
    _spill("Stain_Fryer_2", 1.15, 9.04, 0.26, 0.09, 0.0079, (0.44, 0.268, 0.198, 1.0), 0.5, t=0.0010)
    _spill("Floor_Worn_Dish", 4.45, 8.75, 0.20, 0.42, 0.0079, (0.46, 0.292, 0.226, 1.0), 2.2, t=0.0010)
    _spill("Stain_Counter", 1.2, 3.75, 0.28, 0.16, 0.009, wear, 0.9)
    # Ceiling-shadow gather at the top of the big walls (proud 5mm).
    make_wall_tint_band("Band_W", (-ROOM_W/2.0+0.105, 2.95, 0.0),
                        length=5.8, axis='Y', band_z=CEIL-0.18,
                        tint=(0.82, 0.79, 0.72, 1.0))
    make_threshold("Threshold_Front", (0.0, 0.10), width=1.9, axis='X')
    # D3 · the room is plugged in.
    make_light_switch("Switch_Front", (1.15, 0.0), axis='X', face_sign=1, aged=True)
    make_wall_outlet("Outlet_Booths", (-ROOM_W/2.0, 2.9), axis='Y', face_sign=1, aged=True)
    make_wall_outlet("Outlet_BackLine", (0.6, PART_Y), axis='X', face_sign=-1, aged=True)
    make_wall_outlet("Outlet_Bench", (-1.42, PART_Y), axis='X', face_sign=1, aged=True, z=1.18)
    make_thermostat("Thermostat", (2.2, PART_Y), axis='X', face_sign=-1)


def build_use_states_2026_08_k3():
    """D4 · mid-task, not showroom (set-detail playbook). The diner
    is CAUGHT WORKING: the wipe-rag still on the counter, an order
    up on the grill, one table half-bussed, the trash telling the
    truth. D6 (coverage + light) is the next pass."""
    # Counter mid-wipe: the rag where Brenda left it + a customer's
    # half-finished coffee two stools down from the register.
    make_soft_box("Counter_Rag", (0.10, 4.36, 1.022), (0.24, 0.18, 0.026), (0.72, 0.74, 0.70, 1.0), yaw=0.3, round=0.35, rings=6, segments=12)
    _mug("Counter_Coffee", 2.4, 4.40, 1.01)
    make_cyl("Counter_Coffee_Ring", (2.55, 4.36, 1.0121), 0.05, 0.003, (0.66, 0.60, 0.52, 1.0), segments=12)
    # The grill mid-order: the spatula resting on the flat-top's edge (the patties are the cook line's, draft 3),
    # a side towel over the grill rail.
    make_rot_box("Grill_Spatula_Blade", (0.0, 10.31, 1.010), (0.095, 0.13, 0.012), ST_LT)
    make_rot_box("Grill_Spatula_Handle", (0.0, 10.14, 1.024), (0.028, 0.26, 0.022), (0.20, 0.20, 0.22, 1.0), roll=-0.06)
    def towel():
        bx("ht0", -1.24, -1.00, 9.945, 9.962, 0.62, 0.930, (0.84, 0.84, 0.80, 1.0)); bx("ht1", -1.24, -1.00, 9.988, 10.005, 0.70, 0.930, (0.80, 0.80, 0.76, 1.0)); bx("ht2", -1.24, -1.00, 9.945, 10.005, 0.918, 0.944, (0.84, 0.84, 0.80, 1.0)); bx("ht3", -1.24, -1.00, 9.942, 9.946, 0.66, 0.70, (0.62, 0.22, 0.18, 1.0))
    _one("Hood_Towel", towel)
    # Ticket on the pass-through rail mid-order (one more than the
    # static three — this one's crooked).
    make_rot_box("Pass_Ticket_Live", (1.42, PART_Y-0.108, 2.035), (0.13, 0.016, 0.15), (0.96, 0.94, 0.86, 1.0), pitch=0.10)   # in the rail
    # Table A half-bussed: two plates stacked, crumpled napkin, one
    # chair shoved out of true.
    make_cyl("TableA_Plate_Stack", (1.45, 1.55, 0.79), 0.11, 0.035, (0.90, 0.88, 0.84, 1.0), segments=14)
    make_blob("TableA_Napkin_Crumple", (1.85, 1.70, 0.785), 0.045, (0.86, 0.86, 0.82, 1.0), noise=0.4, seed=4, rings=4, segments=8, squash=0.6)
    make_chair("TableA_Chair_Shoved", 2.42, 1.25, yaw=1.1, wood=COL_WOOD, w=0.42)
    # Pie case truth: one slice already out, on a plate beside it.
    make_cyl("Pie_Slice_Plate", (-0.35, 4.65, 1.0175), 0.09, 0.015, (0.90, 0.88, 0.84, 1.0), segments=14)
    make_prism("Pie_Slice", (-0.38, 4.65, 1.046), [(-0.05, 0.0), (0.06, -0.035), (0.06, 0.035)], 0.042, (0.78, 0.56, 0.30, 1.0), axis="Z")
    # The trash tells the truth: two crumples NEAR the can.
    for ci, (cxo, cyo) in enumerate([(-0.35, 0.15), (0.28, -0.22)]):
        make_blob(f"Trash_Crumple_{ci}", (4.9+cxo, 0.9+cyo, 0.035), 0.04, (0.88, 0.87, 0.82, 1.0), noise=0.4, seed=ci, rings=4, segments=7, squash=0.8)


def _kitchen_surfaces():
    """quarry tile, a cove base, FRP panels to 2 m with their division bars, pipes and boxes on the walls"""
    make_box("Kitchen_Floor_Quarry", (0.0, (KS + KN) / 2.0, 0.004), (KE - KW, KN - KS, 0.008), QUARRY)
    n = int(round((KE - KW) / 0.30))
    for i in range(1, n): bx(f"Kitchen_Floor_Stock_X_{i}", KW + (KE - KW) * i / n - 0.006, KW + (KE - KW) * i / n + 0.006, KS, KN, 0.008, 0.0095, GROUT)
    m = int(round((KN - KS) / 0.30))
    for i in range(1, m): bx(f"Kitchen_Floor_Stock_Y_{i}", KW, KE, KS + (KN - KS) * i / m - 0.006, KS + (KN - KS) * i / m + 0.006, 0.008, 0.0095, GROUT)
    base = tuple(c * 0.80 for c in QUARRY[:3]) + (1.0,)
    for i, (sd, at, a, b) in enumerate((("S", KS, KW, 3.0), ("S", KS, 4.30, KE), ("E", KE, KS, 6.84), ("E", KE, 7.96, KN), ("N", KN, KW, 4.165), ("N", KN, 5.235, KE), ("W", KW, KS, KN))):
        flat(f"Kitchen_Cove_Base_Stock_{i}", sd, at, a, b, 0.0, 0.022, 0.008, 0.13, base)
    for nm, x0, x1, z1 in (("N_W", KW, -3.9, 2.0), ("N_Sill", -3.9, -2.5, 1.06), ("N_E", -2.5, 4.165, 2.0), ("N_E2", 5.235, KE, 2.0)):   # (pass 65) a gap at the back door
        make_box(f"Kitchen_FRP_{nm}", ((x0 + x1) / 2.0, KN - 0.005, z1 / 2.0), (x1 - x0, 0.01, z1), FRP)
    make_box("Kitchen_FRP_W", (KW + 0.005, (KS + KN) / 2.0, 1.0), (0.01, KN - KS, 2.0), FRP)
    for nm, y0, y1 in (("E_S", KS, 6.84), ("E_N", 7.96, KN)):
        make_box(f"Kitchen_FRP_{nm}", (KE - 0.005, (y0 + y1) / 2.0, 1.0), (0.01, y1 - y0, 2.0), FRP)
    for nm, x0, x1, z0, z1 in (("S_W", KW, -0.6, 0.0, 2.0), ("S_Pass", -0.6, 2.0, 0.0, 1.05), ("S_Mid", 2.0, 3.0, 0.0, 2.0), ("S_E", 4.3, KE, 0.0, 2.0)):
        make_box(f"Kitchen_FRP_{nm}", ((x0 + x1) / 2.0, KS + 0.005, (z0 + z1) / 2.0), (x1 - x0, 0.01, z1 - z0), FRP)
    for i, (sd, at, a, b) in enumerate((("N", KN, KW, -3.955), ("N", KN, -2.445, 4.165), ("N", KN, 5.235, KE), ("W", KW, KS, KN), ("E", KE, KS, 6.84), ("E", KE, 7.96, KN), ("S", KS, KW, -0.6), ("S", KS, 2.0, 3.0), ("S", KS, 4.3, KE))):
        flat(f"Kitchen_FRP_Cap_Stock_{i}", sd, at, a, b, 0.0, 0.024, 1.99, 2.03, FRP_CAP)
        k = int((b - a) / 1.22 - 0.05)
        for j in range(1, k + 1):
            u = a + (b - a) * j / (k + 1.0); flat(f"Kitchen_FRP_Bar_Stock_{i}{j}", sd, at, u - 0.018, u + 0.018, 0.01, 0.021, 0.13, 1.99, FRP_CAP)


def _pipe(name, pts, r=0.018, col=ST_MD): make_tube(name, pts, r, col, segments=8)


def _cook_line():
    """THE COOK LINE · N wall, under one hood: range, flat-top, fryer, cold table"""
    ly, ld, yf = KN - 0.425, 0.85, KN - 0.85               # equipment centre-line, depth, front face
    make_box("Line_Backsplash", (0.30, KN - 0.015, 1.475), (5.44, 0.01, 1.15), ST)
    for i in range(1, 5): bx(f"Line_Backsplash_Stock_Seam_{i}", -2.42 + 5.44 * i / 5.0 - 0.014, -2.42 + 5.44 * i / 5.0 + 0.014, KN - 0.030, KN - 0.020, 0.90, 2.05, ST_MD)
    # nothing behind or between the machines but steel: a recessed plinth and filler strips
    bx("Line_Plinth", -2.32, 2.88, yf + 0.08, KN - 0.03, 0.008, 0.11, IRON)
    for i, (a, b) in enumerate(((-1.455, -1.395), (0.395, 0.455), (1.245, 1.305))): bx(f"Line_Filler_{i}", a, b, yf + 0.03, KN - 0.03, 0.10, 0.88, ST_DK)
    for i, x in enumerate((-2.26, -1.54, -1.30, -0.5, 0.30, 0.54, 1.16, 1.40, 2.10, 2.80)):
        make_taper_cyl(f"Line_Foot_Stock_{i}", (x, yf + 0.05, 0.059), 0.028, 0.020, 0.10, ST_MD, segments=8)
    # ── six-burner range with its oven ──
    rx = -1.90
    make_box("Range_Body", (rx, ly + 0.01, 0.48), (0.90, ld - 0.02, 0.76), ST)
    make_prism("Range_Panel", (rx, yf, 0.80), [(-0.035, -0.075), (0.012, 0.085), (0.12, 0.085), (0.12, -0.075)], 0.90, ST_LT, axis="X")
    _knobs("Range_Knob", [rx - 0.33 + k * 0.132 for k in range(6)], yf - 0.012, 0.795)
    make_box("Range_Grate", (rx, ly - 0.03, 0.893), (0.88, 0.76, 0.03), BLACK)
    for bi in range(6):
        bx_, by_ = rx - 0.285 + (bi % 3) * 0.285, ly - 0.215 + (bi // 3) * 0.37
        make_lathe(f"Range_Burner_{bi}", (bx_, by_, 0.908), [(0.0, 0.0), (0.075, 0.0), (0.070, 0.012), (0.040, 0.016), (0.034, 0.024), (0.0, 0.024)], (0.30, 0.28, 0.26, 1.0), segments=12)
        hx, hy, zz = 0.132, 0.172, 0.944
        for k, (a, b, c, d) in enumerate(((-hx, hx, -hy, -hy + 0.024), (-hx, hx, hy - 0.024, hy), (-hx, -hx + 0.024, -hy, hy), (hx - 0.024, hx, -hy, hy), (-hx, -0.045, -0.012, 0.012), (0.045, hx, -0.012, 0.012), (-0.012, 0.012, -hy, -0.05), (-0.012, 0.012, 0.05, hy))):
            bx(f"Range_Grate_Bars_Stock_{bi}{k}", bx_ + a, bx_ + b, by_ + c, by_ + d, zz - 0.022, zz, IRON)
        for k, (a, c) in enumerate(((-hx, -hy), (hx - 0.03, -hy), (-hx, hy - 0.03), (hx - 0.03, hy - 0.03))): bx(f"Range_Grate_Bars_Stock_{bi}f{k}", bx_ + a, bx_ + a + 0.03, by_ + c, by_ + c + 0.03, 0.905, zz - 0.01, IRON)
    make_lathe("Range_Stockpot", (rx - 0.285, ly + 0.155, 0.944), [(0.0, 0.0), (0.150, 0.0), (0.158, 0.012), (0.158, 0.285), (0.168, 0.290), (0.168, 0.300), (0.150, 0.300), (0.0, 0.296)], ST_LT, segments=18)
    make_lathe("Range_Stockpot_Lid", (rx - 0.285, ly + 0.155, 1.243), [(0.0, 0.0), (0.172, 0.0), (0.172, 0.010), (0.120, 0.024), (0.030, 0.032), (0.030, 0.050), (0.022, 0.058), (0.0, 0.058)], ST, segments=18)
    for sg in (-1, 1): _pull(f"Range_Stockpot_Ear_Stock_{sg}", (rx - 0.285 + sg * 0.155, ly + 0.115, 1.165), (rx - 0.285 + sg * 0.155, ly + 0.195, 1.165), (sg * 0.045, 0, 0.0), ST, r=0.011)
    make_lathe("Range_Saucepan", (rx + 0.285, ly - 0.215, 0.944), [(0.0, 0.0), (0.095, 0.0), (0.104, 0.010), (0.108, 0.108), (0.112, 0.112), (0.101, 0.114), (0.097, 0.070), (0.0, 0.066)], ST_MD, segments=16)
    make_lathe("Range_Saucepan_Gravy", (rx + 0.285, ly - 0.215, 1.010), [(0.0, 0.0), (0.0975, 0.0), (0.0975, 0.004), (0.0, 0.006)], (0.74, 0.62, 0.46, 1.0), segments=16)
    make_tube("Range_Saucepan_Handle", [(rx + 0.285, ly - 0.315, 1.035), (rx + 0.285, ly - 0.40, 1.050), (rx + 0.285, ly - 0.55, 1.058)], 0.014, IRON, segments=8)
    make_lathe("Range_Skillet", (rx, ly + 0.155, 0.944), [(0.0, 0.0), (0.105, 0.0), (0.135, 0.040), (0.140, 0.042), (0.140, 0.036), (0.108, 0.012), (0.0, 0.010)], BLACK, segments=16)
    make_blob("Range_Skillet_Onions", (rx, ly + 0.155, 0.962), 0.095, (0.84, 0.70, 0.44, 1.0), noise=0.34, seed=5, rings=5, segments=11, squash=0.22)
    make_tube("Range_Skillet_Handle", [(rx + 0.05, ly + 0.055, 0.978), (rx + 0.14, ly - 0.10, 1.004)], 0.013, BLACK, segments=8)
    bx("Range_Riser", -2.35, -1.45, KN - 0.10, KN - 0.02, 0.90, 1.24, ST_MD); bx("Range_Riser_Cap", -2.35, -1.45, KN - 0.15, KN - 0.02, 1.24, 1.265, ST_LT)
    make_box("Range_Oven_Door", (rx, yf - 0.007, 0.42), (0.80, 0.08, 0.54), ST_LT)
    bx("Range_Oven_Window", rx - 0.20, rx + 0.20, yf - 0.052, yf - 0.044, 0.34, 0.54, (0.13, 0.13, 0.14, 1.0)); bx("Range_Oven_Window_Rim", rx - 0.225, rx + 0.225, yf - 0.0475, yf - 0.043, 0.315, 0.565, ST_DK)
    _pull("Range_Oven_Handle", (rx - 0.31, yf - 0.045, 0.635), (rx + 0.31, yf - 0.045, 0.635), (0, -0.045, 0.0), ST_DK, r=0.015)
    # ── flat-top griddle on a refrigerated chef base — Ben's station ──
    g = -0.50
    make_box("Grill_ChefBase", (g, ly + 0.01, 0.35), (1.80, ld - 0.02, 0.50), ST)
    for i in range(4):
        x, z = g + (-0.445 if i % 2 == 0 else 0.445), 0.225 if i < 2 else 0.47
        make_box(f"Grill_ChefBase_Drawer_{i}", (x, yf + 0.001, z), (0.86, 0.065, 0.225), ST_LT)
        _pull(f"Grill_ChefBase_Pull_{i}", (x - 0.24, yf - 0.030, z + 0.06), (x + 0.24, yf - 0.030, z + 0.06), (0, -0.040, 0.0), ST_DK)
    make_box("Grill_Body", (g, ly + 0.01, 0.78), (1.80, ld - 0.02, 0.36), ST_DK)
    make_prism("Grill_Face", (g, yf, 0.80), [(-0.030, -0.170), (-0.030, 0.050), (0.030, 0.155), (0.10, 0.155), (0.10, -0.170)], 1.78, (0.52, 0.54, 0.56, 1.0), axis="X")
    _knobs("Grill_Knob", [g - 0.70 + k * 0.35 for k in range(5)], yf - 0.030, 0.755)
    bx("Grill_Grease_Drawer", g + 0.46, g + 0.80, yf - 0.042, yf - 0.026, 0.655, 0.71, ST_LT)
    make_tube("Grill_Rail", [(g - 0.86, yf + 0.03, 0.935), (g - 0.86, yf - 0.075, 0.915), (g + 0.86, yf - 0.075, 0.915), (g + 0.86, yf + 0.03, 0.935)], 0.017, ST_LT, segments=8)
    make_box("Grill_FlatTop", (g, ly + 0.025, 0.98), (1.76, 0.72, 0.04), (0.20, 0.19, 0.20, 1.0), chamfer=0.0)
    make_box("Grill_Trough", (g, ly - 0.365, 0.955), (1.76, 0.075, 0.03), (0.34, 0.32, 0.30, 1.0), chamfer=0.0)
    bx("Grill_Lip", g - 0.90, g + 0.90, yf + 0.004, yf + 0.026, 0.93, 1.005, ST_LT)
    for nm, ox in (("W", -0.888), ("E", 0.888)):
        make_prism(f"Grill_Splash_{nm}", (g + ox, ly, 0.94), [(-0.42, 0.0), (0.40, 0.0), (0.40, 0.33), (-0.10, 0.30), (-0.42, 0.10)], 0.024, ST_LT, axis="X")
    bx("Grill_Splash_N", g - 0.90, g + 0.90, KN - 0.045, KN - 0.021, 0.94, 1.27, ST_LT)
    for i, (x, y, rx_, ry_, c, sd) in enumerate(((-0.95, 10.50, 0.36, 0.26, (0.27, 0.22, 0.18, 1.0), 1.0), (-0.30, 10.44, 0.30, 0.24, (0.15, 0.13, 0.13, 1.0), 2.4), (0.10, 10.60, 0.22, 0.18, (0.29, 0.24, 0.20, 1.0), 4.1), (-0.62, 10.70, 0.28, 0.12, (0.14, 0.12, 0.12, 1.0), 5.2))):
        _spill(f"Grill_Grease_Stock_{i}", x, y, rx_, ry_, 1.0, c, sd)
    pat = (0.36, 0.22, 0.14, 1.0); prof = [(0.0, 0.0), (0.066, 0.0), (0.073, 0.008), (0.069, 0.020), (0.040, 0.026), (0.0, 0.027)]
    for pi, pxo in enumerate([-0.25, 0.05]): make_lathe(f"Grill_Patty_{pi}", (-0.6 + pxo, 10.45, 1.002), prof, pat, segments=14)
    for i, (x, y, k) in enumerate(((-0.85, 10.66, 0), (-0.56, 10.65, 1), (-0.70, 10.27, 1), (-1.10, 10.40, 0), (-1.12, 10.63, 0))):
        make_lathe(f"Grill_Patties_Stock_{i}", (x, y, 1.002), prof, (0.46, 0.25, 0.19, 1.0) if k else pat, segments=12)
    make_rot_box("Grill_Patties_Stock_Cheese", (-0.55, 10.45, 1.034), (0.115, 0.115, 0.010), (0.94, 0.70, 0.22, 1.0), yaw=0.4); make_rot_box("Grill_Patties_Stock_Cheese_2", (-0.56, 10.65, 1.034), (0.115, 0.115, 0.010), (0.94, 0.70, 0.22, 1.0), yaw=0.1)
    for bi, (x, y) in enumerate(((-0.25, 10.62), (-0.08, 10.62), (-0.25, 10.47), (-0.08, 10.47))):
        make_lathe(f"Grill_Bun_{bi}", (x, y, 1.001), [(0.0, 0.0), (0.056, 0.0), (0.060, 0.010), (0.054, 0.024), (0.0, 0.026)] if bi % 2 else [(0.0, 0.0), (0.056, 0.0), (0.061, 0.012), (0.050, 0.032), (0.026, 0.043), (0.0, 0.045)], (0.80, 0.60, 0.34, 1.0), segments=14)
    make_blob("Grill_Onions", (0.17, 10.62, 1.008), 0.12, (0.78, 0.62, 0.36, 1.0), noise=0.38, seed=9, rings=5, segments=12, squash=0.22)
    make_lathe("Grill_Press", (g - 0.62, ly - 0.02 + 0.25, 1.022), [(0.0, 0.0), (0.090, 0.0), (0.090, 0.018), (0.080, 0.026), (0.0, 0.026)], IRON, segments=16); _pull("Grill_Press_Handle", (g - 0.68, ly + 0.23, 1.045), (g - 0.56, ly + 0.23, 1.045), (0, 0, 0.055), BLACK, r=0.014)
    make_lathe("Grill_Dome", (0.24, 10.38, 1.001), [(0.0, 0.004), (0.105, 0.0), (0.110, 0.006), (0.104, 0.050), (0.070, 0.086), (0.018, 0.098), (0.016, 0.118), (0.026, 0.126), (0.024, 0.140), (0.0, 0.142)], ST_LT, segments=18)
    # ── two-well fryer, a basket down and a basket up ──
    f = 0.85
    make_box("Fryer_Body", (f, ly + 0.01, 0.47), (0.80, ld - 0.02, 0.74), ST)
    wells = [(f - 0.355, f - 0.035), (f + 0.035, f + 0.355)]; wy0, wy1 = yf + 0.16, KN - 0.20
    _slab("Fryer_Top_Stock", f - 0.40, f + 0.40, yf, KN - 0.02, 0.84, 0.925, (wells, wy0, wy1), ST_LT)
    for wi, (a, b) in enumerate(wells):
        make_box(f"Fryer_Well_{wi}", ((a + b) / 2.0, (wy0 + wy1) / 2.0, 0.865), (b - a, wy1 - wy0, 0.03), (0.52, 0.36, 0.12, 1.0), chamfer=0.0)
    wire = (0.36, 0.36, 0.37, 1.0)
    def basket(n, x0, x1, y0, y1, z0, up):
        def go():
            _open_box("fb", x0, x1, y0, y1, z0, z0 + 0.13, 0.018, wire)
            for k in range(1, 5): bx(f"fbr{k}", x0 + (x1 - x0) * k / 5.0 - 0.006, x0 + (x1 - x0) * k / 5.0 + 0.006, y0 - 0.008, y0, z0, z0 + 0.13, ST)
            bx("fbt", x0 - 0.008, x1 + 0.008, y0 - 0.010, y0 + 0.014, z0 + 0.118, z0 + 0.138, ST_LT)
            if up: bx("fbk", (x0 + x1) / 2.0 - 0.06, (x0 + x1) / 2.0 + 0.06, y1 - 0.012, KN - 0.095, z0 + 0.114, z0 + 0.142, ST_LT)      # its hook, over the rail
            xm = (x0 + x1) / 2.0; make_tube("fbh", [(xm, y0, z0 + 0.12), (xm, y0 - 0.10, z0 + 0.17), (xm, y0 - (0.30 if not up else 0.24), z0 + 0.185)], 0.014, ST_MD, segments=8); make_tube("fbg", [(xm, y0 - 0.17, z0 + 0.178), (xm, y0 - (0.31 if not up else 0.25), z0 + 0.186)], 0.021, (0.16, 0.24, 0.40, 1.0), segments=8)
        _one(n, go)
    basket("Fryer_Basket_0", wells[0][0] + 0.02, wells[0][1] - 0.02, wy0 + 0.04, wy1 - 0.06, 0.845, False)
    basket("Fryer_Basket_1", wells[1][0] + 0.02, wells[1][1] - 0.02, wy0 + 0.16, wy1 + 0.02, 0.975, True)
    def fries():
        for wi, (y, z) in enumerate((((wy0 + wy1) / 2.0, 0.895), ((wy0 + wy1) / 2.0 + 0.08, 1.02))):
            for k in range(4): _fries(f"ff{wi}{k}", (wells[wi][0] + wells[wi][1]) / 2.0 + (0.055 if k % 2 else -0.055), y + (0.08 if k > 1 else -0.08), z, 0.075, seed=wi * 7 + k)
    _one("Fryer_Fries", fries)
    make_box("Fryer_Basket_Rail", (f, KN - 0.085, 1.10), (0.76, 0.05, 0.03), ST); bx("Fryer_Riser", f - 0.40, f + 0.40, KN - 0.065, KN - 0.02, 0.92, 1.27, ST_MD)
    for i, ox in enumerate((-0.195, 0.195)):
        make_box("Fryer_Drain_Door" if i == 0 else "Fryer_Drain_Door_1", (f + ox, yf + 0.003, 0.42), (0.37, 0.06, 0.58), ST_LT)
        _pull(f"Fryer_Door_Pull_{i}", (f + ox - (0.13 if i else -0.13), yf - 0.026, 0.50), (f + ox - (0.13 if i else -0.13), yf - 0.026, 0.66), (0, -0.035, 0), ST_DK, r=0.012)
    _knobs("Fryer_Knob", [f - 0.195, f + 0.195], yf + 0.020, 0.785)
    # ── the cold table: cut veg in the rail, the board, a burger being built, the ticket printer ──
    l = 2.10
    make_box("Lowboy_Body", (l, ly + 0.01, 0.48), (1.60, ld - 0.02, 0.76), ST); make_box("Lowboy_Top", (l, ly, 0.875), (1.62, ld + 0.02, 0.03), ST_LT)
    for di, ox in enumerate((-0.40, 0.40)):
        make_box(f"Lowboy_Drawer_{di}", (l + ox, yf + 0.003, 0.46), (0.76, 0.065, 0.64), ST_LT)
        _pull(f"Lowboy_Pull_{di}", (l + ox - 0.26, yf - 0.028, 0.70), (l + ox + 0.26, yf - 0.028, 0.70), (0, -0.040, 0), ST_DK)
    make_prism("Lowboy_Rail", (l - 0.18, KN - 0.17, 0.89), [(-0.20, 0.0), (0.15, 0.0), (0.15, 0.125), (-0.20, 0.060)], 1.22, ST_MD, axis="X")
    fills = ((0.46, 0.66, 0.30, 1.0), (0.80, 0.24, 0.18, 1.0), (0.90, 0.86, 0.74, 1.0), (0.42, 0.54, 0.24, 1.0), (0.94, 0.70, 0.24, 1.0), (0.62, 0.30, 0.40, 1.0), (0.70, 0.50, 0.30, 1.0))
    for i, c in enumerate(fills):
        x = l - 0.70 + i * 0.172
        make_rot_box(f"Lowboy_Bain_{i}" if i < 3 else f"Lowboy_Bain_Stock_{i}", (x, KN - 0.195, 0.982), (0.156, 0.30, 0.026), ST_LT, roll=0.182)
        make_blob(f"Lowboy_Bain_{i}_Fill" if i < 3 else f"Lowboy_Bain_Stock_Fill_{i}", (x, KN - 0.195, 0.992), 0.074, c, noise=0.30, seed=20 + i, rings=4, segments=9, squash=0.42)
    bx("Lowboy_CuttingBoard", l - 0.78, l + 0.40, yf + 0.03, yf + 0.33, 0.89, 0.912, (0.92, 0.91, 0.86, 1.0))
    make_box("Lowboy_Knife", (l - 0.12, yf + 0.13, 0.920), (0.24, 0.036, 0.016), ST_LT, chamfer=0.0); make_box("Lowboy_Knife_Handle", (l + 0.06, yf + 0.13, 0.926), (0.13, 0.026, 0.026), BLACK)
    _plates("Order_Plate", l - 0.52, yf + 0.18, 0.912, 0.13, 1)
    def bun():
        make_lathe("ob", (l - 0.56, yf + 0.18, 0.923), [(0.0, 0.0), (0.054, 0.0), (0.060, 0.010), (0.054, 0.022), (0.0, 0.022)], (0.84, 0.68, 0.44, 1.0), segments=14); make_blob("ol", (l - 0.56, yf + 0.18, 0.950), 0.064, (0.46, 0.66, 0.30, 1.0), noise=0.28, seed=4, rings=4, segments=10, squash=0.16)
        make_lathe("ot", (l - 0.44, yf + 0.20, 0.923), [(0.0, 0.0), (0.056, 0.0), (0.061, 0.012), (0.050, 0.034), (0.024, 0.045), (0.0, 0.047)], (0.78, 0.54, 0.28, 1.0), segments=14)
    _one("Order_Bun", bun)
    for i, (x, y) in enumerate(((l + 0.16, yf + 0.20), (l + 0.22, yf + 0.22), (l + 0.28, yf + 0.20), (l + 0.32, yf + 0.24))): make_lathe(f"Lowboy_Tomato_Stock_{i}", (x, y, 0.912 + 0.004 * i), [(0.0, 0.0), (0.040, 0.0), (0.040, 0.012), (0.0, 0.012)], (0.82, 0.24, 0.17, 1.0), segments=12)
    make_box("Ticket_Printer", (l + 0.62, KN - 0.20, 0.965), (0.19, 0.22, 0.15), (0.20, 0.20, 0.21, 1.0)); make_box("Ticket_Printer_Paper", (l + 0.62, KN - 0.295, 1.055), (0.085, 0.022, 0.09), (0.94, 0.92, 0.84, 1.0)); bx("Ticket_Printer_Slot", l + 0.56, l + 0.68, KN - 0.315, KN - 0.305, 0.99, 1.01, BLACK)
    for i, (x, c) in enumerate(((l + 0.50, (0.74, 0.14, 0.10, 1.0)), (l + 0.585, (0.90, 0.72, 0.16, 1.0)), (l + 0.67, (0.94, 0.92, 0.86, 1.0)))):
        make_lathe(f"Line_Squeeze_Stock_{i}", (x, yf + 0.28, 0.89), [(0.0, 0.0), (0.032, 0.0), (0.034, 0.010), (0.034, 0.135), (0.024, 0.150), (0.022, 0.160), (0.011, 0.185), (0.009, 0.215), (0.0, 0.215)], c, segments=12)
    # ── the shelf on the backsplash and the tools under it, all lying against the steel ──
    bx("Line_Shelf", -1.36, 1.24, KN - 0.33, KN - 0.02, 1.475, 1.505, ST_LT); bx("Line_Shelf_Lip", -1.36, 1.24, KN - 0.342, KN - 0.322, 1.465, 1.535, ST)
    for i, x in enumerate((-1.30, -0.06, 1.18)): make_prism(f"Line_Shelf_Bracket_Stock_{i}", (x, KN - 0.02, 1.475), [(0.0, 0.0), (0.0, -0.20), (-0.03, -0.20), (-0.27, 0.0)], 0.026, ST_MD, axis="X")
    _plates("Line_Shelf_Plates_Stock_0", -1.12, KN - 0.175, 1.505, 0.125, 9); _plates("Line_Shelf_Plates_Stock_1", -0.84, KN - 0.175, 1.505, 0.125, 6); _plates("Line_Shelf_Plates_Stock_2", -0.58, KN - 0.175, 1.505, 0.10, 11, (0.86, 0.84, 0.78, 1.0))
    for i in range(5):
        x = -0.36 + i * 0.105; make_lathe(f"Line_Spice_Stock_{i}", (x, KN - 0.16, 1.505), [(0.0, 0.0), (0.036, 0.0), (0.036, 0.120), (0.030, 0.124), (0.038, 0.126), (0.038, 0.150), (0.030, 0.156), (0.0, 0.156)], ((0.66, 0.30, 0.16, 1.0), ST_LT, (0.88, 0.86, 0.80, 1.0), (0.42, 0.40, 0.22, 1.0), ST_LT)[i], segments=12)
    make_lathe("Line_Shelf_Bowls", (0.36, KN - 0.185, 1.505), [(0.0, 0.0), (0.07, 0.0), (0.135, 0.075), (0.140, 0.078), (0.132, 0.080), (0.139, 0.094), (0.131, 0.096), (0.138, 0.110), (0.130, 0.112), (0.137, 0.126), (0.122, 0.126), (0.066, 0.060), (0.0, 0.058)], ST_LT, segments=18)
    _tub("Line_Shelf_Tub_Stock_0", 0.56, 0.80, KN - 0.31, KN - 0.07, 1.505, 0.17, (0.86, 0.87, 0.84, 1.0), (0.34, 0.50, 0.40, 1.0)); _tub("Line_Shelf_Tub_Stock_1", 0.86, 1.12, KN - 0.31, KN - 0.07, 1.505, 0.20, (0.86, 0.87, 0.84, 1.0), (0.66, 0.24, 0.20, 1.0))
    bx("Line_Tool_Rail", -0.98, 0.30, KN - 0.052, KN - 0.020, 1.395, 1.425, ST_MD)
    for i in range(8):                                                 # ladles, turners, tongs, a whisk: handle and head, 3 cm deep, flat to the wall
        x, y, L = -0.90 + i * 0.158, KN - 0.040, (0.24, 0.20, 0.26, 0.19, 0.24, 0.21, 0.25, 0.20)[i]
        bx(f"Line_Tools_Stock_{i}_h", x - 0.012, x + 0.012, y - 0.012, y + 0.018, 1.415 - L, 1.415, ST_LT if i % 3 else (0.18, 0.18, 0.20, 1.0)); k = i % 4
        if k == 0: make_blob(f"Line_Tools_Stock_{i}_b", (x, y - 0.008, 1.415 - L - 0.020), 0.045, ST_LT, noise=0.0, rings=5, segments=10, squash=0.85)
        elif k == 1: bx(f"Line_Tools_Stock_{i}_b", x - 0.040, x + 0.040, y - 0.006, y + 0.018, 1.415 - L - 0.10, 1.415 - L, ST_LT)
        elif k == 2: bx(f"Line_Tools_Stock_{i}_b", x - 0.028, x - 0.006, y - 0.010, y + 0.018, 1.415 - L - 0.09, 1.415 - L + 0.05, ST); bx(f"Line_Tools_Stock_{i}_c", x + 0.006, x + 0.028, y - 0.010, y + 0.018, 1.415 - L - 0.09, 1.415 - L + 0.05, ST)
        else: make_lathe(f"Line_Tools_Stock_{i}_b", (x, y - 0.004, 1.415 - L - 0.10), [(0.0, 0.0), (0.024, 0.016), (0.030, 0.050), (0.018, 0.095), (0.010, 0.105), (0.0, 0.105)], ST, segments=10)
    # ── the mats Ben stands on ──
    for i, (a, b) in enumerate(((-2.10, -0.58), (-0.56, 0.96), (0.98, 2.50))):
        make_box(f"Line_Mat_Stock_{i}", ((a + b) / 2.0, KN - 1.35, 0.018), (b - a, 0.80, 0.020), (0.15, 0.15, 0.16, 1.0))
        for k in range(1, 8): bx(f"Line_Mat_Stock_{i}r{k}", a + 0.05, b - 0.05, KN - 1.75 + 0.10 * k - 0.012, KN - 1.75 + 0.10 * k + 0.012, 0.028, 0.034, (0.22, 0.22, 0.23, 1.0))


def _hood():
    """one long canopy with a hollow under it: baffle filters on their slope, caged lamps, the suppression pipe, the
    rail with the tickets on its lip, the duct and the make-up air above"""
    x0, x1 = -2.42, 3.02; xm, W = (x0 + x1) / 2.0, x1 - x0
    #                       lip bottom      inside the lip                plenum              filters down to the wall    top                    the sloped front
    make_prism("Vent_Hood", (xm, KN, 0.0), [(-1.05, 1.95), (-1.015, 1.95), (-1.015, 2.10), (-0.64, 2.42), (-0.07, 2.07), (-0.02, 2.07), (-0.02, 2.64), (-0.70, 2.64), (-1.05, 2.20)], W - 0.05, ST, axis="X")
    for i, x in enumerate((x0 + 0.0125, x1 - 0.0125)):                 # the ends close it down to the lip
        make_prism(f"Vent_Hood_End_{i}", (x, KN, 0.0), [(-1.05, 1.95), (-0.02, 1.95), (-0.02, 2.64), (-0.70, 2.64), (-1.05, 2.20)], 0.025, ST_LT, axis="X")
    make_box("Vent_Hood_Lip", (xm, KN - 1.06, 2.075), (W + 0.012, 0.036, 0.26), ST_LT, chamfer=0.0)
    ang = math.atan2(2.42 - 2.07, 0.57); L = math.hypot(0.57, 0.35); n = 11; pw = (W - 0.10) / n
    for i in range(n):                                                 # the baffles: frames and ridges lying on the slope
        cx = x0 + 0.05 + pw * (i + 0.5); cy, cz = KN - 0.355, 2.245
        nx, nz = -math.sin(ang) * 0.012, -math.cos(ang) * 0.012
        make_rot_box(f"Vent_Hood_Filters_Stock_{i}", (cx, cy + nx, cz + nz), (pw - 0.012, L * 0.96, 0.026), (0.34, 0.34, 0.34, 1.0), roll=-ang)
        for k in range(5):
            make_rot_box(f"Vent_Hood_Filters_Stock_{i}r{k}", (cx + (k - 2) * pw * 0.185, cy + nx * 3.2, cz + nz * 3.2), (pw * 0.095, L * 0.86, 0.026), (0.50, 0.50, 0.49, 1.0), roll=-ang)
        make_rot_box(f"Vent_Hood_Filters_Stock_{i}g", (cx, cy - 0.06 + nx * 4.6, cz + 0.037 + nz * 4.6), (0.10, 0.03, 0.024), ST_LT, roll=-ang)
    bx("Vent_Hood_Grease_Trough", x0 + 0.03, x1 - 0.03, KN - 0.125, KN - 0.02, 2.035, 2.075, ST_MD)
    for hi, hx in enumerate((-1.5, 0.3, 2.1)):                          # caged lamps on the plenum's slope
        make_cyl(f"Hood_Light_Stock_Base_{hi}", (hx, KN - 0.80, 2.265), 0.075, 0.07, ST_DK, segments=12)
        make_lathe(f"Hood_Light_{hi}", (hx, KN - 0.80, 2.12), [(0.0, 0.0), (0.040, 0.010), (0.060, 0.045), (0.062, 0.11), (0.0, 0.112)], (1.0, 0.90, 0.70, 1.0), segments=12)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2; make_tube(f"Hood_Light_Stock_Cage_{hi}{k}", [(hx + 0.076 * math.cos(a), KN - 0.80 + 0.076 * math.sin(a), 2.235), (hx + 0.074 * math.cos(a), KN - 0.80 + 0.074 * math.sin(a), 2.15), (hx, KN - 0.80, 2.105)], 0.010, ST_DK, segments=5)
    _pipe("Hood_Suppression", [(x0 + 0.03, KN - 0.66, 2.36), (x1 - 0.03, KN - 0.66, 2.36)], 0.016, ST_LT)
    for i, x in enumerate((-1.9, -0.85, -0.15, 0.85, 1.6)):
        _pipe(f"Hood_Suppression_Stock_{i}", [(x, KN - 0.66, 2.36), (x, KN - 0.56, 2.21)], 0.014, ST_LT); make_taper_cyl(f"Hood_Suppression_Stock_n{i}", (x, KN - 0.555, 2.19), 0.026, 0.018, 0.05, (0.72, 0.24, 0.18, 1.0), segments=8)
    # above it: the exhaust duct with its flanges, the make-up air box along the front, hangers to the ceiling
    make_box("Vent_Duct", (0.30, KN - 0.34, 2.82), (0.90, 0.56, 0.36), ST_DK)
    for i, z in enumerate((2.665, 2.80, 2.955)): bx(f"Vent_Duct_Flange_Stock_{i}", -0.18, 0.78, KN - 0.65, KN - 0.03, z - 0.018, z + 0.018, ST_MD)
    make_box("Vent_MakeUp", (-1.45, KN - 0.42, 2.82), (1.10, 0.40, 0.34), ST_MD); make_cyl("Vent_MakeUp_Duct_Pipe", (-0.52, KN - 0.42, 2.82), 0.13, 0.78, ST, segments=14, axis='X')
    for i in range(4): make_cyl(f"Vent_MakeUp_Rib_Stock_{i}", (-0.82 + i * 0.19, KN - 0.42, 2.82), 0.142, 0.024, ST_MD, segments=14, axis='X')
    for i, x in enumerate((x0 + 0.12, 1.35, x1 - 0.12)): make_cyl(f"Vent_Hanger_Stock_{i}", (x, KN - 0.62, 2.82), 0.015, 0.36, ST_DK, segments=6)
    # the ticket rail and the orders, flat on the lip where the cook reads them
    make_box("Line_TicketRail", (0.0, KN - 1.088, 2.118), (2.4, 0.03, 0.035), ST_DK)
    for ti, tx in enumerate((-0.8, -0.1, 0.5)): make_box(f"Line_Ticket_{ti}", (tx, KN - 1.0855, 2.030), (0.10, 0.016, 0.16), (0.96, 0.94, 0.86, 1.0))
    for ti, tx in enumerate((-0.68, 0.02, 0.62, 0.74)): bx(f"Line_Ticket_Stock_{ti}", tx - 0.05, tx + 0.05, KN - 1.092, KN - 1.077, 1.965 - 0.01 * (ti % 2), 2.10, (0.93, 0.91, 0.82, 1.0))


def _window_corner():
    """Ben's window, the hand sink under it, the speed rack and dry storage in the corner beside it"""
    x = -3.2
    def bowl():
        _open_box("hs", x - 0.24, x + 0.24, KN - 0.42, KN - 0.02, 0.78, 0.96, 0.022, ST_LT, ST_MD)
        bx("hsr", x - 0.255, x + 0.255, KN - 0.435, KN - 0.41, 0.935, 0.965, ST_LT)
    _one("Hand_Sink", bowl)
    make_prism("Hand_Sink_Bracket", (x, KN - 0.02, 0.78), [(0.0, 0.0), (0.0, -0.26), (-0.04, -0.26), (-0.30, 0.0)], 0.34, ST_DK, axis="X")
    make_lathe("Hand_Sink_Bowl", (x, KN - 0.21, 0.802), [(0.0, 0.0), (0.035, 0.0), (0.035, 0.006), (0.0, 0.006)], (0.30, 0.31, 0.32, 1.0), segments=12)
    bx("Hand_Sink_Splash", x - 0.24, x + 0.24, KN - 0.03, KN - 0.010, 0.96, 1.050, ST_LT)
    make_tube("Hand_Sink_Faucet", [(x, KN - 0.055, 0.96), (x, KN - 0.055, 1.04), (x, KN - 0.085, 1.075), (x, KN - 0.17, 1.075), (x, KN - 0.20, 1.045)], 0.014, ST_LT, segments=8)
    for sg in (-1, 1): make_box(f"Hand_Sink_Tap_Stock_{sg}", (x + sg * 0.09, KN - 0.06, 0.985), (0.028, 0.07, 0.028), ST_LT)
    _pipe("Hand_Sink_Trap", [(x, KN - 0.20, 0.785), (x, KN - 0.20, 0.52), (x, KN - 0.12, 0.47), (x, KN - 0.02, 0.50)], 0.022, ST_LT)
    make_lathe("Hand_Sink_Soap", (x + 0.19, KN - 0.065, 0.96), [(0.0, 0.0), (0.032, 0.0), (0.034, 0.010), (0.034, 0.085), (0.014, 0.100), (0.014, 0.125), (0.0, 0.126)], (0.86, 0.52, 0.34, 1.0), segments=12); make_box("Hand_Sink_Sign", (-3.62, KN - 0.016, 0.90), (0.18, 0.012, 0.12), (0.92, 0.92, 0.88, 1.0)); make_box("Hand_Sink_Sign_Band", (-3.62, KN - 0.023, 0.935), (0.16, 0.004, 0.03), (0.70, 0.16, 0.14, 1.0))
    def bin_(): _open_box("hb", -2.86, -2.62, KN - 0.32, KN - 0.06, 0.008, 0.40, 0.016, (0.34, 0.36, 0.38, 1.0)); make_blob("hbp", (-2.74, KN - 0.19, 0.36), 0.105, CHINA, noise=0.4, seed=2, rings=5, segments=9, squash=0.5)
    _one("Hand_Sink_Bin", bin_)
    # dry storage: a wire unit on the W wall north of the walk-in
    sx, sy0, sy1 = KW + 0.27, 8.93, 10.76; lv = (0.26, 0.78, 1.28, 1.78)
    _shelf_unit("DryShelf", KW + 0.03, KW + 0.51, sy0, sy1, lv, 1.86)
    for ci in range(5): make_soft_box(f"Flour_Sack_Stock_{ci}", (sx + 0.005 * (ci % 2), sy0 + 0.20 + ci * 0.36, lv[0] + 0.105 + (0.0 if ci != 3 else 0.0)), (0.42, 0.32, 0.21), (0.88, 0.84, 0.74, 1.0) if ci % 2 else (0.80, 0.72, 0.58, 1.0), round=0.42, puff=0.18, rings=6, segments=12)
    make_soft_box("Flour_Sack_Stock_5", (sx, sy0 + 0.40, lv[0] + 0.285), (0.40, 0.31, 0.17), (0.86, 0.80, 0.68, 1.0), yaw=0.12, round=0.42, puff=0.18, rings=6, segments=12)
    lab = ((0.74, 0.24, 0.16, 1.0), (0.86, 0.66, 0.26, 1.0), (0.30, 0.46, 0.30, 1.0), (0.24, 0.36, 0.56, 1.0), (0.86, 0.82, 0.72, 1.0))
    for ci in range(6):
        for k in range(2):
            _can(f"DryCan_Stock_1{ci}{k}", sx - 0.11 + k * 0.19, sy0 + 0.13 + ci * 0.19, lv[1], 0.078, 0.175, lab[(ci // 2) % 5])
            if ci in (0, 1, 3): _can(f"DryCan_Stock_2{ci}{k}", sx - 0.11 + k * 0.19, sy0 + 0.13 + ci * 0.19, lv[1] + 0.177, 0.078, 0.175, lab[(ci // 2) % 5])
    for i, (y, w, h, c) in enumerate(((10.18, 0.24, 0.26, (0.30, 0.46, 0.60, 1.0)), (10.46, 0.26, 0.20, (0.66, 0.24, 0.20, 1.0)))): _tub(f"DryTub_Stock_{i}", sx - 0.20, sx + 0.20, y - w / 2.0, y + w / 2.0, lv[1], h, (0.86, 0.87, 0.84, 1.0), c)
    for i, (y, w, h) in enumerate(((9.12, 0.30, 0.24), (9.47, 0.34, 0.30), (10.52, 0.36, 0.26))): _carton(f"DryBox_Stock_{i}", sx - 0.20, sx + 0.20, y - w / 2.0, y + w / 2.0, lv[2], lv[2] + h, CARD if i % 2 else CARD_DK, "E")
    for i in range(6): make_lathe(f"DryJar_Stock_{i}", (sx - 0.08 + 0.17 * (i % 2), 9.79 + 0.155 * (i // 2), lv[2]), [(0.0, 0.0), (0.066, 0.0), (0.070, 0.012), (0.070, 0.170), (0.052, 0.200), (0.056, 0.202), (0.056, 0.236), (0.0, 0.238)], ((0.62, 0.44, 0.22, 1.0), (0.76, 0.70, 0.52, 1.0), (0.48, 0.52, 0.28, 1.0))[i // 2], segments=12)
    for i, (y, w, h) in enumerate(((9.14, 0.36, 0.30), (9.54, 0.30, 0.22), (9.92, 0.38, 0.32), (10.36, 0.34, 0.24))): _carton(f"DryBox_Stock_t{i}", sx - 0.21, sx + 0.21, y - w / 2.0, y + w / 2.0, lv[3], lv[3] + h, CARD_DK if i % 2 else CARD, "E")
    # the speed rack: nine pans on runners, rolls proving on three of them
    rx_, ry_ = -4.20, KN - 0.36
    for pi, (ox, oy) in enumerate(((-0.24, -0.31), (0.24, -0.31), (-0.24, 0.31), (0.24, 0.31))):
        bx(f"SpeedRack_Stock_Post_{pi}", rx_ + ox - 0.016, rx_ + ox + 0.016, ry_ + oy - 0.016, ry_ + oy + 0.016, 0.10, 1.76, ST_LT); make_cyl(f"SpeedRack_Stock_Wheel_{pi}", (rx_ + ox, ry_ + oy, 0.058), 0.050, 0.032, IRON, segments=12, axis='X'); bx(f"SpeedRack_Stock_Fork_{pi}", rx_ + ox - 0.026, rx_ + ox + 0.026, ry_ + oy - 0.016, ry_ + oy + 0.016, 0.055, 0.115, ST_DK)
    for z in (0.12, 1.74):
        for sg in (-1, 1): bx(f"SpeedRack_Stock_Tie_{z}{sg}", rx_ - 0.24, rx_ + 0.24, ry_ + sg * 0.31 - 0.012, ry_ + sg * 0.31 + 0.012, z - 0.014, z + 0.014, ST_LT); bx(f"SpeedRack_Stock_Side_{z}{sg}", rx_ + sg * 0.24 - 0.012, rx_ + sg * 0.24 + 0.012, ry_ - 0.31, ry_ + 0.31, z - 0.014, z + 0.014, ST_LT)
    for k in range(9):
        z = 0.28 + k * 0.165
        for sg in (-1, 1): bx(f"SpeedRack_Stock_Run_{k}{sg}", rx_ + sg * 0.225 - 0.016, rx_ + sg * 0.225 + 0.016, ry_ - 0.31, ry_ + 0.31, z - 0.014, z, ST_MD)
        _open_box(f"SpeedRack_Stock_Pan_{k}", rx_ - 0.215, rx_ + 0.215, ry_ - 0.33, ry_ + 0.32, z, z + 0.030, 0.012, (0.74, 0.71, 0.64, 1.0) if k % 3 else ST_LT, (0.62, 0.58, 0.50, 1.0))
        if k in (4, 6, 8):
            for i in range(12): make_lathe(f"SpeedRack_Stock_Roll_{k}{i}", (rx_ - 0.13 + 0.13 * (i % 3), ry_ - 0.22 + 0.145 * (i // 3), z + 0.012), [(0.0, 0.0), (0.054, 0.0), (0.044, 0.034), (0.0, 0.044)], (0.84, 0.66, 0.40, 1.0) if k != 6 else (0.90, 0.82, 0.62, 1.0), segments=7)


def _walk_in():
    """W end: the walk-in cooler (its door E), the crates Jesse sits on beside it, brooms on its north side"""
    wx, y0, y1 = -3.70, KS, 8.70; wall = (0.66, 0.68, 0.69, 1.0)
    make_box("WalkIn_Body", ((KW + wx) / 2.0, (y0 + y1) / 2.0, 1.304), (wx - KW, y1 - y0, 2.592), wall, chamfer=0.0)
    for i, y in enumerate((6.45, 7.72, 8.22)): bx(f"WalkIn_Seam_Stock_{i}", wx, wx + 0.010, y - 0.014, y + 0.014, 0.12, 2.60, shade(wall, 0.82))
    for i, x in enumerate((-4.83, -4.26)): bx(f"WalkIn_Seam_Stock_n{i}", x - 0.014, x + 0.014, y1, y1 + 0.010, 0.12, 2.60, shade(wall, 0.82))
    bx("WalkIn_Trim_Stock_E", wx, wx + 0.022, y0, y1, 0.008, 0.13, ST_DK); bx("WalkIn_Trim_Stock_N", KW, wx + 0.022, y1, y1 + 0.022, 0.008, 0.13, ST_DK); bx("WalkIn_Trim_Stock_C", wx - 0.03, wx + 0.016, y1 - 0.03, y1 + 0.016, 0.13, 2.60, ST_LT); bx("WalkIn_Trim_Stock_T", KW, wx + 0.016, y0, y1 + 0.016, 2.575, 2.605, ST_LT)
    # the door: a thick leaf overlapping its opening, gasket round it, strap hinges, the big latch
    a, b = 6.60, 7.50
    for nm, c, d, e, f in (("S", a - 0.09, a - 0.01, 0.13, 2.088), ("N", b + 0.01, b + 0.09, 0.13, 2.088), ("T", a - 0.09, b + 0.09, 2.09, 2.17)): bx(f"WalkIn_Frame_Stock_{nm}", wx, wx + 0.030, c, d, e, f, ST_LT)
    bx("WalkIn_Gasket", wx, wx + 0.022, a - 0.005, b + 0.005, 0.135, 2.085, BLACK)
    make_box("WalkIn_Door", (wx + 0.06, (a + b) / 2.0, 1.11), (0.085, b - a - 0.02, 1.93), ST_LT, chamfer=0.018)
    bx("WalkIn_Door_Kick", wx + 0.1025, wx + 0.110, a + 0.04, b - 0.04, 0.17, 0.72, ST_MD)
    for nm, z in (("B", 0.45), ("T", 1.75)):
        make_box(f"WalkIn_Hinge_{nm}", (wx + 0.112, a + 0.14, z), (0.022, 0.30, 0.055), ST_DK); make_cyl(f"WalkIn_Hinge_Stock_{nm}", (wx + 0.085, a - 0.02, z), 0.026, 0.13, ST_DK, segments=10); bx(f"WalkIn_Hinge_Stock_{nm}p", wx + 0.028, wx + 0.085, a - 0.085, a - 0.02, z - 0.055, z + 0.055, ST_DK)
    make_box("WalkIn_Latch", (wx + 0.120, b - 0.09, 1.05), (0.040, 0.13, 0.17), ST_DK); make_tube("WalkIn_Latch_Handle", [(wx + 0.135, b - 0.09, 1.10), (wx + 0.195, b - 0.10, 1.07), (wx + 0.205, b - 0.11, 0.98), (wx + 0.190, b - 0.12, 0.84)], 0.016, ST_LT, segments=8); bx("WalkIn_Latch_Strike", wx + 0.028, wx + 0.10, b + 0.012, b + 0.075, 0.97, 1.13, ST_DK)
    make_lathe_side = lambda n, y, z, r, d, c: make_cyl(n, (wx + d / 2.0, y, z), r, d, c, segments=16, axis='X')
    make_lathe_side("WalkIn_Thermo", 7.98, 1.62, 0.075, 0.030, ST_DK); make_lathe_side("WalkIn_Thermo_Face", 7.98, 1.62, 0.062, 0.034, CHINA); make_rot_box("WalkIn_Thermo_Needle", (wx + 0.036, 7.98, 1.635), (0.004, 0.010, 0.055), (0.70, 0.16, 0.14, 1.0), roll=0.6)
    make_box("WalkIn_Switch", (wx + 0.022, 7.72 - 0.13, 1.32), (0.044, 0.08, 0.13), ST_MD); make_blob("WalkIn_Switch_Pilot", (wx + 0.048, 7.72 - 0.13, 1.35), 0.016, (0.86, 0.22, 0.14, 1.0), noise=0.0, rings=4, segments=8, squash=1.0)
    make_box("WalkIn_TempLog_Board", (wx + 0.010, 8.24, 1.43), (0.020, 0.25, 0.35), (0.46, 0.32, 0.20, 1.0)); make_box("WalkIn_TempLog", (wx + 0.022, 8.24, 1.415), (0.006, 0.22, 0.30), (0.94, 0.92, 0.84, 1.0)); make_box("WalkIn_TempLog_Clip", (wx + 0.026, 8.24, 1.585), (0.018, 0.10, 0.035), ST_DK)
    for k in range(6): bx(f"WalkIn_TempLog_Stock_{k}", wx + 0.025, wx + 0.0265, 8.15, 8.33, 1.51 - k * 0.042, 1.516 - k * 0.042, (0.60, 0.60, 0.60, 1.0))
    # on its roof: the condenser with a fan and its lines, two cartons nobody has room for
    make_box("WalkIn_Condenser", (-4.40, 7.05, 2.775), (0.80, 0.62, 0.34), ST_DK); make_cyl("WalkIn_Condenser_Fan", (-3.995, 7.05, 2.78), 0.135, 0.02, BLACK, segments=16, axis='X')
    for k in range(4): make_rot_box(f"WalkIn_Condenser_Stock_{k}", (-3.984, 7.05, 2.78), (0.016, 0.27, 0.018), ST_LT, roll=k * math.pi / 4)
    _pipe("WalkIn_Lines", [(-4.75, 7.36, 2.72), (-4.75, 7.70, 2.72), (-4.75, 7.78, 2.80), (-4.75, 7.78, 3.0)], 0.024, (0.16, 0.16, 0.17, 1.0)); _pipe("WalkIn_Lines_2", [(-4.62, 7.36, 2.70), (-4.62, 7.70, 2.70), (-4.62, 7.78, 2.78), (-4.62, 7.78, 3.0)], 0.018, (0.68, 0.42, 0.26, 1.0))
    _carton("WalkIn_Top_Stock_0", -4.30, -3.84, 7.86, 8.22, 2.605, 2.90, CARD, "E"); _carton("WalkIn_Top_Stock_1", -4.24, -3.80, 8.26, 8.60, 2.605, 2.84, CARD_DK, "E")
    # the milk crates by the walk-in (vol6 ch4: Jesse sits down, heavily, on one)
    _crate("Milk_Crate", -3.33, KS + 0.21, 0.008, (0.72, 0.28, 0.20, 1.0), yaw=0.10); _crate("Milk_Crate_2", -2.93, KS + 0.20, 0.008, (0.24, 0.36, 0.62, 1.0), yaw=-0.06); _crate("Milk_Crate_4", -2.93, KS + 0.205, 0.309, (0.72, 0.28, 0.20, 1.0), yaw=0.05)
    # brooms and the mop on the walk-in's north face, the bucket under them
    bx("Mop_Rail", -4.86, -3.92, y1 + 0.010, y1 + 0.045, 1.50, 1.56, ST_DK)
    for i, (x, hc) in enumerate(((-4.72, (0.78, 0.66, 0.42, 1.0)), (-4.44, (0.30, 0.44, 0.62, 1.0)), (-4.10, (0.78, 0.66, 0.42, 1.0)))):
        make_cyl(f"Mop_Handles_Stock_{i}", (x, y1 + 0.040, 1.03), 0.016, 1.30, hc, segments=8); bx(f"Mop_Handles_Stock_c{i}", x - 0.03, x + 0.03, y1 + 0.012, y1 + 0.062, 1.49, 1.57, IRON)
    make_prism("Mop_Broom", (-4.72, y1 + 0.045, 0.0), [(-0.05, 0.42), (-0.14, 0.14), (0.14, 0.14), (0.05, 0.42)], 0.055, (0.80, 0.68, 0.40, 1.0), axis="Y"); bx("Mop_Brush", -4.59, -4.29, y1 + 0.022, y1 + 0.085, 0.27, 0.40, (0.20, 0.22, 0.26, 1.0)); _hung("Mop_Head", -4.10, y1 + 0.022, 0.46, 0.26, 0.30, (0.82, 0.80, 0.72, 1.0), "N", seed=2, bunch=0.45)
    def bucket():
        make_prism("mb", (-4.32, y1 + 0.36, 0.23), [(-0.15, -0.11), (0.15, -0.11), (0.19, 0.15), (-0.19, 0.15)], 0.27, (0.90, 0.72, 0.18, 1.0), axis="Y"); bx("mbr", -4.52, -4.12, y1 + 0.215, y1 + 0.505, 0.37, 0.395, (0.84, 0.64, 0.14, 1.0)); bx("mbw", -4.515, -4.34, y1 + 0.24, y1 + 0.48, 0.38, 0.56, (0.80, 0.60, 0.14, 1.0)); bx("mbd", -4.325, -4.14, y1 + 0.235, y1 + 0.485, 0.386, 0.397, (0.34, 0.33, 0.30, 1.0))
        make_tube("mbh", [(-4.43, y1 + 0.25, 0.54), (-4.43, y1 + 0.25, 0.80), (-4.43, y1 + 0.47, 0.80), (-4.43, y1 + 0.47, 0.54)], 0.013, ST_DK, segments=6)
        for u in (-0.13, 0.13):
            for v in (0.25, 0.47): make_cyl(f"mbc{u}{v}", (-4.32 + u, y1 + v, 0.058), 0.045, 0.030, IRON, segments=10, axis='X'); bx(f"mbf{u}{v}", -4.32 + u - 0.022, -4.32 + u + 0.022, y1 + v - 0.018, y1 + v + 0.018, 0.06, 0.13, IRON)
    _one("Mop_Bucket", bucket)


def _south_wall():
    """the partition's kitchen side west of the pass: hooks with the aprons, a prep table with the mixer and the slicer, a shelf"""
    bx("Apron_Rail", -3.52, -2.72, KS + 0.010, KS + 0.036, 1.74, 1.82, (0.52, 0.40, 0.28, 1.0))
    for i, (x, c, w, h) in enumerate(((-3.38, (0.88, 0.86, 0.80, 1.0), 0.40, 0.74), (-3.12, (0.24, 0.26, 0.30, 1.0), 0.38, 0.80), (-2.85, (0.86, 0.84, 0.78, 1.0), 0.40, 0.70))):
        make_tube(f"Apron_Rail_Stock_{i}", [(x, KS + 0.036, 1.80), (x, KS + 0.085, 1.78), (x, KS + 0.095, 1.81)], 0.012, ST_DK, segments=6); _hung(f"Apron_Stock_{i}", x, KS + 0.030, 1.79, w, h, c, "N", seed=i * 2.3)
    x0, x1, d = -2.58, -0.72, 0.62
    bx("Bench_Top", x0, x1, KS + 0.012, KS + d, 0.885, 0.925, ST_LT); bx("Bench_Splash", x0, x1, KS + 0.010, KS + 0.035, 0.925, 1.06, ST_LT); bx("Bench_Shelf", x0 + 0.05, x1 - 0.05, KS + 0.05, KS + d - 0.05, 0.27, 0.30, ST_DK); bx("Bench_Edge", x0 - 0.006, x1 + 0.006, KS + d - 0.02, KS + d + 0.008, 0.865, 0.930, ST)
    for i, (x, y) in enumerate(((x0 + 0.05, KS + 0.06), (x1 - 0.05, KS + 0.06), (x0 + 0.05, KS + d - 0.06), (x1 - 0.05, KS + d - 0.06))): make_cyl(f"Bench_Stock_Leg_{i}", (x, y, 0.445), 0.022, 0.88, ST_MD, segments=10); make_taper_cyl(f"Bench_Stock_Foot_{i}", (x, y, 0.034), 0.030, 0.022, 0.05, ST_DK, segments=8)
    # the mixer: base, column, head, bowl, hook
    mx, my = -2.24, KS + 0.32
    def mixer():
        c = (0.72, 0.73, 0.72, 1.0)
        make_soft_box("xb", (mx, my, 0.955), (0.36, 0.42, 0.06), c, round=0.25, rings=6, segments=14); bx("xc", mx - 0.075, mx + 0.075, my - 0.20, my - 0.05, 0.96, 1.36, c, chamfer=0.03); make_soft_box("xh", (mx, my + 0.0, 1.415), (0.20, 0.46, 0.17), c, round=0.40, rings=8, segments=16)
        make_lathe("xw", (mx, my + 0.10, 0.985), [(0.0, 0.0), (0.075, 0.0), (0.120, 0.05), (0.135, 0.17), (0.142, 0.175), (0.132, 0.180), (0.116, 0.06), (0.0, 0.02)], ST_LT, segments=18); make_cyl("xs", (mx, my + 0.10, 1.26), 0.030, 0.17, ST_DK, segments=10); make_blob("xd", (mx, my + 0.10, 1.07), 0.105, (0.92, 0.86, 0.70, 1.0), noise=0.15, seed=3, rings=5, segments=10, squash=0.45)
        make_cyl("xk", (mx + 0.115, my - 0.02, 1.42), 0.030, 0.035, IRON, segments=10, axis='X')
    _one("Bench_Mixer", mixer)
    sx = -1.72                                                          # the slicer
    def slicer():
        make_soft_box("sb", (sx, KS + 0.31, 0.965), (0.44, 0.40, 0.08), ST_LT, round=0.25, rings=6, segments=14); make_cyl("sw", (sx - 0.04, KS + 0.30, 1.12), 0.135, 0.022, ST_LT, segments=22, axis='X'); make_cyl("sg", (sx - 0.075, KS + 0.30, 1.12), 0.095, 0.05, ST_MD, segments=18, axis='X'); bx("sm", sx - 0.19, sx - 0.09, KS + 0.20, KS + 0.40, 1.0, 1.20, ST_MD, chamfer=0.02); make_rot_box("st", (sx + 0.10, KS + 0.31, 1.045), (0.20, 0.30, 0.022), ST_LT, pitch=-0.25); bx("sk", sx + 0.16, sx + 0.20, KS + 0.36, KS + 0.40, 1.06, 1.18, BLACK)
    _one("Bench_Slicer", slicer)
    def toaster():                                                      # a four-slot toaster and a loaf in its bag
        make_soft_box("tb", (-1.22, KS + 0.27, 1.015), (0.34, 0.28, 0.18), ST_LT, round=0.18, rings=8, segments=16)
        for k in range(4): bx(f"ts{k}", -1.34 + k * 0.068, -1.318 + k * 0.068, KS + 0.17, KS + 0.37, 1.098, 1.108, BLACK)
        bx("tl", -1.275, -1.165, KS + 0.405, KS + 0.425, 0.975, 1.005, IRON)
    _one("Bench_Toaster", toaster)
    for i, x in enumerate((-0.93, -0.82)): make_soft_box(f"Bench_Loaf_Stock_{i}", (x, KS + 0.27, 0.985), (0.11, 0.32, 0.12), (0.82, 0.64, 0.40, 1.0) if i else (0.86, 0.72, 0.50, 1.0), round=0.40, rings=7, segments=12)
    for i, (a, b, h, c, l) in enumerate(((-2.46, -2.10, 0.34, (0.86, 0.87, 0.84, 1.0), (0.24, 0.40, 0.60, 1.0)), (-2.06, -1.70, 0.28, (0.88, 0.84, 0.72, 1.0), (0.66, 0.24, 0.20, 1.0)), (-1.24, -0.86, 0.32, (0.86, 0.87, 0.84, 1.0), (0.34, 0.50, 0.40, 1.0)))): _tub(f"Bench_Tub_Stock_{i}", a, b, KS + 0.12, KS + 0.50, 0.30, h, c, l)
    make_lathe("Bench_Pot", (-1.48, KS + 0.31, 0.30), [(0.0, 0.0), (0.165, 0.0), (0.172, 0.010), (0.172, 0.250), (0.182, 0.256), (0.180, 0.266), (0.160, 0.264), (0.158, 0.030), (0.0, 0.020)], ST_LT, segments=18)
    # the shelf over the bench: to-go boxes, cans, tubs, sheet-pan paper
    bx("Bench_Overshelf", x0, x1, KS + 0.010, KS + 0.33, 1.555, 1.585, ST_LT); bx("Bench_Overshelf_Lip", x0, x1, KS + 0.322, KS + 0.340, 1.545, 1.612, ST)
    for i, x in enumerate((x0 + 0.12, (x0 + x1) / 2.0, x1 - 0.12)): make_prism(f"Bench_Overshelf_Stock_{i}", (x, KS + 0.010, 1.555), [(0.0, 0.0), (0.27, 0.0), (0.03, -0.20), (0.0, -0.20)], 0.026, ST_MD, axis="X")
    for i in range(3):
        for k in range(4 - i): bx(f"Togo_Stock_{i}{k}", x0 + 0.06 + i * 0.235, x0 + 0.27 + i * 0.235, KS + 0.06, KS + 0.28, 1.585 + k * 0.062, 1.643 + k * 0.062, CHINA if (i + k) % 2 else (0.88, 0.86, 0.80, 1.0))
    for i in range(3): _can(f"Overshelf_Can_Stock_{i}", -1.72 + i * 0.17, KS + 0.17, 1.585, 0.076, 0.17, ((0.74, 0.24, 0.16, 1.0), (0.74, 0.24, 0.16, 1.0), (0.30, 0.46, 0.30, 1.0))[i])
    _tub("Overshelf_Tub_Stock_0", -1.24, -1.0, KS + 0.05, KS + 0.29, 1.585, 0.22, (0.86, 0.87, 0.84, 1.0), (0.24, 0.40, 0.60, 1.0)); _tub("Overshelf_Tub_Stock_1", -0.97, -0.76, KS + 0.05, KS + 0.29, 1.585, 0.16, (0.86, 0.87, 0.84, 1.0), (0.66, 0.24, 0.20, 1.0))
    # papers clipped over the bench (blank: the week's schedule, no lettering)
    bx("Note_Board", -2.06, -1.16, KS + 0.010, KS + 0.032, 2.10, 2.62, (0.62, 0.46, 0.30, 1.0)); bx("Note_Board_Rim_Stock_B", -2.09, -1.13, KS + 0.008, KS + 0.042, 2.07, 2.10, COL_WOOD); bx("Note_Board_Rim_Stock_T", -2.09, -1.13, KS + 0.008, KS + 0.042, 2.62, 2.65, COL_WOOD); bx("Note_Board_Rim_Stock_L", -2.09, -2.06, KS + 0.008, KS + 0.042, 2.10, 2.62, COL_WOOD); bx("Note_Board_Rim_Stock_R", -1.16, -1.13, KS + 0.008, KS + 0.042, 2.10, 2.62, COL_WOOD)
    for i, (u, w, z, h, c) in enumerate(((-2.00, 0.24, 2.18, 0.34, CHINA), (-1.70, 0.20, 2.30, 0.24, (0.94, 0.86, 0.52, 1.0)), (-1.46, 0.24, 2.16, 0.36, CHINA), (-1.68, 0.15, 2.13, 0.14, (0.74, 0.84, 0.86, 1.0)))): bx(f"Note_Board_Stock_{i}", u, u + w, KS + 0.032, KS + 0.037, z, z + h, c)


def _pass_side():
    """the pass, kitchen side: an open plate cabinet under the counter, two orders up, the heat lamp, a shelf over it"""
    a, b = -0.60, 2.0
    bx("Pass_Counter_K_Top", a - 0.01, b + 0.01, KS + 0.012, KS + 0.71, 0.875, 0.90, ST_LT); bx("Pass_Counter_K_Edge", a - 0.012, b + 0.012, KS + 0.69, KS + 0.716, 0.845, 0.904, ST)
    def cab():
        bx("pc0", a, b, KS + 0.012, KS + 0.04, 0.10, 0.875, ST_MD); bx("pck", a + 0.02, b - 0.02, KS + 0.06, KS + 0.62, 0.008, 0.10, IRON)
        for k, x in enumerate((a, a + 0.857, a + 1.713, b - 0.03)): bx(f"pcs{k}", x, x + 0.03, KS + 0.04, KS + 0.69, 0.10, 0.875, ST)
        for k, z in enumerate((0.10, 0.475)): bx(f"pcd{k}", a + 0.012, b - 0.012, KS + 0.045, KS + 0.68, z, z + 0.03, ST_LT)
    _one("Pass_Counter_K", cab)
    for i, (x, z, r, n) in enumerate(((-0.40, 0.505, 0.135, 11), (-0.08, 0.505, 0.135, 8), (0.46, 0.505, 0.11, 13), (0.74, 0.505, 0.11, 9), (0.99, 0.505, 0.09, 12), (-0.40, 0.13, 0.135, 14), (-0.08, 0.13, 0.135, 12))): _plates(f"Pass_Stack_Stock_{i}", x, KS + 0.44, z, r, n, CHINA if i % 3 else (0.88, 0.86, 0.80, 1.0), seg=12)
    for i in range(8): _mug(f"Pass_Mugs_Stock_{i}", 1.24 + 0.105 * (i % 4), KS + 0.56 - 0.12 * (i // 4), 0.505, down=True)
    for i in range(8): _mug(f"Pass_Mugs_Stock_u{i}", 1.24 + 0.105 * (i % 4), KS + 0.56 - 0.12 * (i // 4), 0.597, down=True)
    _carton("Pass_Box_Stock_0", 0.36, 0.70, KS + 0.22, KS + 0.60, 0.13, 0.42, CARD, "N"); _carton("Pass_Box_Stock_1", 0.76, 1.05, KS + 0.24, KS + 0.60, 0.13, 0.36, CARD_DK, "N"); _tub("Pass_Box_Stock_2", 1.26, 1.58, KS + 0.22, KS + 0.62, 0.13, 0.26, (0.44, 0.45, 0.47, 1.0), (0.38, 0.39, 0.41, 1.0)); _tub("Pass_Box_Stock_3", 1.62, 1.92, KS + 0.22, KS + 0.62, 0.13, 0.20, (0.44, 0.45, 0.47, 1.0), (0.38, 0.39, 0.41, 1.0))
    for pi, px in enumerate((0.15, 0.55)):
        _plates(f"Pass_Plate_{pi}", px, KS + 0.38, 0.90, 0.135, 1)
        _one(f"Pass_Plate_{pi}_Burger", lambda: _burger("pb", px - 0.045, KS + 0.37, 0.912)); _one(f"Pass_Plate_{pi}_Fries", lambda: _fries("pf", px + 0.06, KS + 0.40, 0.912, 0.048, seed=pi + 3))
    _open_box("Pass_Tray_Stock", 1.02, 1.44, KS + 0.22, KS + 0.54, 0.90, 0.925, 0.014, (0.42, 0.30, 0.22, 1.0)); _plates("Pass_Tray_Stock_Plate", 1.14, KS + 0.38, 0.914, 0.10, 1); make_soft_box("Pass_Tray_Stock_Toast", (1.14, KS + 0.38, 0.938), (0.12, 0.11, 0.028), (0.80, 0.58, 0.32, 1.0), yaw=0.4, round=0.3, rings=6, segments=12); _mug("Pass_Tray_Stock_Mug", 1.33, KS + 0.36, 0.914)
    for i in range(3): make_soft_box(f"Pass_Napkins_Stock_{i}", (1.72, KS + 0.40, 0.913 + 0.024 * i), (0.20, 0.17, 0.024), CHINA if i % 2 else (0.88, 0.86, 0.82, 1.0), yaw=0.08 * i, round=0.2, rings=5, segments=10)
    # the heat lamp: a trough with its glowing rod, on two brackets under the lintel
    make_prism("Pass_HeatLamp", (0.7, KS + 0.13, 1.90), [(-0.10, -0.035), (-0.085, -0.035), (-0.055, 0.020), (0.055, 0.020), (0.085, -0.035), (0.10, -0.035), (0.075, 0.050), (-0.075, 0.050)], 2.40, ST_DK, axis="X"); make_cyl("Pass_HeatLamp_Glow", (0.7, KS + 0.13, 1.882), 0.020, 2.30, (1.0, 0.48, 0.22, 1.0), segments=8, axis='X')
    for i, x in enumerate((-0.51, 1.91)): bx(f"Pass_HeatLamp_End_Stock_{i}", x - 0.014, x + 0.014, KS + 0.025, KS + 0.235, 1.855, 1.955, ST_MD)
    for bi, bx_ in enumerate((-0.4, 0.7, 1.8)): bx(f"Pass_HeatLamp_Bracket_{bi}", bx_ - 0.018, bx_ + 0.018, KS, KS + 0.15, 1.945, 2.02, ST_DK)
    # over the opening: the kitchen's own ticket strip, then a shelf of paper cups and boxes
    bx("Pass_Strip_K", -0.55, 1.95, KS + 0.0, KS + 0.016, 2.04, 2.24, ST); bx("Pass_Strip_K_Rail", -0.5, 1.9, KS + 0.014, KS + 0.044, 2.205, 2.24, ST_DK)
    for i, x in enumerate((-0.32, -0.20, 0.08, 0.98, 1.12, 1.58)): bx(f"Pass_Strip_K_Stock_{i}", x - 0.05, x + 0.05, KS + 0.014, KS + 0.030, 2.065 + 0.012 * (i % 3), 2.21, (0.95, 0.93, 0.85, 1.0))
    bx("Pass_Overshelf", -0.55, 1.95, KS, KS + 0.36, 2.40, 2.43, ST_LT)
    for i, x in enumerate((-0.42, 0.70, 1.82)): make_prism(f"Pass_Overshelf_Stock_{i}", (x, KS, 2.40), [(0.0, 0.0), (0.30, 0.0), (0.03, -0.14), (0.0, -0.14)], 0.026, ST_MD, axis="X")
    for i, (u, w, h, c) in enumerate(((-0.48, 0.42, 0.30, CARD), (0.0, 0.34, 0.24, CARD_DK), (0.86, 0.40, 0.32, CARD), (1.46, 0.36, 0.26, CARD_DK))): _carton(f"Pass_Overshelf_Stock_b{i}", u, u + w, KS + 0.03, KS + 0.33, 2.43, 2.43 + h, c, "N")
    for i in range(4): make_taper_cyl(f"Pass_Overshelf_Stock_c{i}", (0.44 + 0.105 * i, KS + 0.18, 2.43 + (0.20 if i % 2 else 0.16)), 0.048, 0.038, 0.40 if i % 2 else 0.32, CHINA, segments=12)
    # beside it: the extinguisher, the light switch, a clipboard
    ex, ey = 2.17, KS + 0.105
    make_lathe("Extinguisher_K_Body", (ex, ey, 0.92), [(0.0, 0.0), (0.066, 0.0), (0.074, 0.012), (0.074, 0.330), (0.062, 0.375), (0.026, 0.400), (0.024, 0.425), (0.0, 0.425)], (0.72, 0.16, 0.13, 1.0), segments=16)
    def head():
        make_cyl("eh", (ex, ey, 1.365), 0.026, 0.05, ST_DK, segments=10); make_rot_box("el", (ex + 0.045, ey, 1.400), (0.13, 0.028, 0.018), BLACK, pitch=-0.22); bx("em", ex - 0.02, ex + 0.10, ey - 0.013, ey + 0.013, 1.365, 1.381, BLACK); make_cyl("eg", (ex - 0.002, ey + 0.030, 1.368), 0.020, 0.018, CHINA, segments=10, axis='Y')
        make_tube("eo", [(ex - 0.02, ey, 1.375), (ex - 0.075, ey + 0.01, 1.360), (ex - 0.095, ey + 0.01, 1.28), (ex - 0.092, ey + 0.01, 1.08)], 0.014, BLACK, segments=8); make_taper_cyl("en", (ex - 0.092, ey + 0.01, 1.035), 0.026, 0.016, 0.10, BLACK, segments=10); bx("eb", ex - 0.03, ex + 0.03, KS + 0.010, KS + 0.045, 1.0, 1.30, ST_MD); bx("ec", ex - 0.078, ex + 0.078, ey - 0.02, ey + 0.076, 1.13, 1.155, ST_MD); bx("eq", ex - 0.045, ex + 0.045, ey + 0.066, ey + 0.076, 1.0, 1.10, CHINA)
    _one("Extinguisher_K_Head", head)
    make_light_switch("Switch_Kitchen", (2.86, PART_Y), axis='X', face_sign=1, aged=True)
    bx("Clipboard_K", 2.48, 2.72, KS + 0.010, KS + 0.028, 1.36, 1.71, (0.46, 0.32, 0.20, 1.0)); bx("Clipboard_K_Sheet", 2.495, 2.705, KS + 0.028, KS + 0.034, 1.375, 1.67, CHINA); bx("Clipboard_K_Clip", 2.55, 2.65, KS + 0.026, KS + 0.046, 1.665, 1.705, ST_DK)


def _island():
    """mid-kitchen: the plating island. Clear at its SE corner: Ben's phone lies there in ch6 (Island_Phone)"""
    ix, iy, hw, hd = 0.65, 8.30, 1.25, 0.38
    make_box("Prep_Top", (ix, iy, 0.925), (2.5, 0.76, 0.05), ST_LT); bx("Prep_Hem_Stock_S", ix - hw - 0.006, ix + hw + 0.006, iy - hd - 0.008, iy - hd + 0.02, 0.888, 0.934, ST); bx("Prep_Hem_Stock_N", ix - hw - 0.006, ix + hw + 0.006, iy + hd - 0.02, iy + hd + 0.008, 0.888, 0.934, ST)
    make_box("Prep_Undershelf", (ix, iy, 0.265), (2.36, 0.64, 0.035), ST_DK)
    for li, (ox, oy) in enumerate(((-1.18, -0.32), (1.18, -0.32), (-1.18, 0.32), (1.18, 0.32))): make_cyl(f"Prep_Leg_{li}", (ix + ox, iy + oy, 0.46), 0.024, 0.88, ST, segments=12); make_lathe(f"Prep_Foot_Stock_{li}", (ix + ox, iy + oy, 0.008), [(0.0, 0.0), (0.034, 0.0), (0.030, 0.025), (0.026, 0.055), (0.0, 0.055)], ST_DK, segments=10); make_cyl(f"Prep_Foot_Stock_c{li}", (ix + ox, iy + oy, 0.265), 0.034, 0.075, ST_MD, segments=10)
    for si, (ox, n) in enumerate(((0.80, 8), (1.09, 5))): _plates(f"Prep_Plates_{si}", ix + ox, iy + 0.17, 0.95, 0.135, n)
    for bi, (ox, col) in enumerate(((-0.95, (0.74, 0.14, 0.10, 1.0)), (-0.86, (0.90, 0.72, 0.16, 1.0)), (-0.77, (0.94, 0.92, 0.88, 1.0)))):
        make_lathe(f"Prep_Squeeze_{bi}", (ix + ox, iy + 0.25, 0.95), [(0.0, 0.0), (0.032, 0.0), (0.035, 0.010), (0.035, 0.140), (0.024, 0.156), (0.022, 0.166), (0.012, 0.192), (0.009, 0.222), (0.0, 0.222)], col, segments=12)
    make_box("Prep_CuttingBoard", (ix - 0.35, iy - 0.05, 0.962), (0.50, 0.34, 0.024), (0.92, 0.91, 0.86, 1.0))
    make_lathe("Prep_Tomato", (ix - 0.22, iy + 0.03, 0.974), [(0.0, 0.0), (0.026, 0.002), (0.041, 0.022), (0.038, 0.044), (0.018, 0.056), (0.0, 0.052)], (0.80, 0.22, 0.16, 1.0), segments=14); make_lathe("Prep_Greens_Stock_t", (ix - 0.13, iy + 0.06, 0.974), [(0.0, 0.0), (0.026, 0.002), (0.040, 0.022), (0.037, 0.044), (0.018, 0.055), (0.0, 0.051)], (0.82, 0.26, 0.17, 1.0), segments=14)
    for i in range(5): make_rot_box(f"Prep_Greens_Stock_s{i}", (ix - 0.47 + 0.035 * i, iy - 0.07, 0.984 + 0.003 * (i % 2)), (0.016, 0.072, 0.05), (0.84, 0.30, 0.20, 1.0), pitch=0.9)
    make_blob("Prep_Greens_Stock_l", (ix - 0.90, iy - 0.10, 1.015), 0.095, (0.48, 0.66, 0.32, 1.0), noise=0.26, seed=8, rings=6, segments=11, squash=0.72); make_blob("Prep_Greens_Stock_o", (ix - 1.06, iy + 0.02, 0.995), 0.050, (0.88, 0.82, 0.66, 1.0), noise=0.05, seed=2, rings=5, segments=10, squash=0.92); make_blob("Prep_Greens_Stock_p", (ix - 1.02, iy - 0.20, 0.995), 0.050, (0.62, 0.30, 0.40, 1.0), noise=0.05, seed=4, rings=5, segments=10, squash=0.92)
    make_box("Prep_Knife_Stock_b", (ix - 0.36, iy - 0.17, 0.982), (0.22, 0.038, 0.016), ST_LT, chamfer=0.0); make_box("Prep_Knife_Stock_h", (ix - 0.19, iy - 0.17, 0.988), (0.12, 0.026, 0.026), BLACK)
    make_cyl("Prep_Wrap_Roll", (ix - 0.33, iy + 0.27, 0.998), 0.045, 0.46, (0.80, 0.84, 0.86, 1.0), segments=12, axis='X'); bx("Prep_Wrap_Box", ix - 0.57, ix - 0.09, iy + 0.21, iy + 0.33, 0.95, 0.985, (0.30, 0.44, 0.60, 1.0))
    def pans():                                                         # a rail of six small pans: pickles, onions, bacon …
        bx("pr", ix - 0.02, ix + 0.62, iy - 0.09, iy + 0.15, 0.95, 1.01, ST_MD)
        for i, c in enumerate(((0.46, 0.54, 0.24, 1.0), (0.86, 0.80, 0.66, 1.0), (0.62, 0.30, 0.22, 1.0), (0.80, 0.24, 0.18, 1.0))):
            x = ix + 0.065 + 0.156 * i; bx(f"pr{i}", x - 0.070, x + 0.070, iy - 0.080, iy + 0.140, 1.008, 1.026, ST_LT); make_blob(f"pf{i}", (x, iy + 0.03, 1.024), 0.070, c, noise=0.32, seed=30 + i, rings=4, segments=9, squash=0.34)
    _one("Prep_Pans", pans)
    def towel(): make_soft_box("pt", (ix - 0.62, iy - 0.30, 0.963), (0.28, 0.15, 0.026), (0.82, 0.82, 0.78, 1.0), yaw=0.12, round=0.35, rings=6, segments=12); bx("pth", ix - 0.75, ix - 0.50, iy - hd - 0.030, iy - hd - 0.008, 0.74, 0.955, (0.82, 0.82, 0.78, 1.0))
    _one("Prep_Towel", towel)
    for k, (a, b, h, c) in enumerate(((-1.10, -0.66, 0.24, CARD), (-0.60, -0.20, 0.28, CARD_DK), (0.62, 1.06, 0.22, CARD))): _carton(f"Prep_Undershelf_Stock_{k}", ix + a, ix + b, iy - 0.26, iy + 0.26, 0.283, 0.283 + h, c, "S")
    make_lathe("Prep_Undershelf_Pot", (ix + 0.02, iy, 0.283), [(0.0, 0.0), (0.165, 0.0), (0.172, 0.010), (0.172, 0.230), (0.182, 0.236), (0.180, 0.246), (0.160, 0.244), (0.158, 0.030), (0.0, 0.020)], ST_LT, segments=18)
    for i in range(3): make_lathe(f"Prep_Undershelf_Bowls_Stock_{i}", (ix + 0.40, iy + 0.02, 0.283 + 0.035 * i), [(0.0, 0.0), (0.075, 0.0), (0.165, 0.085), (0.172, 0.088), (0.160, 0.092), (0.070, 0.012), (0.0, 0.010)], ST_LT if i % 2 else ST, segments=18)


def _east_side():
    """E side: the back office door (vol6_ch4), the dish pit past it, the back door's corner"""
    oy, ow = 7.4, 0.95; wd = (0.48, 0.38, 0.28, 1.0)
    bx("Office_Door", KE - 0.042, KE - 0.002, oy - ow / 2.0, oy + ow / 2.0, 0.015, 2.09, wd, chamfer=0.0)
    for i, (a, b, c, d) in enumerate(((oy - 0.36, oy + 0.36, 0.24, 0.92), (oy - 0.36, oy + 0.36, 1.08, 1.94))):
        for k, (e, f, g, h) in enumerate(((a, b, c, c + 0.035), (a, b, d - 0.035, d), (a, a + 0.035, c + 0.035, d - 0.035), (b - 0.035, b, c + 0.035, d - 0.035))): bx(f"Office_Door_Stock_{i}{k}", KE - 0.056, KE - 0.042, e, f, g, h, shade(wd, 0.82))
    bx("Office_Door_Kick", KE - 0.048, KE - 0.042, oy - 0.43, oy + 0.43, 0.03, 0.20, ST_MD)
    def frame_():
        bx("of0", KE - 0.065, KE, oy - ow / 2.0 - 0.085, oy - ow / 2.0 - 0.002, 0.008, 2.18, COL_WOOD); bx("of1", KE - 0.065, KE, oy + ow / 2.0 + 0.002, oy + ow / 2.0 + 0.085, 0.008, 2.18, COL_WOOD); bx("of2", KE - 0.075, KE, oy - ow / 2.0 - 0.10, oy + ow / 2.0 + 0.10, 2.095, 2.20, COL_WOOD)
    _one("Office_Door_Frame", frame_)
    make_cyl("Office_Door_Plate", (KE - 0.048, 7.05, 1.05), 0.034, 0.014, (0.62, 0.56, 0.34, 1.0), segments=14, axis='X'); make_tube("Office_Door_Knob", [(KE - 0.045, 7.05, 1.05), (KE - 0.095, 7.05, 1.05), (KE - 0.100, 7.09, 1.05), (KE - 0.100, 7.17, 1.045)], 0.014, (0.72, 0.66, 0.40, 1.0), segments=8)
    make_box("Office_Door_Closer", (KE - 0.085, 7.62, 2.03), (0.055, 0.24, 0.055), ST_DK); make_tube("Office_Door_Closer_Arm", [(KE - 0.09, 7.56, 2.055), (KE - 0.16, 7.40, 2.10), (KE - 0.07, 7.25, 2.13)], 0.012, ST_DK, segments=6)
    for z in (0.30, 1.05, 1.85): make_cyl(f"Office_Door_Hinge_Stock_{z}", (KE - 0.050, oy + ow / 2.0 + 0.004, z), 0.016, 0.10, ST_MD, segments=8)
    # staff hooks by the swing door: a jacket, a cap, an apron
    bx("Hook_Rail", 4.52, 5.28, KS + 0.010, KS + 0.036, 1.70, 1.78, COL_WOOD)
    for i, (x, c, w, h) in enumerate(((4.66, (0.28, 0.34, 0.44, 1.0), 0.42, 0.78), (4.92, (0.88, 0.86, 0.80, 1.0), 0.38, 0.72))): make_tube(f"Hook_Rail_Stock_{i}", [(x, KS + 0.036, 1.76), (x, KS + 0.085, 1.74), (x, KS + 0.095, 1.77)], 0.012, ST_DK, segments=6); _hung(f"Hook_Cloth_Stock_{i}", x, KS + 0.030, 1.75, w, h, c, "N", seed=3 + i * 1.7)
    make_tube("Hook_Rail_Stock_2", [(5.17, KS + 0.036, 1.76), (5.17, KS + 0.085, 1.74), (5.17, KS + 0.095, 1.77)], 0.012, ST_DK, segments=6); make_blob("Hook_Cap", (5.17, KS + 0.105, 1.70), 0.095, (0.60, 0.22, 0.18, 1.0), noise=0.04, seed=1, rings=6, segments=12, squash=0.85); make_prism("Hook_Cap_Brim", (5.17, KS + 0.15, 1.635), [(-0.075, 0.0), (0.075, 0.0), (0.06, 0.075), (0.0, 0.10), (-0.06, 0.075)], 0.018, (0.52, 0.18, 0.15, 1.0), axis="Z")
    # ── the dish pit: a three-bowl sink with doors under it, the pre-rinse, racks on the shelf ──
    y0, y1 = 8.30, 10.05; yc = (y0 + y1) / 2.0; xf = KE - 0.70
    make_box("Dish_Sink_Body", (KE - 0.36, yc, 0.44), (0.66, y1 - y0 - 0.02, 0.66), ST); bx("Dish_Sink_Plinth", KE - 0.64, KE - 0.02, y0 + 0.05, y1 - 0.05, 0.008, 0.115, IRON)
    basins = [(8.47, 8.90), (8.95, 9.38), (9.43, 9.86)]; bx0, bx1 = KE - 0.62, KE - 0.14; zt = 0.87
    def top():
        bx("dt0", xf, bx0, y0 - 0.01, y1 + 0.01, zt - 0.10, zt, ST_LT); bx("dt1", bx1, KE - 0.012, y0 - 0.01, y1 + 0.01, zt - 0.10, zt, ST_LT); cur = y0 - 0.01
        for i, (a, b) in enumerate(basins + [(y1 + 0.01, y1 + 0.01)]): bx(f"dtm{i}", bx0, bx1, cur, a, zt - 0.10, zt, ST_LT); cur = b
        bx("dtr", xf - 0.012, xf + 0.014, y0 - 0.012, y1 + 0.012, zt - 0.03, zt + 0.030, ST); bx("dte0", xf, KE - 0.012, y0 - 0.014, y0 + 0.008, zt, zt + 0.030, ST); bx("dte1", xf, KE - 0.012, y1 - 0.008, y1 + 0.014, zt, zt + 0.030, ST)
    _one("Dish_Sink_Top", top)
    for i, (a, b) in enumerate(basins): make_box(f"Dish_Sink_Basin_{i}", ((bx0 + bx1) / 2.0, (a + b) / 2.0, zt - 0.115), (bx1 - bx0, b - a, 0.03), ((0.72, 0.78, 0.80, 1.0), (0.46, 0.52, 0.55, 1.0), (0.42, 0.45, 0.47, 1.0))[i], chamfer=0.0)
    for i in range(11): make_blob(f"Dish_Suds_Stock_{i}", (KE - 0.55 + 0.085 * (i % 5) + 0.02 * (i // 5), 8.53 + 0.115 * (i // 4) + 0.03 * (i % 3), zt - 0.092), 0.050 + 0.012 * (i % 3), (0.92, 0.93, 0.92, 1.0), noise=0.2, seed=i, rings=4, segments=8, squash=0.5)
    _plates("Dish_Plates_Stock_0", KE - 0.40, 9.14, zt - 0.10, 0.13, 6)
    for i, by_ in enumerate((8.69, 9.17, 9.65)):
        make_box(f"Dish_Sink_Door_{i}", (KE - 0.70, by_, 0.42), (0.035, 0.44, 0.56), ST_LT); _pull(f"Dish_Sink_Pull_{i}", (KE - 0.716, by_ - 0.10, 0.62), (KE - 0.716, by_ + 0.10, 0.62), (-0.035, 0, 0), ST_DK, r=0.012)
        make_tube(f"Dish_Sink_Faucet_{i}", [(KE - 0.085, by_, zt), (KE - 0.085, by_, zt + 0.22), (KE - 0.115, by_, zt + 0.275), (KE - 0.20, by_, zt + 0.29), (KE - 0.285, by_, zt + 0.265), (KE - 0.30, by_, zt + 0.20)], 0.014, ST_LT, segments=8) if i != 2 else None
        for sg in (-1, 1): make_box(f"Dish_Tap_Stock_{i}{sg}", (KE - 0.085, by_ + sg * 0.08, zt + 0.025), (0.055, 0.030, 0.030), ST_LT)
    make_box("Dish_Backsplash", (KE - 0.017, yc, 1.085), (0.014, y1 - y0 + 0.02, 0.43), ST)
    # the pre-rinse: riser, spring, a hose in one swing down to the spray head
    ry = 9.65
    make_cyl("Dish_Sprayer_Riser", (KE - 0.085, ry, zt + 0.30), 0.017, 0.60, ST_LT, segments=10)
    make_tube("Dish_Sprayer_Hose", [(KE - 0.085, ry, zt + 0.58), (KE - 0.095, ry, zt + 0.70), (KE - 0.150, ry, zt + 0.77), (KE - 0.235, ry, zt + 0.77), (KE - 0.300, ry, zt + 0.70), (KE - 0.320, ry, zt + 0.56), (KE - 0.320, ry, zt + 0.40)], 0.021, ST_DK, segments=8)
    make_lathe("Dish_Sprayer_Head", (KE - 0.320, ry, zt + 0.28), [(0.0, 0.0), (0.040, 0.0), (0.042, 0.018), (0.024, 0.040), (0.022, 0.120), (0.0, 0.124)], BLACK, segments=12); bx("Dish_Sprayer_Clip", KE - 0.325, KE - 0.08, ry - 0.013, ry + 0.013, zt + 0.425, zt + 0.452, ST_LT)
    make_box("Dish_Shelf", (KE - 0.21, yc, 1.785), (0.40, 1.90, 0.03), ST_LT)
    for bi, by_ in enumerate((yc - 0.80, yc, yc + 0.80)): bx(f"Dish_Shelf_Bracket_{bi}", KE - 0.36, KE - 0.010, by_ - 0.014, by_ + 0.014, 1.715, 1.772, ST_MD)
    rk = (0.30, 0.42, 0.58, 1.0)
    for ri, by_ in enumerate((8.56, 9.10, 9.64)):                       # racks of glasses and cups, a lattice of cells
        def rack():
            _open_box("dr", KE - 0.40, KE - 0.02, by_ - 0.25, by_ + 0.25, 1.80, 1.90, 0.020, rk, shade(rk, 0.6))
            for k in range(1, 4): bx(f"drx{k}", KE - 0.40 + 0.095 * k - 0.008, KE - 0.40 + 0.095 * k + 0.008, by_ - 0.24, by_ + 0.24, 1.815, 1.885, shade(rk, 0.86))
            for k in range(1, 5): bx(f"dry{k}", KE - 0.39, KE - 0.03, by_ - 0.25 + 0.10 * k - 0.008, by_ - 0.25 + 0.10 * k + 0.008, 1.815, 1.885, shade(rk, 0.86))
            bx("drl", KE - 0.41, KE - 0.40, by_ - 0.10, by_ + 0.10, 1.85, 1.885, shade(rk, 1.25))
        _one(f"Dish_Rack_{ri}", rack)
        for k in range(12 if ri != 1 else 8): make_lathe(f"Dish_Cups_Stock_{ri}{k}", (KE - 0.353 + 0.095 * (k % 4), by_ - 0.20 + 0.10 * (k // 4) + (0.05 if ri else 0.0), 1.82), [(0.0, 0.0), (0.036, 0.0), (0.032, 0.125), (0.0, 0.127)], (0.82, 0.88, 0.90, 1.0) if ri else CHINA, segments=9)
    def tub():
        _open_box("bt", KE - 0.62, KE - 0.18, 8.98 - 0.02, 9.36, zt + 0.004, zt + 0.13, 0.016, (0.40, 0.41, 0.43, 1.0))
    _one("Bus_Tub", tub)
    def dishes():
        _plates("bd0", KE - 0.48, 9.10, zt + 0.02, 0.10, 6); _plates("bd1", KE - 0.30, 9.20, zt + 0.02, 0.095, 4)
        for k, (u, v) in enumerate(((0.44, 9.27), (0.55, 9.26), (0.26, 9.04))): _mug(f"bm{k}", KE - u, v, zt + 0.022)
        make_rot_box("bf", (KE - 0.36, 9.06, zt + 0.095), (0.18, 0.022, 0.014), ST_LT, yaw=0.7, pitch=0.3)
    _one("Bus_Tub_Dishes", dishes)
    for i, (y, c, h) in enumerate(((9.93, (0.24, 0.46, 0.70, 1.0), 0.25), (10.00, (0.86, 0.72, 0.24, 1.0), 0.21))): make_lathe(f"Dish_Soap_Stock_{i}", (KE - 0.30 + 0.12 * i, y - 0.02, zt), [(0.0, 0.0), (0.042, 0.0), (0.045, 0.012), (0.045, h * 0.70), (0.020, h * 0.86), (0.020, h), (0.0, h)], c, segments=12)
    # a floor sink with a bar grate, the bin by the pass
    def drain():
        x, y = KE - 0.98, 9.18
        bx("fd0", x - 0.13, x + 0.13, y - 0.13, y + 0.13, 0.0085, 0.011, (0.16, 0.15, 0.15, 1.0))
        for k, (a, b, c, d) in enumerate(((-0.145, 0.145, -0.145, -0.12), (-0.145, 0.145, 0.12, 0.145), (-0.145, -0.12, -0.12, 0.12), (0.12, 0.145, -0.12, 0.12))): bx(f"fdr{k}", x + a, x + b, y + c, y + d, 0.008, 0.017, ST_MD)
        for k in range(5): bx(f"fdb{k}", x - 0.12, x + 0.12, y - 0.097 + 0.045 * k, y - 0.080 + 0.045 * k, 0.010, 0.016, ST_DK)
    _one("Floor_Drain", drain)
    tx, ty = 2.68, KS + 0.325
    make_lathe("Trash_K_Body", (tx, ty, 0.075), [(0.0, 0.0), (0.215, 0.0), (0.225, 0.02), (0.265, 0.62), (0.285, 0.63), (0.285, 0.665), (0.255, 0.665), (0.245, 0.50), (0.0, 0.46)], (0.40, 0.44, 0.42, 1.0), segments=20)
    make_lathe("Trash_K_Bag", (tx, ty, 0.66), [(0.289, 0.0), (0.297, 0.015), (0.293, 0.085), (0.262, 0.092), (0.245, 0.070), (0.225, -0.06), (0.0, -0.09), (0.0, -0.10), (0.24, -0.075), (0.262, 0.045), (0.289, 0.060)], (0.13, 0.13, 0.14, 1.0), segments=20); make_blob("Trash_K_Fill", (tx, ty, 0.60), 0.20, (0.72, 0.68, 0.60, 1.0), noise=0.42, seed=6, rings=6, segments=12, squash=0.32)
    make_cyl("Trash_K_Dolly", (tx, ty, 0.062), 0.235, 0.028, IRON, segments=18)
    for k in range(4): make_cyl(f"Trash_K_Stock_{k}", (tx + 0.17 * math.cos(k * 1.57 + 0.8), ty + 0.17 * math.sin(k * 1.57 + 0.8), 0.030), 0.024, 0.030, BLACK, segments=8, axis='X')
    for sg in (-1, 1): _pull(f"Trash_K_Stock_h{sg}", (tx + sg * 0.262, ty - 0.06, 0.60), (tx + sg * 0.262, ty + 0.06, 0.60), (sg * 0.045, 0, 0), (0.36, 0.40, 0.38, 1.0), r=0.013)
    # paper goods on the N wall's E end, W of the back door (its frame begins at x 4.165)
    px0, px1, py0, py1 = 3.17, 4.07, KN - 0.45, KN - 0.03; lv = (0.32, 0.86, 1.38, 1.84)
    _shelf_unit("Paper_Shelf", px0, px1, py0, py1, lv, 1.92)
    for i, (z, a, w, h, c) in enumerate(((0, 0.04, 0.42, 0.34, CARD), (0, 0.48, 0.38, 0.30, CARD_DK), (1, 0.04, 0.36, 0.28, (0.86, 0.84, 0.78, 1.0)), (2, 0.40, 0.46, 0.28, CARD), (3, 0.05, 0.42, 0.24, CARD_DK), (3, 0.50, 0.34, 0.30, CARD))): _carton(f"Paper_Goods_Stock_{i}", px0 + a, px0 + a + w, py0 + 0.03, py1 - 0.03, lv[z], lv[z] + h, c, "S")
    for i in range(6): make_lathe(f"Paper_Rolls_Stock_{i}", (px0 + 0.51 + 0.135 * (i % 3), py0 + 0.11 + 0.15 * (i // 3), lv[1]), [(0.0, 0.0), (0.060, 0.0), (0.062, 0.004), (0.062, 0.24), (0.058, 0.245), (0.024, 0.245), (0.022, 0.20), (0.0, 0.20)], CHINA, segments=12)
    for i in range(3): make_taper_cyl(f"Paper_Cups_Stock_{i}", (px0 + 0.09 + 0.10 * i, py0 + 0.12, lv[2] + 0.17), 0.044, 0.036, 0.34, CHINA if i % 2 else (0.72, 0.24, 0.18, 1.0), segments=12); make_taper_cyl(f"Paper_Cups_Stock_b{i}", (px0 + 0.09 + 0.10 * i, py0 + 0.27, lv[2] + 0.15), 0.044, 0.036, 0.30, CHINA, segments=12)
    # the corner by the back door: the breaker panel, the pull station, conduit; pipes along the E wall over the sink
    make_box("Breaker_Panel", (KE - 0.055, 10.44, 1.62), (0.09, 0.38, 0.62), (0.56, 0.58, 0.58, 1.0)); bx("Breaker_Door", KE - 0.112, KE - 0.100, 10.28, 10.60, 1.36, 1.88, (0.62, 0.64, 0.64, 1.0)); bx("Breaker_Latch", KE - 0.122, KE - 0.112, 10.30, 10.33, 1.58, 1.66, ST_DK)
    _pipe("Breaker_Conduit", [(KE - 0.045, 10.40, 1.93), (KE - 0.045, 10.40, 2.98)], 0.020)
    make_box("Pull_Station", (KE - 0.032, 10.72, 1.25), (0.045, 0.10, 0.13), (0.72, 0.16, 0.13, 1.0)); bx("Pull_Station_Bar", KE - 0.066, KE - 0.054, 10.69, 10.75, 1.24, 1.265, CHINA)
    # both end in an elbow into the wall over the dish shelf, clear of the calendar
    _pipe("Wall_Pipe_Hot", [(KE + 0.02, 8.36, 2.26), (KE - 0.03, 8.36, 2.26), (KE - 0.05, 8.38, 2.26), (KE - 0.05, 10.16, 2.26), (KE - 0.05, 10.20, 2.30), (KE - 0.05, 10.20, 2.98)], 0.019, (0.66, 0.42, 0.28, 1.0)); _pipe("Wall_Pipe_Cold", [(KE + 0.02, 8.36, 2.37), (KE - 0.03, 8.36, 2.37), (KE - 0.05, 8.38, 2.37), (KE - 0.05, 10.06, 2.37), (KE - 0.05, 10.10, 2.41), (KE - 0.05, 10.10, 2.98)], 0.019, (0.58, 0.60, 0.60, 1.0))
    for i, y in enumerate((8.52, 9.15, 9.85)): bx(f"Wall_Pipe_Stock_{i}", KE - 0.028, KE, y - 0.018, y + 0.018, 2.20, 2.43, ST_DK); bx(f"Wall_Pipe_Stock_c{i}", KE - 0.075, KE - 0.028, y - 0.016, y + 0.016, 2.235, 2.40, ST_DK) if i == 1 else None
    make_box("Water_Heater_Valve", (KE - 0.05, 8.80, 2.315), (0.055, 0.05, 0.15), (0.72, 0.24, 0.18, 1.0))


def build_beyond_glass_2026_08_k3():
    """D5 · something through every window. W + N glass show the
    PARKING LOT — including the Louisiana pickup that sits in the
    Pit Stop lot with a driver who never enters (Ben's list, item
    2, vol6_ch3). S glass shows the road + the strip across it.
    Cheap silhouette band geometry; fog and glass do the rest."""
    # ── The lot, west of the building (out the booth windows) ──
    make_box("Lot_Asphalt_W", (-9.5, 8.05, -0.02), (7.6, 18.1, 0.04), (0.30, 0.30, 0.32, 1.0))
    # (pass 800) stalls 3.0 m on centre with the cars IN them: the stripes ran
    # under the cars (2.0 / 4.4 / 6.8 against cars at 1.9 / 4.35 / 6.6) and
    # the three stood 0.5-0.7 m apart
    for si, sy in enumerate([-0.1, 2.9, 5.9, 8.9]):
        # (dividers run with the cars, nose-in toward the building: along x)
        make_box(f"Lot_Stripe_W_{si}", (-8.2, sy, 0.005), (5.0, 0.10, 0.01), (0.86, 0.84, 0.78, 1.0))
    # Two parked cars + THE LOUISIANA PICKUP (nose-in, engine cold,
    # driver never enters) framed by the W_Mid booth window.
    # (pass 71, 2026-10-11) the two cars and THE LOUISIANA PICKUP ("a black pickup with
    # Louisiana plates", vol6_ch2 — the driver never enters) as vehicles, nose-in to
    # the building, where the booth windows look at them (they were box silhouettes)
    make_car("Lot_Car_A", -7.95, 1.4, 4.2, (0.32, 0.34, 0.40, 1.0), along="X", background=True)
    make_car("Lot_Car_B", -7.95, 7.4, 4.2, (0.62, 0.60, 0.56, 1.0), along="X", hatch=True, background=True)
    make_car("Lot_LA_Pickup", -8.3, 4.4, 4.8, (0.10, 0.10, 0.11, 1.0), pickup=True, along="X")
    # Lot light pole + far treeline wall (edge-of-set).
    make_cyl("Lot_Pole", (-11.5, 4.5, 3.0), 0.09, 6.0, (0.40, 0.40, 0.42, 1.0), segments=8)
    make_box("Lot_Pole_Head", (-11.2, 4.5, 6.0), (0.7, 0.25, 0.18), (0.30, 0.30, 0.32, 1.0))
    # (2026-10-07: the windows are cut — a 4.4 m slab at 8 m filled them;
    # a field past the lot and a low treeline far enough back for sky)
    make_box("Lot_Field_W", (-23.95, 10.5, -0.03), (21.1, 52.0, 0.04), (0.36, 0.40, 0.26, 1.0))
    make_box("Lot_Treeline_W", (-34.6, 10.5, 1.0), (0.6, 52.0, 2.0), (0.22, 0.28, 0.19, 1.0))
    # ── North strip (out the kitchen window): the lot corner Ben
    # catalogues + the same treeline running behind ──
    # (2026-10-09: the building runs 2 m further N; the back lot with it)
    make_box("Lot_Asphalt_N", (0.65, ROOM_D + 5.6, -0.02), (14.0, 11.0, 0.04), (0.30, 0.30, 0.32, 1.0))   # (pass 65) y 11.1..22.1
    make_box("Lot_Field_N", (-0.15, ROOM_D + 17.6, -0.03), (26.5, 13.0, 0.04), (0.36, 0.40, 0.26, 1.0))   # (pass 65) past the fence at 22.1
    make_box("Lot_Treeline_N", (-2.0, ROOM_D + 24.3, 1.0), (30.0, 0.6, 2.0), (0.22, 0.28, 0.19, 1.0))
    # "Dumpster at two-fifteen": the enclosure out back, framed by Ben's window
    dmx, dmy = -1.0, ROOM_D + 3.0
    make_box("Lot_Dumpster_Body", (dmx, dmy, 0.65), (1.9, 1.1, 1.3), (0.22, 0.36, 0.26, 1.0))
    make_box("Lot_Dumpster_Lid", (dmx, dmy, 1.33), (1.95, 1.15, 0.06), (0.12, 0.12, 0.12, 1.0))
    make_box("Lot_Enclosure_N", (dmx, dmy + 0.85, 0.9), (3.0, 0.2, 1.8), (0.60, 0.58, 0.54, 1.0))
    for nm, ox in (("W", -1.40), ("E", 1.40)):
        make_box(f"Lot_Enclosure_{nm}", (dmx + ox, dmy + 0.10, 0.9), (0.2, 1.3, 1.8), (0.60, 0.58, 0.54, 1.0))
    make_box("Lot_Pallet", (dmx + 2.2, dmy + 0.3, 0.07), (1.2, 1.0, 0.14), (0.58, 0.46, 0.30, 1.0))
    # a sedan nose-in to the back wall, the NexCorp van's empty bay beside it
    cx_, cy_ = -6.6, ROOM_D + 3.6
    make_box("Lot_Car_C_Body", (cx_, cy_, 0.55), (1.75, 4.2, 0.55), (0.56, 0.54, 0.50, 1.0))
    make_box("Lot_Car_C_Cabin", (cx_, cy_ + 0.30, 1.02), (1.6, 2.2, 0.45), (0.56, 0.54, 0.50, 1.0))
    for wx_ in (-0.80, 0.80):
        for wy_ in (-1.45, 1.45):
            make_cyl(f"Lot_Car_C_Wheel_{wx_:+.1f}_{wy_:+.1f}", (cx_ + wx_, cy_ + wy_, 0.30), 0.30, 0.24, (0.10, 0.10, 0.11, 1.0), axis='X', segments=10)
    for si, sx_ in enumerate((-7.8, -5.4, 2.2)):
        make_box(f"Lot_Stripe_N_{si}", (sx_, ROOM_D + 3.4, 0.005), (0.10, 4.4, 0.01), (0.86, 0.84, 0.78, 1.0))


def build_back_country_k3():
    """What Ben's window, the back door and the booth windows look out on past the lot: it was a strip of field that
    stopped 13 m behind the fence, with nothing under it at the corners. Now the same country the back lot is painted
    in (tools/splat/stages/land_pit_stop.json has the same places): the alley behind the other shops of the strip, a
    board fence, power poles, a mown strip and its ditch, the back fences and the roofs of a street of houses, live
    oaks, more roofs, woods; to the west a dry field with cedar scrub and a side road. North of y -0.1 only."""
    GRASS, DRY, ASPH, CON, WOOD = (0.44, 0.48, 0.29, 1.0), (0.50, 0.49, 0.33, 1.0), (0.32, 0.32, 0.33, 1.0), (0.60, 0.58, 0.53, 1.0), (0.52, 0.45, 0.37, 1.0)
    def bx(n, x0, x1, y0, y1, z0, z1, c): make_box(n, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (x1 - x0, y1 - y0, z1 - z0), c, chamfer=0.0)      # far off: plain edges
    rnd = random.Random(8); g = ((0.28, 0.40, 0.22, 1.0), (0.32, 0.44, 0.24, 1.0), (0.25, 0.36, 0.21, 1.0))
    bx("Country_Ground_N", -150.0, 150.0, -0.10, 160.0, -0.30, -0.045, GRASS); bx("Country_Ground_S", -150.0, 150.0, -160.0, -0.10, -0.30, -0.17, GRASS)
    bx("Country_Dry", -92.0, -13.4, 12.0, 38.0, -0.20, -0.030, DRY); bx("Country_Side_Road", -99.0, -92.0, -5.0, 160.0, -0.20, -0.02, ASPH)
    bx("Country_Lot_NW", -13.3, -6.35, 17.1, 22.1, -0.20, -0.004, ASPH); bx("Country_Passage", 7.65, 13.6, -0.9, 22.1, -0.20, -0.004, ASPH); bx("Country_Alley", 13.6, 88.0, 11.6, 22.1, -0.20, -0.004, shade(ASPH, 0.94))
    # the other shops of the strip, their backs and the end that faces the Pit Stop: service doors, vents, meters, dumpsters
    for i, (a, b, y0, y1, h, c) in enumerate(((13.8, 31.2, -0.7, 11.9, 4.3, (0.76, 0.73, 0.66, 1.0)), (32.0, 61.0, -1.3, 11.7, 5.0, (0.66, 0.54, 0.47, 1.0)), (62.0, 86.0, -0.6, 11.4, 4.2, (0.72, 0.66, 0.56, 1.0)))):
        n = f"Country_Strip_{i}"; dk = shade(c, 0.74)
        bx(f"{n}_Body", a, b, y0, y1, -0.05, h, c); bx(f"{n}_Stock_Cope", a - 0.10, b + 0.10, y0 - 0.10, y1 + 0.10, h - 0.04, h + 0.18, (0.54, 0.51, 0.47, 1.0)); bx(f"{n}_Stock_Foot", a - 0.05, b + 0.05, y0 - 0.05, y1 + 0.05, -0.05, 0.50, dk)
        for k in range(int((b - a) / 5.8)):
            u = a + 2.4 + 5.8 * k
            bx(f"{n}_Stock_Door_{k}", u - 0.50, u + 0.50, y1, y1 + 0.06, 0.05, 2.15, ((0.40, 0.44, 0.42, 1.0), (0.46, 0.40, 0.34, 1.0), (0.36, 0.40, 0.48, 1.0))[(k + i) % 3]); bx(f"{n}_Stock_DoorCase_{k}", u - 0.60, u + 0.60, y1, y1 + 0.09, 2.15, 2.27, dk); bx(f"{n}_Stock_Step_{k}", u - 0.80, u + 0.80, y1, y1 + 1.0, -0.05, 0.06, CON)
            bx(f"{n}_Stock_Vent_{k}", u + 1.2, u + 2.0, y1, y1 + 0.14, 2.60, 3.20, (0.56, 0.58, 0.60, 1.0)); bx(f"{n}_Stock_Lamp_{k}", u - 0.12, u + 0.12, y1, y1 + 0.22, 2.50, 2.72, (0.80, 0.78, 0.70, 1.0)); bx(f"{n}_Stock_Meter_{k}", u - 1.7, u - 1.2, y1, y1 + 0.20, 0.95, 1.70, (0.50, 0.52, 0.54, 1.0)); bx(f"{n}_Stock_Conduit_{k}", u - 1.49, u - 1.41, y1, y1 + 0.08, 1.70, h, (0.50, 0.52, 0.54, 1.0))
            bx(f"{n}_Stock_Unit_{k}", u - 0.2, u + 1.6, y1 - 6.0, y1 - 4.3, h, h + 1.0, (0.64, 0.64, 0.61, 1.0))
        for k in range(3): v = y0 + 2.2 + 3.9 * k; bx(f"{n}_Stock_Pier_{k}", a - 0.10, a, v - 0.22, v + 0.22, 0.0, h, shade(c, 0.90))
    for i, (x, y, c) in enumerate(((21.5, 14.0, (0.22, 0.38, 0.27, 1.0)), (45.0, 14.0, (0.24, 0.34, 0.46, 1.0)), (68.0, 13.6, (0.22, 0.38, 0.27, 1.0)))):
        make_prism(f"Country_Bin_Stock_{i}", (x, y, 0.0), [(-0.80, 0.10), (0.85, 0.10), (0.85, 1.15), (-0.80, 1.45)], 1.9, c, axis="X"); bx(f"Country_Bin_Stock_l{i}", x - 1.0, x + 1.0, y - 0.86, y + 0.90, 1.15, 1.24, (0.15, 0.15, 0.16, 1.0)); [bx(f"Country_Bin_Stock_f{i}{s}", x + s * 0.7 - 0.08, x + s * 0.7 + 0.08, y - 0.7, y + 0.7, -0.01, 0.12, (0.15, 0.15, 0.16, 1.0)) for s in (-1, 1)]
    # fences: boards with their own tops, on posts
    def boards(n, x0, x1, y, h, w=0.95):
        k = int((x1 - x0) / w)
        for i in range(k): u = x0 + (x1 - x0) * i / k; bx(f"{n}_Stock_{i}", u, u + (x1 - x0) / k - 0.03, y - 0.03, y + 0.03, -0.05, h + rnd.uniform(-0.03, 0.05), shade(WOOD, rnd.uniform(0.86, 1.10)))
        for z in (0.45, h - 0.35): bx(f"{n}_Stock_Rail_{z:.2f}", x0, x1, y - 0.09, y - 0.03, z, z + 0.10, shade(WOOD, 0.78))
        for i in range(k // 3 + 1): u = x0 + 0.05 + 3 * w * i; bx(f"{n}_Stock_Post_{i}", u, u + 0.10, y - 0.14, y - 0.03, -0.05, h + 0.06, shade(WOOD, 0.72))
    boards("Country_Fence_Alley", 7.7, 88.0, 22.15, 1.8); boards("Country_Fence_Homes", -60.0, 96.0, 41.0, 1.9, 1.3)
    bx("Country_Ditch", -110.0, 110.0, 35.1, 37.7, -0.20, -0.028, (0.35, 0.37, 0.25, 1.0))
    for i in range(7):
        x = -72.0 + 26.0 * i; make_taper_cyl(f"Country_Pole_{i}", (x, 25.6, 4.3), 0.17, 0.12, 8.8, (0.40, 0.33, 0.26, 1.0), segments=8); bx(f"Country_Pole_Stock_a{i}", x - 0.08, x + 0.08, 24.4, 26.8, 7.8, 7.96, (0.36, 0.29, 0.23, 1.0)); bx(f"Country_Pole_Stock_b{i}", x - 0.08, x + 0.08, 24.7, 26.5, 7.1, 7.24, (0.36, 0.29, 0.23, 1.0))
        if i % 2: make_cyl(f"Country_Pole_Stock_c{i}", (x + 0.36, 25.6, 6.5), 0.24, 0.80, (0.56, 0.57, 0.58, 1.0), segments=10)
    # houses: backs and roofs, two streets of them
    def home(n, x, y, w, d, h, c, roof, near):
        bx(f"{n}_Stock_b", x - w / 2, x + w / 2, y - d / 2, y + d / 2, -0.05, h, c); make_gable(f"{n}_Stock_r", (x, y, h + 1.15), (w + 0.9, d + 1.0, 2.3), roof, ridge_axis='X'); bx(f"{n}_Stock_c", x + w * 0.22, x + w * 0.22 + 0.8, y - 0.5, y + 0.3, h + 0.6, h + 2.9, shade(c, 0.72))
        if near:
            for j, (u, ww, z0, z1) in enumerate(((-0.33, 1.6, 1.0, 2.2), (-0.10, 0.8, 1.4, 2.2), (0.14, 1.9, 0.05, 2.15), (0.37, 1.4, 1.0, 2.2))): bx(f"{n}_Stock_w{j}", x + u * w - ww / 2 - 0.09, x + u * w + ww / 2 + 0.09, y - d / 2 - 0.05, y - d / 2, z0 - 0.09 if z0 > 0.1 else 0.0, z1 + 0.09, (0.84, 0.82, 0.76, 1.0)); bx(f"{n}_Stock_g{j}", x + u * w - ww / 2, x + u * w + ww / 2, y - d / 2 - 0.08, y - d / 2, z0, z1, (0.30, 0.36, 0.40, 1.0))
    cols = ((0.76, 0.72, 0.64, 1.0), (0.65, 0.66, 0.58, 1.0), (0.66, 0.48, 0.40, 1.0), (0.78, 0.76, 0.70, 1.0)); roofs = ((0.35, 0.31, 0.30, 1.0), (0.42, 0.37, 0.33, 1.0), (0.32, 0.33, 0.35, 1.0))
    for i in range(9): home(f"Country_Home_{i}", -58.0 + 18.4 * i, 52.0 + (i % 3) * 0.9, 11.0 + (i * 7 % 4), 8.4, 2.9, cols[i % 4], roofs[i % 3], True)
    for i in range(10): home(f"Country_Home_Far_{i}", -84.0 + 19.0 * i, 84.0 + (i % 2) * 2.0, 12.5, 8.6, 3.0, cols[(i + 2) % 4], roofs[(i + 1) % 3], False)
    for i in range(3): home(f"Country_Home_West_{i}", -112.0, 14.0 + 21.0 * i, 10.0, 12.0, 3.0, cols[i], roofs[i], False)
    # live oaks in the yards, scrub in the field, the woods all round
    def crown(n, x, y, z, r, c, s): make_blob(n, (x, y, z), r, c, noise=0.26, seed=s, rings=4, segments=7, squash=0.80)
    for i, (x, y, h) in enumerate(((-49.0, 45.6, 7.6), (-30.5, 46.0, 8.2), (-12.6, 45.2, 7.4), (6.5, 45.8, 8.6), (24.0, 45.4, 7.6), (43.0, 46.0, 8.4), (61.0, 45.4, 7.6), (-22.0, 63.0, 9.2), (14.0, 64.0, 9.6), (50.0, 63.0, 9.0), (-62.0, 64.0, 9.4), (-24.0, 30.5, 6.4), (30.0, 31.0, 7.0), (-46.0, 8.0, 7.2), (-60.0, 26.0, 8.0))):
        make_taper_cyl(f"Country_Oaks_Stock_t{i}", (x, y, h * 0.28), 0.26, 0.18, h * 0.58, (0.34, 0.28, 0.22, 1.0), segments=7)
        for j in range(5): a = j * 2.4 + i; d = 0.0 if j == 0 else h * 0.24; crown(f"Country_Oaks_Stock_{i}{j}", x + d * math.cos(a), y + d * math.sin(a), h * (0.76 if j == 0 else 0.62 + 0.05 * (j % 2)), h * (0.27 if j == 0 else 0.21), g[(i + j) % 3], i * 7 + j)
    for i in range(34):
        x, y = rnd.uniform(-88.0, -17.0), rnd.uniform(3.0, 33.0); r = rnd.uniform(0.5, 1.2); crown(f"Country_Scrub_Stock_{i}", x, y, r * 0.55, r, shade(g[2], rnd.uniform(0.9, 1.25)), 300 + i)
    for i in range(70):                                                # two bands of woods, west, north and east; the south has its own
        a = math.pi * (-0.06 + 1.12 * i / 69.0); d = (108.0, 126.0)[i % 2] + rnd.uniform(-4, 4); r = rnd.uniform(6.0, 8.6); crown(f"Country_Woods_{i % 2}_Stock_{i}", d * math.cos(a), 8.0 + d * math.sin(a), r * 0.55, r, shade(g[i % 3], (0.92, 0.80)[i % 2]), 400 + i)


# ── who sees what ──
# The kitchen's own views (Ben on the line) have the rebuilt kitchen, and the rebuilt dining room, storefront and
# highway one sees from it through the pass, the swing door and the front glass. The dining room's views and the back
# lot keep the building they had. What both builds make alike is there once and is in every view.
KITCHEN_VIEWS = ("pit_stop_kitchen", "pit_stop_kitchen_phone", "pit_stop_kitchen_ten")
OTHER_VIEWS = ("pit_stop_interior", "pit_stop_back_booth", "pit_stop_back_booth_bill", "pit_stop_back_lot")


def _blender():
    """True in Blender itself; the geometry audits run a builder on stand-ins"""
    import bpy
    return isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple)


def _building_before():
    build_shell(); build_windows(); build_booths(); build_counter(); build_tables(); build_partition(); build_kitchen(); build_decor(); build_ceiling_infra()
    build_detail_pass_2026_08(); build_use_states_2026_08(); build_beyond_glass_2026_08(); build_back_lot_2026_10(); build_hero_props_2026_09(); build_prints_2026_09()
    # what is outside the window (2026-10-07, _props/views.py)
    make_view("View_S", "S", 0.0, 0.0, kind="street", ground_z=0.0, seed=12, drives=((9.8, 2.2),))   # the road past the front lot; the west lot's entrance (pass 421)


def _building_k3():
    build_shell_k3(); build_windows_k3(); build_booths_k3(); build_counter_k3(); build_tables(); build_partition_k3(); build_kitchen_k3(); build_decor_k3(); build_ceiling_infra_k3()
    build_detail_pass_2026_08_k3(); build_use_states_2026_08_k3(); build_beyond_glass_2026_08_k3(); build_back_lot_2026_10(); build_hero_props_2026_09(); build_prints_2026_09()
    build_front_street_2026_12(); build_back_country_k3()      # the state highway past the front windows; the country round the rest


def _shape(o):
    """what a mesh looks like, for telling whether two are the same"""
    import hashlib
    m = o.data; M = o.matrix_world; h = hashlib.md5(); h.update(repr([tuple(round(k, 4) for k in M @ v.co) for v in m.vertices]).encode()); h.update(repr([tuple(p.vertices) for p in m.polygons]).encode())
    if m.color_attributes: h.update(repr([tuple(round(k, 3) for k in d.color) for d in m.color_attributes[0].data]).encode())
    return h.hexdigest()


_BOARDS = {"table", "shelf", "bench", "counter", "cabinet", "drawer", "door", "riser", "spandrel", "deck"}      # SurfaceKit reads these words in a part's name as wood


def _steel(objs):
    """a kitchen's grey doors, shelves and drawers are steel: say so in the name, or the game lays wood grain on them; and its floor is tile"""
    import re
    for o in objs:
        at = o.name.find("__"); head, tail = (o.name, "") if at < 0 else (o.name[:at], o.name[at:]); words = {w.lower() for w in re.findall(r"[A-Z]?[a-z]+", head)}
        if head.startswith("Kitchen_Floor"): o.name = head + "_Tile" + tail; continue
        if not (words & _BOARDS) or words & {"steel", "rag", "coffee", "napkin", "plate"} or not o.data.color_attributes: continue
        d = o.data.color_attributes[0].data; c = [sum(d[i].color[k] for i in range(0, len(d), 7)) / len(range(0, len(d), 7)) for k in range(3)]
        if max(c) - min(c) < 0.17 * max(c) and max(c) > 0.10: o.name = head + "_Steel" + tail


def _for_views(name, objs, views):
    """objs are in these views only: they hang under an empty whose name tags them (Background3D._strip_other_preset_lights)"""
    import bpy
    if not objs: return
    e = bpy.data.objects.new(name + "".join("__" + v for v in views), None)
    if len(e.name) < len(name) + sum(len(v) + 2 for v in views):          # a Blender before 5.0 cuts a name at 63 letters: two shorter empties, the parts linked under both
        bpy.data.objects.remove(e); k = len(views) // 2; twins = []
        for o in objs: t = o.copy(); bpy.context.scene.collection.objects.link(t); twins.append(t)
        _for_views(name + "_a", objs, views[:k]); _for_views(name + "_b", twins, views[k:]); return
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e


def _parts(build):
    """for the audits: every part build() makes, as (maker, name, the rest), the parts of the shared kits too; nothing is made yet"""
    G = globals(); was = []; out = []; kits = {getattr(f, "__module__", "") for f in G.values() if callable(f)}
    leaf = lambda f: callable(f) and (getattr(f, "__module__", "") == "_props.geometry" or getattr(f, "__module__", "").endswith("_audit"))
    for space in [G] + [vars(sys.modules[k]) for k in sorted(kits) if k.startswith("_props.") and k != "_props.geometry" and k in sys.modules]:
        for n in [n for n in space if n.startswith("make_") and leaf(space[n])]:
            was.append((space, n, space[n])); space[n] = (lambda f: lambda name, *a, **k: out.append((f, str(name), a, k)))(space[n])
    try: build()
    finally:
        for space, n, f in was: space[n] = f
    return out


def _audit_parts():
    """as main() does with the meshes: what both buildings make alike is in every view, the rest carries its views in its name"""
    old, new = _parts(_building_before), _parts(_building_k3); key = lambda p: (p[1], repr(p[2:])); a, b = {key(p) for p in old}, {key(p) for p in new}
    for f, n, x, k in old: f(n if key((f, n, x, k)) in b else n + "".join("__" + v for v in OTHER_VIEWS), *x, **k)
    for f, n, x, k in new:
        if key((f, n, x, k)) not in a: f(n + "".join("__" + v for v in KITCHEN_VIEWS), *x, **k)


def main():
    clear_scene()
    if not _blender():
        _audit_parts()
    else:
        import bpy
        def made(build):
            was = set(bpy.data.objects); build(); join_stock(); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in was and o.type == 'MESH']
        before = made(_building_before); names = {o: o.name for o in before}
        for o in before: o.name = "was " + o.name                          # so that the new building's parts find each other by name
        after = made(_building_k3); same = {}
        for o in [o for o in after if o.name.startswith(("Lot_Field_", "Lot_Treeline_"))]: after.remove(o); bpy.data.objects.remove(o)      # the country has its own ground and woods; the old field lay over the highway
        for o in before: same.setdefault((names[o], _shape(o)), o)
        both = set()
        for o in list(after):
            twin = same.get((o.name, _shape(o)))
            if twin is not None and twin not in both: both.add(twin); after.remove(o); bpy.data.objects.remove(o)
        _steel(after); taken = set(names.values())
        for o in after:
            if o.name in taken: q = o.name.split("__"); o.name = "__".join([q[0] + "_k3"] + q[1:])                     # the old part keeps the name the pictures on its surface ask for (HeroArt)
        for o in before: o.name = names[o]
        _for_views("Before", [o for o in before if o not in both], OTHER_VIEWS); _for_views("Kitchen3", after, KITCHEN_VIEWS)
        print("[build_pit_stop_interior] in every view %d parts, in the kitchen's %d, in the others %d" % (len(both), len(after), len(before) - len(both)))
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/pit_stop_interior.glb"))
    print(f"\n[build_pit_stop_interior] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
