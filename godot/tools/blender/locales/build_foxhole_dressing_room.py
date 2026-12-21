"""foxhole_dressing_room — backstage at the Foxhole venue (vol6 ch22).

DRAFT 3 (2026-10-10) — the wrong REGISTER, the other way round. The
prose: "The dressing room is, by Foxhole standard, a storage closet with
two folding chairs and a clothing rack and a sign on the door that says
DRESSING ROOM in marker. The fluorescent overhead has a slow buzz ... Em
on one folding chair stretching her neck, Carl on the floor against the
wall with his sticks rolling between his palms, Nate on the second
folding chair on his phone, Jesse standing at the rack with one hand on
the metal." Drafts 1-2 dressed it up as a green room — a bulb-framed
vanity, a couch, a mini-fridge, a rug. It is the closet: the two folding
chairs, the rack, the tube, the door and its marker sign, the band's
cases, the setlist taped up; and what a venue's storage closet holds —
the steel shelving on the N wall with the cleaning supplies, the paper
towel and toilet paper flats, the bar's spare glassware crates, the
mop bucket and its mop in the corner, the stack of spare folding chairs,
the box of merch shirts; the floor left clear along the W wall for Carl.

Draft 4 targets: the small hallway to the stage door; the buzz as a
flicker on the tube's practical.
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, export_glb
from _props.structure import make_floor, make_wall, make_ceiling
from _props.safety import make_smoke_detector
from _props.objects import make_bottle

ROOM_W = 4.0; ROOM_D = 4.0; CEIL = 2.6
PAL_WALL = {"wall":(0.46,0.40,0.34,1.0),"baseboard":(0.28,0.22,0.16,1.0)}
COL_FLOOR = (0.42,0.34,0.28,1.0); COL_SEAM = (0.24,0.18,0.14,1.0)
COL_WOOD = (0.42,0.30,0.20,1.0); COL_STEEL = P.METAL_STEEL; COL_BLACK = P.METAL_BLACK
COL_BULB = (0.98,0.92,0.72,1.0); COL_MIRROR = (0.38,0.42,0.48,0.9)
COL_COUCH = (0.40,0.28,0.34,1.0); COL_COUCH_CUSH = (0.48,0.34,0.40,1.0)
COL_ACCENT = (0.86,0.46,0.24,1.0)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=bb)
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)

def build_vanity():
    vy = 3.60
    # Table
    make_box("Vanity_Top", (0.0, vy, 0.75), (1.60, 0.46, 0.05), COL_WOOD)
    for sx in (-0.72, 0.72):
        make_box(f"Vanity_Side_{sx:+.0f}", (sx, vy, 0.37), (0.06, 0.44, 0.74), COL_WOOD)
    make_box("Vanity_Back", (0.0, vy+0.20, 0.42), (1.60, 0.04, 0.60), (0.36,0.26,0.18,1.0))
    # Mirror + frame
    # on the N wall face at y 3.90 (2026-09-23: frame, mirror and all
    # eleven bulbs 5 cm off the wall on nothing)
    make_box("Vanity_MirrorFrame", (0.0, 3.88, 1.55), (1.06, 0.04, 0.96), (0.30,0.22,0.16,1.0))
    make_box("Vanity_Mirror", (0.0, 3.85, 1.55), (0.92, 0.03, 0.82), COL_MIRROR)
    # Bulb frame — top row + side columns
    for bi in range(5):
        bx = -0.44 + bi * 0.22
        make_cyl(f"Vanity_BulbTop_{bi}", (bx, 3.83, 2.06), 0.045, 0.06, COL_BULB, segments=8)
    for si, bz in enumerate([1.30, 1.55, 1.80]):
        make_cyl(f"Vanity_BulbL_{si}", (-0.58, 3.83, bz), 0.045, 0.06, COL_BULB, segments=8)
        make_cyl(f"Vanity_BulbR_{si}", (0.58, 3.83, bz), 0.045, 0.06, COL_BULB, segments=8)
    # Clutter on the vanity
    make_cyl("Vanity_Jar", (-0.30, vy, 0.85), 0.05, 0.14, (0.42,0.62,0.58,0.6))
    make_bottle("Vanity_Bottle", 0.34, vy, 0.78, (0.72, 0.32, 0.24, 1.0),
                h=0.17, r=0.032)
    make_box("Vanity_Tin", (0.10, vy-0.10, 0.80), (0.14,0.10,0.06), COL_STEEL)
    # Stool
    make_cyl("Vanity_Stool_Seat", (0.0, 3.05, 0.46), 0.16, 0.05, COL_COUCH, segments=12)
    for li, (ox, oy) in enumerate([(-0.11,-0.11),(0.11,-0.11),(-0.11,0.11),(0.11,0.11)]):
        make_cyl(f"Vanity_Stool_Leg_{li}", (ox, 3.05+oy, 0.22), 0.015, 0.44, COL_BLACK)

def build_clothing_rack():
    rx = 1.62
    for pi, py in enumerate([1.0, 2.8]):
        make_cyl(f"Rack_Pole_{pi}", (rx, py, 0.85), 0.02, 1.70, COL_STEEL)
        make_cyl(f"Rack_Foot_{pi}", (rx, py, 0.03), 0.14, 0.03, COL_BLACK, segments=10)
    make_cyl("Rack_Bar", (rx, 1.9, 1.68), 0.015, 1.80, COL_STEEL, axis='Y')
    garment_cols = [(0.24,0.28,0.42,1.0),(0.62,0.20,0.22,1.0),(0.20,0.20,0.22,1.0),
                    (0.52,0.42,0.24,1.0),(0.32,0.42,0.36,1.0)]
    for gi in range(5):
        gy = 1.15 + gi * 0.40
        make_cyl(f"Rack_Hanger_{gi}", (rx, gy, 1.62), 0.008, 0.10, COL_STEEL)
        make_box(f"Rack_Garment_{gi}", (rx-0.02, gy, 1.17), (0.10, 0.20, 0.80), garment_cols[gi])   # on its hanger (2026-09-23: 2 cm under it)

def build_couch():
    cx = -1.52
    make_box("Couch_Base", (cx, 2.0, 0.24), (0.72, 1.70, 0.22), COL_COUCH)
    make_box("Couch_Back", (cx-0.28, 2.0, 0.58), (0.18, 1.70, 0.56), COL_COUCH)
    for ay in (1.20, 2.80):
        make_box(f"Couch_Arm_{ay:.0f}", (cx, ay, 0.42), (0.68, 0.16, 0.36), COL_COUCH)
    for ci, cy in enumerate([1.55, 2.45]):
        make_box(f"Couch_SeatCush_{ci}", (cx+0.02, cy, 0.40), (0.60, 0.62, 0.14), COL_COUCH_CUSH)
        make_box(f"Couch_BackCush_{ci}", (cx-0.18, cy, 0.62), (0.20, 0.60, 0.40), COL_COUCH_CUSH)
    # A tossed jacket on the arm
    make_box("Couch_Jacket", (cx, 1.20, 0.62), (0.62, 0.30, 0.10), (0.30,0.22,0.20,1.0))

def _make_guitar_case(prefix, cx, cy, col, rot_y=False):
    # flat on the floor (2026-09-23: the case lay 6 cm over it)
    if rot_y:
        make_box(f"{prefix}_Body", (cx, cy, 0.07), (0.90, 0.44, 0.14), col)
        make_box(f"{prefix}_Neck", (cx+0.62, cy, 0.055), (0.42, 0.16, 0.11), col)
        make_box(f"{prefix}_Handle", (cx, cy-0.24, 0.14), (0.16, 0.03, 0.03), COL_BLACK)
        make_box(f"{prefix}_LatchA", (cx-0.20, cy-0.23, 0.07), (0.05,0.02,0.05), COL_STEEL)
        make_box(f"{prefix}_LatchB", (cx+0.20, cy-0.23, 0.07), (0.05,0.02,0.05), COL_STEEL)
    else:
        make_box(f"{prefix}_Body", (cx, cy, 0.07), (0.44, 0.90, 0.14), col)
        make_box(f"{prefix}_Neck", (cx, cy+0.62, 0.055), (0.16, 0.42, 0.11), col)
        make_box(f"{prefix}_Handle", (cx-0.24, cy, 0.14), (0.03, 0.16, 0.03), COL_BLACK)
        make_box(f"{prefix}_LatchA", (cx-0.23, cy-0.20, 0.07), (0.02,0.05,0.05), COL_STEEL)
        make_box(f"{prefix}_LatchB", (cx-0.23, cy+0.20, 0.07), (0.02,0.05,0.05), COL_STEEL)

def build_cases():
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    _make_guitar_case("Case_A", 0.230, 0.70, (0.14,0.12,0.12,1.0), rot_y=False)
    # (2026-12-20, fit: Case_B was at x 0.60, its body lay 30 cm into Case_A's; now 2 cm east of it, neck short of the rack foot)
    _make_guitar_case("Case_B", 0.92, 0.55, (0.28,0.20,0.14,1.0), rot_y=True)

def build_setlist_stickers():
    # Taped setlist on the east wall by the door.
    make_box("Setlist_Paper", (1.89, 0.90, 1.45), (0.02, 0.24, 0.32), P.PAPER)
    for li in range(6):
        make_box(f"Setlist_Line_{li}", (1.8984, 0.90, 1.58 - li*0.05), (0.002, 0.18, 0.012), (0.20,0.18,0.16,1.0))
    for ti, (ty, tz) in enumerate([(0.80,1.62),(1.02,1.55),(0.86,1.32)]):
        make_box(f"Setlist_Tape_{ti}", (1.8964, ty, tz), (0.006, 0.05, 0.03), (0.86,0.82,0.70,0.7))
    # Sticker cluster on the same wall.
    sticker_cols = [(0.86,0.24,0.20,1.0),(0.24,0.62,0.72,1.0),(0.92,0.72,0.24,1.0),(0.42,0.62,0.36,1.0)]
    for si, (sy, sz) in enumerate([(1.40,1.70),(1.55,1.55),(1.42,1.42),(1.58,1.78)]):
        make_box(f"Sticker_{si}", (1.8964, sy, sz), (0.006, 0.10, 0.10), sticker_cols[si])

def build_mini_fridge():
    fx, fy = 1.55, 3.45
    make_box("Fridge_Body", (fx, fy, 0.42), (0.52, 0.50, 0.84), (0.82,0.80,0.76,1.0))
    make_box("Fridge_Door", (fx-0.27, fy, 0.42), (0.03, 0.46, 0.78), (0.88,0.86,0.82,1.0))
    make_box("Fridge_Handle", (fx-0.30, fy-0.16, 0.50), (0.03, 0.04, 0.24), COL_STEEL)
    make_box("Fridge_Top", (fx, fy, 0.86), (0.52, 0.50, 0.03), (0.72,0.70,0.66,1.0))
    # Stuff on top: a couple of cans + a coffee mug
    for ci, cy in enumerate([3.32, 3.46, 3.60]):
        make_cyl(f"Fridge_Can_{ci}", (fx+0.06, cy, 0.94), 0.03, 0.12,
                 [(0.86,0.24,0.20,1.0),(0.24,0.42,0.68,1.0),(0.42,0.62,0.36,1.0)][ci])

def build_rug():
    make_cyl("Rug", (-0.2, 1.7, 0.012), 1.00, 0.005, COL_ACCENT, segments=20)

def build_ceiling_infra():
    make_smoke_detector("Smoke", (0.0, ROOM_D/2.0, CEIL))

def build_hero_props():
    """2026-08-03 hero-prop pass: the two folding chairs (canon
    calls this room "a storage closet with two folding chairs and a
    clothing rack"), the BUZZING FLUORESCENT overhead (the room's
    named light), the door with DRESSING ROOM in marker, Carl's
    sticks on the floor by the wall."""
    steel = (0.55, 0.57, 0.58, 1.0)
    for fi, (fx, fy) in enumerate(((-0.55, 1.55), (0.45, 1.35))):
        make_box(f"Folding_Chair_{fi}_Seat", (fx, fy, 0.45), (0.40, 0.40, 0.03), (0.48, 0.42, 0.36, 1.0))
        # back stands on the seat's rear edge, not through the seat
        make_box(f"Folding_Chair_{fi}_Back", (fx, fy+0.215, 0.635), (0.40, 0.03, 0.34), (0.48, 0.42, 0.36, 1.0))
        for lx in (fx-0.17, fx+0.17):
            make_box(f"Folding_Chair_{fi}_LegF_{lx:.2f}", (lx, fy-0.15, 0.22), (0.025, 0.025, 0.44), steel)
            make_box(f"Folding_Chair_{fi}_LegB_{lx:.2f}", (lx, fy+0.15, 0.22), (0.025, 0.025, 0.44), steel)
    # The fluorescent overhead with the slow buzz — the ONLY named
    # light in the room
    # (2026-11-09) down the middle of a row of tiles (it ran along the y = 2 bar)
    make_box("Fluor_Housing", (0.0, 2.5, 2.56), (1.20, 0.24, 0.08), (0.72, 0.72, 0.70, 1.0))
    make_box("Fluor_Tube", (0.0, 2.5, 2.51), (1.05, 0.10, 0.03), (0.92, 0.95, 0.88, 1.0))
    # The door + the marker sign
    # a painted steel stage door, darker than the wall, with its inside push
    # plate and lever (2026-11-04: it was the wall's colour and the insert read as plaster)
    make_box("DR_Door", (-0.55, 0.03, 1.02), (0.85, 0.05, 2.03), (0.22, 0.30, 0.26, 1.0))
    make_box("DR_Door_Kick", (-0.55, 0.06, 0.16), (0.80, 0.01, 0.28), (0.52, 0.52, 0.50, 1.0))
    make_box("DR_Door_Plate", (-0.25, 0.06, 1.05), (0.10, 0.01, 0.30), (0.78, 0.78, 0.74, 1.0))
    make_box("DR_Door_Lever", (-0.22, 0.09, 1.05), (0.12, 0.05, 0.025), (0.78, 0.78, 0.74, 1.0))
    make_box("DR_Sign", (-0.55, -0.005, 1.62), (0.30, 0.01, 0.22), (0.90, 0.88, 0.80, 1.0))
    make_box("DR_Sign_Marker", (-0.55, -0.012, 1.62), (0.24, 0.008, 0.06), (0.16, 0.16, 0.18, 1.0))
    # Carl's sticks on the floor against the wall
    for si, dy in enumerate((0.0, 0.06)):
        make_cyl(f"Drum_Stick_{si}", (-0.2, 0.9+dy, 0.02), 0.012, 0.40, (0.72, 0.58, 0.36, 1.0), segments=6, axis='Y')



def build_door_infill_dr_door_2026_09():
    """DR_Door was narrower than its wall opening (the user, 2026-09-24:
    "doorways ... misaligned"): close the gap to the door and its frame."""
    # named Doorside_ (2026-11-04): a "door" insert must find DR_Door, and the
    # fill panel beside it was the nearest "Door_" part to the lens
    make_wall("DR_Doorside_Fill_E", (0.438, 0.000, 0), length=1.125, height=2.000, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)

def build_closet_2026_10():
    """The storage closet's own things (see the module docstring)."""
    steel = (0.56, 0.58, 0.60, 1.0); card = (0.66, 0.54, 0.38, 1.0)
    sx0, sx1, sy = -1.20, 0.90, ROOM_D - 0.10 - 0.25
    for i, x in enumerate((sx0, sx1)):
        for j, y in enumerate((sy - 0.22, sy + 0.22)):
            make_box(f"Shelving_Post_{i}_{j}", (x, y, 0.95), (0.04, 0.04, 1.90), steel)
    for k, z in enumerate((0.15, 0.70, 1.25, 1.80)):
        make_box(f"Shelving_Shelf_{k}", ((sx0 + sx1) / 2.0, sy, z), (sx1 - sx0 + 0.04, 0.48, 0.03), steel)
    # what a venue keeps in its closet
    for i in range(3):
        make_box(f"Paper_Towel_Flat_{i}", (sx0 + 0.35 + i * 0.55, sy, 0.165 + 0.18), (0.50, 0.40, 0.36), (0.90, 0.88, 0.84, 1.0))
    for i in range(4):
        make_cyl(f"Cleaner_Bottle_{i}", (sx0 + 0.20 + i * 0.16, sy - 0.08, 0.715 + 0.12), 0.045, 0.24,
                 [(0.30, 0.60, 0.86, 1.0), (0.92, 0.82, 0.30, 1.0), (0.86, 0.30, 0.30, 1.0), (0.40, 0.76, 0.40, 1.0)][i], segments=8)
    for i in range(2):
        make_box(f"Glass_Crate_{i}", (sx0 + 1.10 + i * 0.52, sy, 0.715 + 0.10), (0.48, 0.40, 0.20), (0.20, 0.20, 0.22, 1.0))
    make_box("Merch_Box", (sx0 + 0.55, sy, 1.265 + 0.16), (0.60, 0.40, 0.32), card)
    make_box("Merch_Box_Shirt", (sx0 + 0.55, sy - 0.05, 1.265 + 0.33), (0.40, 0.26, 0.02), (0.14, 0.14, 0.16, 1.0))
    make_box("TP_Flat", (sx0 + 1.40, sy, 1.265 + 0.15), (0.50, 0.40, 0.30), (0.92, 0.92, 0.90, 1.0))
    make_box("Spare_Cable_Coil", (sx0 + 0.40, sy, 1.815 + 0.06), (0.40, 0.36, 0.12), (0.10, 0.10, 0.12, 1.0))
    # the mop bucket in the NE corner, the mop leaning
    bx, by = ROOM_W / 2.0 - 0.10 - 0.30, ROOM_D - 0.10 - 0.95
    make_box("Mop_Bucket", (bx, by, 0.20), (0.40, 0.34, 0.36), (0.86, 0.72, 0.20, 1.0))
    make_box("Mop_Bucket_Wringer", (bx, by - 0.10, 0.44), (0.30, 0.10, 0.12), (0.30, 0.30, 0.32, 1.0))
    from _props.geometry import make_rot_box
    make_rot_box("Mop_Handle", (bx + 0.06, by + 0.06, 0.80), (0.025, 0.025, 1.30), (0.66, 0.52, 0.34, 1.0), roll=0.10)
    # the stack of spare folding chairs against the W wall's N end
    for i in range(5):
        make_box(f"Chair_Stack_Folded_{i}", (-ROOM_W / 2.0 + 0.10 + 0.05 + i * 0.03, 3.35, 0.45), (0.025, 0.44, 0.88), (0.48, 0.42, 0.36, 1.0))


def main():
    clear_scene()
    build_shell()
    build_clothing_rack()
    build_cases()
    build_setlist_stickers()
    build_ceiling_infra()
    build_closet_2026_10()
    build_hero_props()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/foxhole_dressing_room.glb"))
    build_door_infill_dr_door_2026_09()
    print(f"\n[build_foxhole_dressing_room] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
