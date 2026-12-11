"""Centro Groceries stockroom + loading dock — vol6 placement script.

Diego's night-shift back-of-house. Canon (vol6 ch18): "the room at
the back of the store with the high ceiling and the bare fluorescent
tubes and the small dead-quiet of a room that has no customers in it
at any hour." Canon (ch10/ch16): the dock door he steps out of for
his second break at five/six AM — "The dock is empty. The truck has
not come yet."

One GLB serves two Background3D presets:
  centro_stockroom — interior among the racks under the tubes
  centro_dock      — outside on the empty dock apron, pre-dawn, the
                     open roll-up door spilling fluorescent light

Hero features: two steel pallet-rack rows with boxed stock, a pallet
of shrink-wrapped cases mid-floor with a pallet jack parked in it, a
hand truck, the OPEN roll-up dock door (coil above) with rubber dock
bumpers outside, bare twin-tube fluorescent fixtures (emissive — the
tscn Omnis sit under them), the swing door to the store with its
porthole, a time-clock + punch-card rack by it.

Coordinate frame: Blender Z-up. y=0 is the store-side (south) wall
with the swing door; +Y runs toward the dock; the dock wall is at
y=ROOM_D with the apron beyond. Walls at x=±ROOM_W/2. glTF export
remaps to Godot (x, z, -y).
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import make_rot_box, clear_scene, make_box, make_cyl, make_taper_cyl, make_blob, export_glb
from _props.structure import make_floor, make_wall, make_ceiling

# ── High back-of-house footprint ──
ROOM_W = 7.0      # x ∈ [-3.5, 3.5]
ROOM_D = 8.0      # y ∈ [0, 8.0]  (dock wall at y=8.0)
CEIL = 4.6

COL_WALL = (0.52, 0.53, 0.50, 1.0)      # painted CMU grey-green
COL_BASE = (0.34, 0.35, 0.33, 1.0)
COL_FLOOR = (0.46, 0.46, 0.47, 1.0)     # sealed concrete
COL_SEAM = (0.36, 0.36, 0.38, 1.0)
COL_STRIPE = (0.72, 0.62, 0.16, 1.0)    # safety-yellow floor stripe
COL_RACK = (0.20, 0.30, 0.48, 1.0)      # blue rack uprights
COL_BEAM = (0.72, 0.42, 0.14, 1.0)      # orange rack beams
COL_DECK = (0.46, 0.36, 0.24, 1.0)      # particle-board decking
COL_BOX = (0.55, 0.42, 0.28, 1.0)       # kraft cardboard
COL_BOX_DK = (0.44, 0.33, 0.22, 1.0)
COL_TAPE = (0.62, 0.58, 0.50, 1.0)
COL_WRAP = (0.66, 0.70, 0.74, 0.55)     # shrink wrap
COL_PALLET = (0.48, 0.38, 0.24, 1.0)
COL_STEEL = (0.34, 0.35, 0.38, 1.0)
COL_STEEL_DK = (0.17, 0.17, 0.19, 1.0)
COL_JACK = (0.62, 0.16, 0.12, 1.0)      # pallet-jack red
COL_DOOR = (0.58, 0.58, 0.56, 1.0)      # roll-up door galvanized
COL_RUBBER = (0.10, 0.10, 0.11, 1.0)
COL_TUBE = (0.92, 0.96, 0.94, 1.0)      # lit fluorescent — blooms
COL_FIXTURE = (0.60, 0.60, 0.58, 1.0)
COL_SWING = (0.44, 0.48, 0.44, 1.0)     # store swing door
COL_APRON = (0.40, 0.40, 0.42, 1.0)     # dock apron concrete (night)
COL_CARD = (0.80, 0.76, 0.66, 1.0)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4,
               size_y=ROOM_D + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # Safety stripe lane from swing door to dock
    make_box("Floor_Stripe_W", (-1.35, ROOM_D / 2.0, 0.004), (0.08, ROOM_D - 0.6, 0.004), COL_STRIPE)
    make_box("Floor_Stripe_E", (0.55, ROOM_D / 2.0, 0.004), (0.08, ROOM_D - 0.6, 0.004), COL_STRIPE)
    pal = {"wall": COL_WALL, "baseboard": COL_BASE}
    for nm, x, bb in [("Wall_W", -ROOM_W / 2.0, +1), ("Wall_E", +ROOM_W / 2.0, -1)]:
        make_wall(nm, (x, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL,
                  axis='Y', palette=pal, baseboard_face_sign=bb)
    # South wall split around the swing door to the store
    make_wall("Wall_S_W", (-(ROOM_W / 4.0 + 0.55), 0.0, 0),
              length=ROOM_W / 2.0 - 1.10, height=CEIL, axis='X', palette=pal, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W / 4.0 + 0.55), 0.0, 0),
              length=ROOM_W / 2.0 - 1.10, height=CEIL, axis='X', palette=pal, baseboard_face_sign=+1)
    make_box("Wall_S_Above", (0.0, 0.0, CEIL - 0.65), (2.4, 0.20, 1.30), COL_WALL)
    # North (dock) wall split around the big roll-up opening
    dock_w = 3.0
    side = (ROOM_W - dock_w) / 2.0
    make_wall("Wall_N_W", (-(dock_w / 2.0 + side / 2.0), ROOM_D, 0),
              length=side, height=CEIL, axis='X', palette=pal, baseboard_face_sign=-1)
    make_wall("Wall_N_E", (+(dock_w / 2.0 + side / 2.0), ROOM_D, 0),
              length=side, height=CEIL, axis='X', palette=pal, baseboard_face_sign=-1)
    make_box("Wall_N_Above", (0.0, ROOM_D, CEIL - 0.55), (dock_w + 0.4, 0.20, 1.10), COL_WALL)
    make_ceiling("Ceil", (0.0, ROOM_D / 2.0, CEIL), size_x=ROOM_W + 0.4,
                 size_y=ROOM_D + 0.4, with_grid=False, with_stains=True)


def build_dock():
    """The OPEN roll-up door, its coil, the bumpers, and the empty
    apron outside — 'The dock is empty. The truck has not come yet.'"""
    dock_w = 3.0
    # Rolled coil above the opening
    make_cyl("Dock_Coil", (0.0, ROOM_D - 0.10, CEIL - 1.32), 0.22, dock_w,   # ends inside the tracks; under the header (2026-09-22: 7 cm into it)
             COL_DOOR, segments=14, axis='X')
    # Door tracks
    for sgn in (-1, 1):
        make_box(f"Dock_Track_{sgn:+d}", (sgn * (dock_w / 2.0 + 0.08), ROOM_D - 0.06,
                 (CEIL - 1.1) / 2.0 + 0.2), (0.06, 0.10, CEIL - 1.1), COL_STEEL_DK)
    # Slab edge: interior floor is dock-height; apron drops 1.1 m
    make_box("Dock_EdgeGuard", (0.0, ROOM_D + 0.06, 0.03), (dock_w, 0.10, 0.06), COL_STRIPE)
    make_box("Dock_Face", (0.0, ROOM_D + 0.25, -0.55), (dock_w + 2.4, 0.5, 1.10), COL_BASE)
    for sgn in (-1, 1):
        make_box(f"Dock_Bumper_{sgn:+d}", (sgn * (dock_w / 2.0 - 0.25), ROOM_D + 0.55,
                 -0.35), (0.45, 0.16, 0.5), COL_RUBBER)
    # Apron pad + a painted truck-lane stripe, otherwise EMPTY
    make_box("Apron", (0.0, ROOM_D + 3.6, -1.12), (ROOM_W + 6.0, 6.4, 0.06), COL_APRON)
    for k in range(2):
        make_box(f"Apron_Lane_{k}", (-1.5 + k * 3.0, ROOM_D + 3.6, -1.088),
                 (0.10, 5.8, 0.006), COL_STRIPE)
    # Dock light on the outside wall over the door
    make_box("DockLamp_Arm", (1.2, ROOM_D + 0.16, 3.6), (0.06, 0.30, 0.06), COL_STEEL_DK)
    make_cyl("DockLamp_Head", (1.2, ROOM_D + 0.34, 3.52), 0.10, 0.14, COL_STEEL_DK,
             segments=10, axis='Y')
    make_cyl("DockLamp_Lens", (1.2, ROOM_D + 0.42, 3.52), 0.075, 0.02,
             (0.95, 0.80, 0.50, 1.0), segments=10, axis='Y')
    # A stack of empty pallets waiting outside, right of the door
    from _props.objects import make_pallet
    for k in range(4):
        make_pallet(f"Apron_Pallet_{k}", -2.9, ROOM_D + 1.4, -1.09 + k * 0.146, w=1.1, l=1.1)   # (pass 454) west: the dock door's landing is east · (pass 455) slatted


def _rack_row(prefix, x, y0, y1):
    """A pallet-rack row along Y at fixed x: blue uprights, orange
    beams at two levels, particle decking, kraft boxes."""
    levels = [1.15, 2.45]
    bays = int((y1 - y0) / 2.4)
    for b in range(bays + 1):
        yy = y0 + b * 2.4
        for dx in (-0.55, 0.55):
            make_box(f"{prefix}_Up_{b}_{dx:+.1f}", (x + dx, yy, 1.7),
                     (0.09, 0.09, 3.4), COL_RACK)
    for b in range(bays):
        cy = y0 + b * 2.4 + 1.2
        for lz in levels:
            for dx in (-0.55, 0.55):
                make_box(f"{prefix}_Beam_{b}_{lz:.1f}_{dx:+.1f}", (x + dx, cy, lz),
                         (0.07, 2.25, 0.10), COL_BEAM)
            make_box(f"{prefix}_Deck_{b}_{lz:.1f}", (x, cy, lz + 0.07),
                     (1.10, 2.25, 0.03), COL_DECK)
        # ground level + both shelf levels get box loads
        for lz, dz in ((0.0, 0.0), (levels[0], 0.085), (levels[1], 0.085)):
            for bx_i in range(3):
                for by_i in range(2):
                    if (b * 7 + bx_i * 3 + by_i + int(lz * 10)) % 5 == 4:
                        continue  # a picked slot
                    h = 0.42 + 0.10 * ((bx_i + by_i + b) % 3)
                    make_box(f"{prefix}_Box_{b}_{lz:.1f}_{bx_i}_{by_i}",
                             (x - 0.33 + bx_i * 0.33, cy - 0.5 + by_i * 1.0,
                              lz + dz + h / 2.0 + 0.005),   # on the floor / the deck (2026-09-22: 2 cm up, 58 boxes)
                             (0.30, 0.42, h),
                             COL_BOX if (bx_i + by_i) % 2 == 0 else COL_BOX_DK)
                    make_box(f"{prefix}_Tape_{b}_{lz:.1f}_{bx_i}_{by_i}",
                             (x - 0.33 + bx_i * 0.33, cy - 0.5 + by_i * 1.0,
                              lz + dz + h + 0.009),   # on the box's lid
                             (0.30, 0.06, 0.008), COL_TAPE)


def build_racks():
    _rack_row("RackW", -2.55, 0.8, 7.2)
    _rack_row("RackE", 2.55, 2.2, 4.6)   # (pass 454) one bay: its second stood across the dock door


def build_floor_stock():
    """Mid-floor: pallet of shrink-wrapped cases with the jack parked
    in it, a hand truck against the east rack, a broom leaning."""
    px, py = -0.45, 5.2
    from _props.objects import make_pallet
    make_pallet("Pallet", px, py, 0.0, w=1.1, l=1.1)   # (pass 455) slats, not a slab
    for r in range(2):
        for c in range(2):
            for lv in range(3):
                make_box(f"PalBox_{r}_{c}_{lv}",
                         (px - 0.26 + c * 0.52, py - 0.26 + r * 0.52, 0.34 + lv * 0.40),
                         (0.48, 0.48, 0.38), COL_BOX if (r + c + lv) % 2 else COL_BOX_DK)
    make_box("Pallet_Wrap", (px, py, 0.75), (1.06, 1.06, 1.25), COL_WRAP)
    # Pallet jack, forks in
    make_box("Jack_Fork_L", (px - 0.18, py - 0.9, 0.05), (0.16, 1.0, 0.06), COL_JACK)
    make_box("Jack_Fork_R", (px + 0.18, py - 0.9, 0.05), (0.16, 1.0, 0.06), COL_JACK)
    make_box("Jack_Body", (px, py - 1.45, 0.28), (0.44, 0.24, 0.44), COL_JACK)
    make_box("Jack_Handle", (px, py - 1.60, 0.75), (0.06, 0.06, 0.60), COL_STEEL_DK)   # against the body
    make_box("Jack_Grip", (px, py - 1.60, 1.06), (0.30, 0.05, 0.05), COL_RUBBER)
    # Hand truck against the east rack
    make_box("HandTruck_Frame", (2.55, 4.72, 0.65), (0.42, 0.06, 1.3), COL_STEEL)   # (pass 454) at the rack's new north end
    make_box("HandTruck_Toe", (2.55, 4.90, 0.04), (0.42, 0.30, 0.03), COL_STEEL_DK)
    for sgn in (-1, 1):
        make_cyl(f"HandTruck_Wheel_{sgn:+d}", (2.55 + sgn * 0.20, 4.67, 0.12),
                 0.11, 0.05, COL_RUBBER, segments=10, axis='X')
    # Broom leaning by the swing door
    make_cyl("Broom_Handle", (-2.0, 0.35, 0.735), 0.016, 1.45, COL_DECK, segments=6)   # on the floor
    make_box("Broom_Head", (-2.0, 0.42, 0.06), (0.30, 0.08, 0.12), COL_BOX_DK)


def build_store_door():
    """The swing door to the store (porthole window), the time clock
    and punch-card rack beside it — Diego's shift furniture."""
    make_box("SwingDoor", (0.0, 0.06, 1.05), (2.0, 0.08, 2.10), COL_SWING)
    make_box("SwingDoor_Seam", (0.0, 0.05, 1.05), (0.03, 0.10, 2.05), COL_STEEL_DK)
    for sgn in (-1, 1):
        make_cyl(f"SwingDoor_Port_{sgn:+d}", (sgn * 0.5, 0.055, 1.55), 0.16, 0.10,
                 (0.55, 0.62, 0.66, 0.5), segments=12, axis='Y')
        make_box(f"SwingDoor_Plate_{sgn:+d}", (sgn * 0.5, 0.055, 0.85),
                 (0.30, 0.10, 0.30), COL_STEEL)
    # Time clock + card rack (east of the door)
    make_box("TimeClock", (1.75, 0.10, 1.55), (0.30, 0.14, 0.36), COL_STEEL_DK)
    make_box("TimeClock_Face", (1.75, 0.18, 1.62), (0.20, 0.02, 0.16), COL_CARD)
    make_box("CardRack", (2.35, 0.08, 1.50), (0.44, 0.06, 0.60), COL_STEEL)
    for r in range(3):
        for c in range(4):
            make_box(f"PunchCard_{r}_{c}", (2.20 + c * 0.10, 0.12, 1.68 - r * 0.20),
                     (0.075, 0.02, 0.16), COL_CARD)


def build_fluorescents():
    """Bare twin-tube fixtures in two rows — the canon 'bare
    fluorescent tubes'. Emissive-bright so the env glow lifts them;
    the tscn Omnis hang just under the fixtures."""
    for row_x in (-1.6, 1.4):
        for fy in (1.6, 4.0, 6.4):
            make_box(f"Fix_{row_x:+.1f}_{fy:.1f}", (row_x, fy, CEIL - 0.10),
                     (0.32, 1.30, 0.07), COL_FIXTURE)
            for dx in (-0.08, 0.08):
                make_cyl(f"Tube_{row_x:+.1f}_{fy:.1f}_{dx:+.2f}",
                         (row_x + dx, fy, CEIL - 0.16), 0.022, 1.24,
                         COL_TUBE, segments=8, axis='Y')
            # conduit drop
            make_box(f"Conduit_{row_x:+.1f}_{fy:.1f}", (row_x, fy, CEIL - 0.035),
                     (0.04, 0.04, 0.07), COL_STEEL_DK)


def build_empty_pallets():
    """THE EMPTIES (vol 6 ch18; pass 702). "The pile of empty cardboard
    pallets from the produce work is on his right." · "He folds the first
    pallet. / The pallet's wood is rough at the edges. The cardboard, when
    he stomps it flat, makes the sound flattening cardboard makes" · "He
    lifts the bale's lid. He sets the cardboard inside." · "He folds the
    ninth pallet." The set had no such pile: `insert pallet` framed the
    shrink-wrapped stock mid-floor. Now: produce trays — kraft cardboard,
    open-topped, each on two rough wood runners — stacked four and five
    high on Diego's right as he comes through the swing door, between the
    door's swing and the baler.

    Draft N+1: the stacks thinning as the chapter goes (one view per
    count is too many; a twin at n141 "The fifth pallet" with four left);
    a flattened sheet on the floor by the baler's mouth; produce stencils
    on the trays' sides."""
    kraft = (0.62, 0.50, 0.34, 1.0)
    kraft_dk = (0.50, 0.40, 0.27, 1.0)
    wood = (0.52, 0.42, 0.28, 1.0)
    L, W, H, RUN = 0.80, 0.60, 0.24, 0.04
    for si, (sx, sy, n) in enumerate(((1.40, 1.55, 4), (1.40, 2.30, 5))):
        for k in range(n):
            x = sx + (0.03, -0.02, 0.04, -0.01, 0.02)[k]
            z0 = k * (RUN + H)
            p = f"Empty_Pallet_{si}_{k}"
            for r in (-1, 1):
                make_box(f"{p}_Runner_{'N' if r > 0 else 'S'}", (x, sy + r * 0.25, z0 + RUN / 2.0), (L, 0.06, RUN), wood)
            make_box(f"{p}_Floor", (x, sy, z0 + RUN + 0.006), (L, W, 0.012), kraft_dk)
            for r in (-1, 1):
                make_box(f"{p}_Side_{'N' if r > 0 else 'S'}", (x, sy + r * (W / 2.0 - 0.006), z0 + RUN + H / 2.0),
                         (L, 0.012, H), kraft)
                make_box(f"{p}_End_{'E' if r > 0 else 'W'}", (x + r * (L / 2.0 - 0.006), sy, z0 + RUN + H / 2.0),
                         (0.012, W - 0.024, H), kraft)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    THE BALE ("He is at the bale at the eighth pallet's lid when
    his hands stop."): a cardboard baler against the east wall by
    the swing door and the strapped bale on the floor beside it;
    THE HANDS as two grip-worn patches on the bale's top; and for
    the dock preset THE SMEAR ("the rust-colored thermal smear is
    visible" above the cedar on the far horizon) — a dark cedar
    band and a translucent rust band far north of the dock."""
    make_box("Baler_Body", (2.95, 1.5, 0.95), (0.90, 0.80, 1.90), (0.30, 0.34, 0.40, 1.0))
    make_box("Baler_Mouth", (2.50, 1.5, 1.20), (0.02, 0.70, 0.50), (0.12, 0.12, 0.14, 1.0))
    make_box("Cardboard_Bale", (2.90, 0.40, 0.35), (0.90, 0.70, 0.70), (0.66, 0.54, 0.38, 1.0))
    for si, sy in enumerate((0.22, 0.58)):
        # three faces of a strap ON the bale (2026-09-22: one slab
        # through it) — top run + the two side drops
        make_box(f"Bale_Strap_{si}_Top", (2.90, sy, 0.7075), (0.92, 0.04, 0.015), (0.20, 0.20, 0.22, 1.0))
        make_box(f"Bale_Strap_{si}_W", (2.4425, sy, 0.35), (0.015, 0.04, 0.70), (0.20, 0.20, 0.22, 1.0))
        make_box(f"Bale_Strap_{si}_E", (3.3575, sy, 0.35), (0.015, 0.04, 0.70), (0.20, 0.20, 0.22, 1.0))
    make_box("Hands_Bale_Grip_A", (2.75, 0.40, 0.7015), (0.12, 0.08, 0.003), (0.56, 0.46, 0.32, 1.0))
    make_box("Hands_Bale_Grip_B", (3.05, 0.40, 0.7015), (0.12, 0.08, 0.003), (0.56, 0.46, 0.32, 1.0))
    # (2026-10-05: the cedar slab and the hard orange smear bar are
    # build_dawn_east_2026_10 now — scattered cedars, a sky, a haze)
    # The dock view is an EXTERIOR now (stump-hunt horizon rule):
    # ground past the apron and receding treeline bands north.
    from _props.detail import make_far_bands
    make_box("Ground_Far_N", (0.0, 120.0, -0.03), (400.0, 220.0, 0.02), (0.15, 0.20, 0.13, 1.0))
    make_far_bands("FarTrees", (0.13, 0.20, 0.11),
                   # (2026-10-06: were 8-17 m — a wall over the horizon that hid
                   # the dawn and the smear; Texas cedar scrub is low and flat)
                   [(60.0, 90.0, 4.0, 0.90), (120.0, 150.0, 5.0, 0.70),
                    (220.0, 240.0, 6.0, 0.52), (400.0, 380.0, 7.0, 0.40)],
                   sides="N", cy=8.0, profile="treeline")


def build_dawn_east_2026_10():
    """THE VIEW FROM THE DOCK, pre-dawn (ch 10 / ch 16, 2026-10-05). "The
    cedar scrub is, at five oh-six, beginning to register as scrub rather
    than as dark. The sky behind it, to the east, is doing the particular
    pre-dawn thing the Texas sky does — not yet light, no longer dark ...
    Above the cedar, on the far horizon, the rust-colored thermal smear
    is visible." The contact sheet's darkest frame: outside the roll-up
    there was a navy background the grade crushed to black, one slab of
    'cedar' and a hard orange bar. The dock faces +Y (the story's east).

      · THE SKY as the scene's ProceduralSkyMaterial — deep blue overhead
        easing to a warm horizon where the sun will come;
      · THE SMEAR as a haze in that sky: three soft translucent rust bands,
        widest and faintest on top, over the cedar line;
      · THE CEDAR SCRUB as scattered dark cedars past the apron — near,
        then thicker, then the treeline bands.
    """
    # THE SKY itself is the scene's ProceduralSkyMaterial now (2026-10-06):
    # band boxes out past the fog were lit only by ambient and read black.
    # a haze, not a bar: seven thin overlapping veils, ragged ends, the
    # densest low and off-centre, fading upward. A sky CARD 55 m out,
    # scaled to subtend the far horizon's angle from the dock (it stands
    # over the 60 m treeline band, inside the insert audit's 40 m reach
    # of shot_insert_smear and well inside the fog)
    smear_y = 55.0
    for k, (dx, z, h, a, w) in enumerate(((2.3, 4.5, 0.7, 0.40, 23.0), (6.8, 4.85, 0.9, 0.32, 33.0),
                                          (-3.4, 5.15, 1.0, 0.24, 28.0), (5.1, 5.55, 1.5, 0.18, 48.0),
                                          (-8.0, 5.9, 1.25, 0.14, 26.0), (3.4, 6.45, 2.0, 0.10, 62.0),
                                          (11.4, 7.1, 1.7, 0.07, 40.0))):
        make_box(f"Sky_Thermal_Smear_{k}", (dx, smear_y + k * 0.5, z), (w, 0.3, h), (0.84, 0.52, 0.36, a))
    # the cedar scrub past the apron: near, then thicker
    for k in range(48):
        cx = -26.0 + (k * 7.3) % 52.0
        cy = 16.0 + (k * 11.7) % 34.0 + (k // 16) * 6.0
        if abs(cx) < 4.0 and cy < 22.0:
            continue                                   # keep the truck lane clear
        h = 1.6 + 1.6 * ((k * 37) % 10) / 10.0
        r = 0.6 + 0.5 * ((k * 13) % 7) / 7.0
        # (2026-10-08) Ashe juniper is a lumpy bush, not a cone (the contact
        # sheet read a field of party hats): three noise blobs stacked and
        # narrowing, a trunk up to the lowest
        col = ((0.14, 0.20, 0.14, 1.0), (0.17, 0.22, 0.15, 1.0), (0.12, 0.18, 0.13, 1.0))[k % 3]
        z0 = max(0.25, 0.35 * h - 0.80 * r)
        make_cyl(f"Cedar_{k}_Trunk", (cx, cy, (z0 + 0.10) / 2.0), 0.08, z0 + 0.10, (0.24, 0.18, 0.14, 1.0), segments=6)
        for bi, (fz, fr) in enumerate(((0.35, 1.0), (0.64, 0.74), (0.88, 0.46))):
            make_blob(f"Cedar_{k}_Crown_{bi}", (cx + 0.08 * ((k + bi) % 3 - 1), cy, h * fz), r * fr, col,
                      noise=0.30, seed=k * 3 + bi, squash=0.85)



def build_dream_haze_2026_11():
    """THE DOCK IN DIEGO'S DREAM (vol 6 ch10 / ch16; pass 447, 2026-11-21).
    "In the dream the dock is the dock, and the cedar scrub is the cedar
    scrub, and the eastern horizon is the eastern horizon. But the
    rust-colored haze, in the dream, is closer than it is in life. The haze
    is, in the dream, only a few miles out ... moving toward him. He stands
    on the dock and watches it come."

    Both dreams played over his bedroom until the inline `[view:]` tag
    (both chapters are voiced: a bg node could not go in). This is the
    view's one difference from `centro_dock`: the far thin smear has become
    a BANK — a rust wall standing over the cedar line and up through most
    of the sky, densest low, its top ragged, and its leading edge already
    lying across the far scrub. Parts of `centro_dock_dream` only.

    Draft 2 targets: the bank MOVES (a slow drift toward the dock over the
    lines it is on screen — Background3D has no per-view motion yet); what
    is inside the haze ("whatever is inside the haze to arrive with it") as
    a darker core that the last dream line reaches; BT beside him at the
    dock's edge in ch10 n62 / ch16 n153 as a figure, not only a portrait.
    """
    from _props.view_tags import Views
    V = Views("cs", {"d": "centro_dock_dream"})
    tag = V.tag("d")
    rust, core = (0.84, 0.50, 0.33), (0.70, 0.36, 0.22)
    # THE BANK: sky cards 46-53 m out (in front of the 60 m treeline band and
    # of life's smear at 55 m). Its FOOT runs right across the frame (160 m:
    # past an ultrawide's edges at this distance), three overlapping courses,
    # densest low. (z bottom, height, alpha)
    for k, (z0, h, a) in enumerate(((2.2, 5.2, 0.50), (4.6, 5.0, 0.40), (6.8, 4.6, 0.30))):
        make_box(f"Dream_Haze_Bank_{k}" + tag, (0.0, 53.0 - 0.6 * k, z0 + h / 2.0), (160.0, 0.3, h),
                 (core[0], core[1], core[2], a))
    # ITS TOP is ragged and soft: many thin veils, each faint, their ends
    # falling in different places (the first draft's five wide cards ended in
    # hard rectangles against the sky). (dx, z bottom, height, width, alpha)
    top = ((-38.0, 9.6, 3.0, 62.0, 0.12), (-12.0, 10.2, 3.6, 70.0, 0.12), (20.0, 9.8, 3.2, 66.0, 0.12),
           (44.0, 9.4, 2.6, 50.0, 0.10), (-52.0, 9.0, 2.2, 44.0, 0.10), (2.0, 11.6, 3.0, 48.0, 0.10),
           (-26.0, 11.8, 2.4, 36.0, 0.09), (30.0, 11.4, 2.8, 40.0, 0.09), (-6.0, 13.2, 2.2, 30.0, 0.08),
           (14.0, 13.8, 1.8, 22.0, 0.07), (-40.0, 12.6, 1.6, 24.0, 0.07), (50.0, 11.8, 1.6, 26.0, 0.07))
    for k, (dx, z0, h, w, a) in enumerate(top):
        make_box(f"Dream_Haze_Top_{k}" + tag, (dx, 51.0 - 0.25 * k, z0 + h / 2.0), (w, 0.2, h),
                 (rust[0], rust[1], rust[2], a))
    # ITS LEADING EDGE, come in over the far scrub: low veils among the
    # cedars 34-44 m out, so the middle distance has already gone rust
    lead = ((-14.0, 44.0, 0.4, 3.4, 46.0, 0.24), (16.0, 41.0, 0.3, 2.8, 52.0, 0.20),
            (-2.0, 38.0, 0.3, 2.2, 38.0, 0.16), (-24.0, 35.5, 0.2, 1.8, 30.0, 0.12),
            (21.0, 34.0, 0.2, 1.6, 28.0, 0.10))
    for k, (dx, y, z0, h, w, a) in enumerate(lead):
        make_box(f"Dream_Haze_Lead_{k}" + tag, (dx, y, z0 + h / 2.0), (w, 0.3, h), (rust[0], rust[1], rust[2], a))
    V.check()


def build_dock_door_2026_11():
    """THE DOCK DOOR (pass 454). The text has a door, not only the roll-up:
    Diego "goes out the dock door for his second break" (ch10, ch16), "The
    dock door behind him opens" / "closes behind him" (ch10), "The dock door
    is unlocked" (ch16), "BT is at the dock door with his keys in his hand"
    (ch16), BT's footsteps "hit the dock, push the dock door open" (ch22).
    The set had the open roll-up alone, and the eight "insert dock" lines
    framed a yellow stripe on the floor. Now: a steel personnel door in the
    north wall east of the roll-up (a lit wired-glass lite, lever, deadbolt,
    kick plate; a panic bar and an EXIT box inside), a caged lamp over it,
    a concrete landing outside with yellow pipe rails, and steps down to
    the apron.

    DRAFT 2 targets: the leaf open on the two lines it opens (a twin view);
    a number plate / stencil by the door once hero art carries it; the
    roll-up DOWN before the truck comes (ch10: "The dock is empty") as a
    view of its own, read against the dawn frames that use the open door.
    """
    from _props.geometry import make_tube
    DX = 2.55
    YO, YI = ROOM_D + 0.10, ROOM_D - 0.10      # the wall's outside / inside face
    leaf = (0.22, 0.31, 0.43, 1.0)
    frame = (0.15, 0.16, 0.18, 1.0)
    bright = (0.68, 0.69, 0.70, 1.0)
    conc = COL_BASE
    for side, y, sg in (("Out", YO, 1.0), ("In", YI, -1.0)):
        for e in (-1, 1):
            make_box(f"DockDoor_Frame_{side}_{e:+d}", (DX + e * 0.52, y + sg * 0.020, 1.07), (0.08, 0.05, 2.14), frame)
        make_box(f"DockDoor_Frame_{side}_Top", (DX, y + sg * 0.020, 2.18), (1.12, 0.05, 0.08), frame)
        make_box(f"DockDoor_Leaf_{side}", (DX, y + sg * 0.012, 1.045), (0.96, 0.03, 2.07), leaf)
        make_box(f"DockDoor_Kick_{side}", (DX, y + sg * 0.029, 0.16), (0.90, 0.004, 0.26), bright)
        # the narrow wired-glass lite on the latch side, lit from the stockroom
        make_box(f"DockDoor_Lite_Trim_{side}", (DX + 0.27, y + sg * 0.029, 1.50), (0.20, 0.004, 0.68), frame)
        make_box(f"DockDoor_Lite_{side}", (DX + 0.27, y + sg * 0.032, 1.50), (0.14, 0.003, 0.62),
                 (0.90, 0.94, 0.86, 1.0) if side == "Out" else (0.20, 0.26, 0.36, 1.0))
    # outside: lever, deadbolt, hinges, threshold
    make_cyl("DockDoor_Rose", (DX + 0.38, YO + 0.034, 1.02), 0.036, 0.012, bright, segments=10, axis='Y')
    make_box("DockDoor_Lever", (DX + 0.31, YO + 0.052, 1.02), (0.15, 0.022, 0.024), bright)
    make_cyl("DockDoor_Deadbolt", (DX + 0.38, YO + 0.034, 1.22), 0.030, 0.012, bright, segments=10, axis='Y')
    make_cyl("DockDoor_Deadbolt_Core", (DX + 0.38, YO + 0.042, 1.22), 0.012, 0.006, frame, segments=8, axis='Y')
    for hi, hz in enumerate((0.25, 1.05, 1.85)):
        make_box(f"DockDoor_Hinge_{hi}", (DX - 0.465, YO + 0.031, hz), (0.03, 0.010, 0.11), bright)
    make_box("DockDoor_Threshold", (DX, YO + 0.05, 0.008), (1.00, 0.12, 0.016), bright)
    # inside: the panic bar, the closer, the EXIT box over the frame
    make_box("DockDoor_PanicBar", (DX, YI - 0.060, 1.02), (0.80, 0.05, 0.07), bright)
    for e in (-1, 1):
        make_box(f"DockDoor_PanicBar_End_{e:+d}", (DX + e * 0.42, YI - 0.050, 1.02), (0.05, 0.04, 0.11), frame)
    make_box("DockDoor_Closer", (DX - 0.20, YI - 0.055, 2.04), (0.26, 0.05, 0.06), bright)
    make_box("DockDoor_Exit_Box", (DX, YI - 0.035, 2.40), (0.36, 0.07, 0.19), (0.84, 0.84, 0.80, 1.0))
    make_box("DockDoor_Exit_Face", (DX, YI - 0.0715, 2.40), (0.30, 0.003, 0.12), (0.82, 0.14, 0.10, 1.0))
    # the caged lamp over the door outside
    make_box("DockDoor_Lamp_Plate", (DX, YO + 0.020, 2.50), (0.14, 0.04, 0.14), frame)
    make_box("DockDoor_Lamp_Arm", (DX, YO + 0.075, 2.53), (0.04, 0.11, 0.04), frame)
    make_cyl("DockDoor_Lamp_Cap", (DX, YO + 0.13, 2.535), 0.066, 0.03, frame, segments=10)
    make_cyl("DockDoor_Lamp", (DX, YO + 0.13, 2.45), 0.052, 0.14, (0.98, 0.86, 0.56, 1.0), segments=10)
    # the landing: flush with the stockroom floor; Dock_Face is its west third
    make_box("DockLanding", (2.65, ROOM_D + 0.90, -0.55), (1.70, 0.80, 1.10), conc)
    make_box("DockLanding_Fill", (3.10, ROOM_D + 0.35, -0.55), (0.80, 0.30, 1.10), conc)   # from the floor slab's north edge (it ran 10 cm into the slab)
    make_box("DockLanding_Nosing", (2.65, ROOM_D + 1.27, 0.003), (1.70, 0.06, 0.006), COL_STRIPE)
    # five steps north to the apron (six risers of 0.183)
    rise = 1.10 / 6.0
    for k in range(5):
        top = -rise * (k + 1)
        make_box(f"DockStep_{k}", (DX, ROOM_D + 1.30 + 0.28 * k + 0.14, (top - 1.10) / 2.0), (1.10, 0.28, top + 1.10), conc)
        make_box(f"DockStep_{k}_Nosing", (DX, ROOM_D + 1.30 + 0.28 * k + 0.255, top + 0.003), (1.10, 0.05, 0.006), COL_STRIPE)
    # yellow pipe rails: the landing's two ends, and a handrail down each side
    # of the steps
    rail = (0.86, 0.70, 0.14, 1.0)
    y0, y1, yb = ROOM_D + 0.16, ROOM_D + 1.26, ROOM_D + 2.76
    for e, xr in ((-1, 1.84), (1, 3.46)):
        xs = DX + e * 0.58        # the stair's side
        for pi, (qx, qy) in enumerate(((xr, y0), (xr, y1), (xs, y1))):
            make_cyl(f"DockRail_{e:+d}_Post_{pi}", (qx, qy, 0.50), 0.022, 1.00, rail, segments=8)
        make_cyl(f"DockRail_{e:+d}_Post_Foot", (xs, yb, -0.60), 0.022, 1.00, rail, segments=8)
        for nm, z in (("Top", 1.00), ("Mid", 0.52)):
            make_tube(f"DockRail_{e:+d}_{nm}", [(xr, y0, z), (xr, y1, z), (xs, y1, z), (xs, yb, z - 1.10)], 0.020, rail, segments=6)


def build_back_of_house_2026_10():
    """THE STOCKROOM'S WALLS (2026-10-08; "too bare and empty" — 12 % of the
    walls held anything at eye height). Back of house: the workbench with
    "the stockroom drawer" where Jessa keeps the canvas gloves, the empty
    pallets stacked by the dock, a stretch-wrap roll, the mop sink and its
    bucket by the swing doors, yellow bollards at the dock door, a dock
    board, the electrical panel and its conduit, a high wall fan, the
    extinguisher, the first-aid box and the eyewash, the safety posters."""
    from _props.geometry import make_chamfer_box, make_tube
    WF, EF, SF, NF = -ROOM_W/2.0 + 0.10, ROOM_W/2.0 - 0.10, 0.10, ROOM_D - 0.10
    steel = (0.56, 0.58, 0.60, 1.0); steel_dk = (0.34, 0.36, 0.38, 1.0)
    yellow = (0.94, 0.78, 0.16, 1.0); red = (0.80, 0.16, 0.14, 1.0); white = (0.94, 0.94, 0.90, 1.0)
    # the workbench on the W wall north of the rack, its drawer, the gloves
    bx, by = WF + 0.25, 6.55
    make_box("Workbench_Top", (bx, by, 0.90), (0.50, 1.50, 0.05), (0.56, 0.44, 0.30, 1.0))
    for e in (-1, 1):
        for f in (-1, 1):
            make_box(f"Workbench_Leg_{e:+d}_{f:+d}", (bx + e * 0.20, by + f * 0.68, 0.44), (0.05, 0.05, 0.88), steel_dk)
    make_box("Workbench_Drawer", (bx + 0.21, by - 0.30, 0.80), (0.08, 0.50, 0.14), steel)
    make_box("Workbench_Drawer_Pull", (bx + 0.255, by - 0.30, 0.80), (0.01, 0.16, 0.02), steel_dk)
    make_box("Workbench_Shelf", (bx, by, 0.20), (0.35, 1.31, 0.03), (0.56, 0.44, 0.30, 1.0))
    # (pass 533) "He puts the gloves on. The gloves are the canvas gloves
    # Jessa keeps in the stockroom drawer" (vol6 ch18) — two flat pads read
    # as a cloth. A pair of work gloves lying palm-down, cuffs toward the
    # drawer: the palm, the knit cuff, four fingers and a thumb each, a
    # brown leather patch on the palm, the right one crossed a little over
    # the left
    import math as _m
    CANVAS = (0.86, 0.78, 0.58, 1.0)
    CUFF = (0.36, 0.42, 0.62, 1.0)
    PATCH = (0.56, 0.40, 0.26, 1.0)
    for gi, (gx, gy, yaw, side) in enumerate(((bx - 0.07, by + 0.28, 0.12, -1), (bx + 0.05, by + 0.32, -0.20, 1))):
        c, s_ = _m.cos(yaw), _m.sin(yaw)
        def G(u, v, z=0.0):
            return (gx + u * c - v * s_, gy + u * s_ + v * c, 0.927 + z)
        make_rot_box(f"Canvas_Gloves_{gi}", G(0.0, 0.0, 0.006), (0.095, 0.11, 0.014), CANVAS, yaw=yaw)
        make_rot_box(f"Canvas_Gloves_{gi}_Cuff", G(0.0, -0.085, 0.007), (0.090, 0.06, 0.016), CUFF, yaw=yaw)
        make_rot_box(f"Canvas_Gloves_{gi}_Patch", G(0.0, 0.01, 0.0135), (0.07, 0.07, 0.002), PATCH, yaw=yaw)
        for fi in range(4):
            fu = -0.034 + fi * 0.0225
            make_rot_box(f"Canvas_Gloves_{gi}_Finger_{fi}", G(fu, 0.088 - abs(fi - 1.5) * 0.006, 0.005), (0.019, 0.066, 0.011), CANVAS, yaw=yaw)
        make_rot_box(f"Canvas_Gloves_{gi}_Thumb", G(side * 0.060, 0.015, 0.005), (0.022, 0.050, 0.011), CANVAS, yaw=yaw + side * 0.55)
    make_box("Box_Cutter", (bx - 0.10, by + 0.05, 0.93), (0.03, 0.14, 0.015), yellow)
    make_box("Tape_Gun", (bx + 0.05, by - 0.20, 0.97), (0.10, 0.22, 0.10), red)
    make_box("Receiving_Clipboard", (WF + 0.008, by, 1.45), (0.015, 0.24, 0.32), (0.60, 0.46, 0.30, 1.0))
    make_box("Receiving_Clipboard_Sheet", (WF + 0.017, by, 1.42), (0.002, 0.21, 0.26), white)
    # the empty pallets stacked against the dock wall, west of the door
    from _props.objects import make_pallet
    for k in range(6):
        make_pallet(f"Empty_Pallet_{k}", -2.35, NF - 0.62, k * 0.146)   # (pass 455) slatted
    make_cyl("Stretch_Wrap", (-2.35, NF - 0.62, 0.874 + 0.25), 0.06, 0.50, (0.80, 0.86, 0.90, 0.7), segments=10)
    # the mop sink and the bucket by the swing doors
    make_box("Mop_Sink", (-2.95, SF + 0.30, 0.25), (0.70, 0.60, 0.50), (0.86, 0.86, 0.84, 1.0))
    make_box("Mop_Sink_Basin", (-2.95, SF + 0.30, 0.49), (0.58, 0.48, 0.02), (0.56, 0.58, 0.60, 1.0))
    make_tube("Mop_Sink_Faucet", [(-2.95, SF + 0.01, 0.90), (-2.95, SF + 0.18, 0.92), (-2.95, SF + 0.22, 0.80)], 0.015, steel)
    make_cyl("Mop_Bucket", (-1.55, 0.62, 0.20), 0.20, 0.40, yellow, segments=12)
    make_box("Mop_Bucket_Wringer", (-1.55, 0.62, 0.46), (0.24, 0.20, 0.12), (0.30, 0.30, 0.32, 1.0))
    make_cyl("Mop_Handle", (-1.48, 0.62, 0.95), 0.014, 1.00, (0.62, 0.48, 0.30, 1.0), segments=6)
    # yellow bollards either side of the dock door; the dock board leaning
    for e in (-1, 1):
        make_cyl(f"Dock_Bollard_{e:+d}", (e * 1.70, NF - 0.25, 0.55), 0.10, 1.10, yellow, segments=12)
        make_cyl(f"Dock_Bollard_{e:+d}_Cap", (e * 1.70, NF - 0.25, 1.12), 0.11, 0.04, (0.20, 0.20, 0.22, 1.0), segments=12)
    # (pass 454) on the E wall: it leaned on the N wall where the dock door is
    make_box("Dock_Board", (EF - 0.06, 6.95, 0.70), (0.06, 0.90, 1.40), steel)
    make_box("Dock_Board_Stripe", (EF - 0.095, 6.95, 1.25), (0.01, 0.90, 0.10), yellow)
    # the electrical panel on the W wall, its conduit to the ceiling; a wall fan high
    make_box("Electrical_Panel", (WF + 0.08, 7.55, 1.55), (0.16, 0.60, 0.90), (0.62, 0.64, 0.64, 1.0))
    make_box("Electrical_Panel_Label", (WF + 0.162, 7.55, 1.85), (0.002, 0.20, 0.06), yellow)
    make_cyl("Electrical_Panel_Conduit", (WF + 0.05, 7.55, (2.00 + CEIL) / 2.0), 0.02, CEIL - 2.00, steel_dk, segments=6)
    make_cyl("Wall_Fan_Bracket", (WF + 0.08, 4.40, 3.35), 0.03, 0.16, steel_dk, axis='X', segments=8)
    make_cyl("Wall_Fan_Cage", (WF + 0.28, 4.40, 3.35), 0.32, 0.18, (0.30, 0.32, 0.34, 1.0), axis='X', segments=16)
    # the safety corner on the S wall west of the doors
    make_cyl("Extinguisher", (-1.25, SF + 0.09, 0.70), 0.08, 0.50, red, segments=10)
    make_box("Extinguisher_Bracket", (-1.25, SF + 0.01, 0.80), (0.10, 0.02, 0.12), steel_dk)
    make_box("Extinguisher_Sign", (-1.25, SF + 0.005, 1.70), (0.30, 0.01, 0.30), red)
    make_box("FirstAid_Box", (-1.75, SF + 0.06, 1.40), (0.32, 0.12, 0.26), white)
    make_box("FirstAid_Cross_H", (-1.75, SF + 0.121, 1.40), (0.14, 0.002, 0.04), red)
    make_box("FirstAid_Cross_V", (-1.75, SF + 0.121, 1.40), (0.04, 0.002, 0.14), red)
    make_box("Eyewash_Station", (-2.25, SF + 0.08, 1.30), (0.30, 0.16, 0.36), (0.20, 0.52, 0.30, 1.0))
    for pi, (px, col) in enumerate(((-3.10, (0.94, 0.86, 0.30, 1.0)), (-2.70, (0.30, 0.50, 0.74, 1.0)))):
        make_box(f"Safety_Poster_{pi}", (px, SF + 0.005, 1.75), (0.34, 0.01, 0.46), col)
        make_box(f"Safety_Poster_{pi}_Text", (px, SF + 0.011, 1.70), (0.26, 0.002, 0.24), white)

def main():
    clear_scene()
    build_shell()
    build_dock()
    build_racks()
    build_floor_stock()
    build_store_door()
    build_fluorescents()
    build_hero_props_2026_09()
    build_empty_pallets()
    build_dawn_east_2026_10()
    build_dream_haze_2026_11()
    build_dock_door_2026_11()
    build_back_of_house_2026_10()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/centro_stockroom.glb"))
    print(f"\n[build_centro_stockroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
