"""cape_perpetua_overlook — vol7's central beat, re-homed off cabin_road
(2026-09-01). vol7_ch12_morning: Kai drives the coast highway to the
Cape Perpetua lot ("Two other vehicles — a foundation maintenance
truck with a Vestergaard plaque on its tailgate, and an older Subaru"),
takes "the third branch — the spur trail that went south along the
bluff to the unmarked overlook. The crow flew ahead of him along the
trail. The salal had been pruned back from the trail edges; the cuts
were fresh." "The overlook was an earthen platform at the edge of the
bluff, about ten feet across, with a wooden rail along the seaward
edge. The platform had a bench at its inner edge, set against the
salal. The bench was wet." "The fog was in the trees below the
platform." He lays the hexagon on the platform's earthen floor between
his boots and the rail; the crow lands on the rail beside him.

Coordinate frame: Blender Z-up. The lot is south (y<0), the spur
trail runs north along the bluff to the platform at (-4, 12); the sea
is west (x<-6), the fog and the trees below the bluff west of that.
glTF export remaps to Godot (x, z, -y).

DRAFT 1 (2026-09-01): the platform, rail, bench, salal, trail, lot,
two vehicles, bluff, fog band, sea + horizon. Draft 2 targets: Deck
framing of the fog (a mood, not a mesh, may serve better), the trail's
three branches (only the spur exists), rain on the bench.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_blob, export_glb
from _props.creatures import make_crow
from _props.charred_wood import make_hexagon
from _props.detail import make_far_bands

EARTH = (0.30, 0.24, 0.18, 1.0)
EARTH_WET = (0.24, 0.19, 0.14, 1.0)
SALAL = (0.18, 0.30, 0.18, 1.0)
SALAL_DK = (0.13, 0.22, 0.14, 1.0)
WOOD_WET = (0.34, 0.28, 0.20, 1.0)
GRAVEL = (0.50, 0.48, 0.44, 1.0)
CEDAR = (0.55, 0.38, 0.26, 1.0)
CEDAR_DK = (0.44, 0.30, 0.20, 1.0)


def build_ground():
    # the headland stops AT the bluff (2026-09-30: it ran to x -15, over
    # the drop, and buried the trees below the platform to their crowns)
    make_box("Headland_Ground", (4.7, 4.0, -0.03), (20.6, 34.0, 0.06), (0.22, 0.26, 0.18, 1.0))
    # the bluff drops away west of x = -5.6
    # the bluff runs the coast north and south (it was 12 m long: past
    # its ends the land simply stopped)
    make_box("Bluff_Face", (-6.1, 12.0, -3.95), (1.0, 300.0, 8.0), (0.36, 0.32, 0.28, 1.0))
    make_box("Bluff_Lip", (-5.55, 12.0, -0.10), (0.3, 300.0, 0.25), EARTH_WET)
    # trees below the platform, in the fog
    # (2026-10-30, draft 2: Sitka spruce, not a ball on a stick — the four
    # "Sitkas" read from the platform as lollipops; more of them now, their
    # spires coming up through the fog below the rail)
    from _props.trees import make_conifer
    # (pass 676) the two straight out from the rail (y ~12) stood 3-4 m over
    # the eye and filled the overlook's one view: the row of sea-stacks to the
    # west. Their spires now come up to the lip, under the rail.
    for ti, (tx, ty, th) in enumerate(((-8.5, 9.0, 9.0), (-10.2, 12.5, 6.0), (-8.8, 15.5, 8.5), (-11.5, 7.5, 10.0),
                                        (-12.8, 16.8, 12.0), (-9.6, 19.5, 9.5), (-13.5, 10.6, 6.5), (-9.2, 4.5, 8.0),
                                        (-14.8, 4.0, 12.5), (-11.0, 23.0, 10.5))):
        make_conifer(f"Below_Sitka_{ti}", tx, ty, th, (0.13, 0.21, 0.15, 1.0), (0.30, 0.24, 0.20, 1.0), skirt=0.20, z0=-6.0)
    # BELOW the bluff (2026-09-30, the 09-26 sheet): the bank's top was
    # at +1.0 and its east edge at x -4, so it stood a metre over the
    # platform's western half — a solid white table with the rail and
    # the crow lying on it (vertex alpha is not transparency here). "The
    # fog was in the trees below": its top is 2 m under the lip now,
    # west of the bluff face, and the Sitka crowns come up through it.
    # FOG IS LUMPY (sheet 40/42, 2026-10-01): one 20 x 80 m box read from
    # the overlook as a frozen white lake. A floor of fog low in the drop
    # and ~65 flattened grey blobs rolling over it, the Sitka crowns
    # coming up through; greyer than white, so it sits in the haze.
    # (round 2, 2026-10-30) the fog as a veil, not a field of grey boulders:
    # LocaleGlass draws vertex alpha now, so the banks are translucent and the
    # Sitka spires show through them; the floor a thin sheet over the sea
    make_box("Fog_Floor", (-17.0, 12.0, -4.3), (20.0, 80.0, 0.2), (0.70, 0.72, 0.74, 0.55))
    k = 0
    for gx in range(5):
        for gy in range(13):
            fx = -25.0 + gx * 4.2 + 1.3 * (((gx * 7 + gy * 3) % 5) - 2) * 0.5
            fy = -24.0 + gy * 6.0 + 1.1 * (((gx * 3 + gy * 5) % 5) - 2) * 0.5
            r = 3.2 + 0.5 * ((gx + gy * 2) % 4)
            shade = 0.66 + 0.03 * ((gx * 5 + gy) % 4)
            make_blob(f"Fog_Bank_{k}", (fx, fy, -3.3 + 0.25 * ((gx + gy) % 3)), r,
                      (shade + 0.06, shade + 0.08, shade + 0.10, 0.30), noise=0.30, seed=200 + k, squash=0.32)
            k += 1
    # the sea and its horizon
    # (pass 676) out to x -330: the row of sea-stacks stands 150-215 m off
    make_box("Sea_Plane", (-168.3, 12.0, -6.0), (323.4, 300.0, 0.06), (0.30, 0.38, 0.42, 1.0))
    # landward of the bluff only (2026-09-30: 600 m square at -0.05, it
    # lay over the sea plane at -6 and the sea never showed)
    make_box("Ground_Far", (147.2, 12.0, -0.05), (305.6, 600.0, 0.02), (0.20, 0.24, 0.17, 1.0))
    make_far_bands("FarTrees", (0.13, 0.20, 0.11),
                   [(60.0, 90.0, 8.0, 0.90), (120.0, 150.0, 11.0, 0.70),
                    (220.0, 240.0, 14.0, 0.52), (400.0, 380.0, 17.0, 0.40)],
                   sides="NSE", cy=12.0, profile="treeline", corners=True)


def build_headland_trees_2026_10():
    """DRAFT 2 (2026-10-30): the headland was bare grass round the platform.
    Sitka spruce and shore pine stand behind the salal and along the bluff,
    a couple wind-bent toward land, the way the coast grows them; the
    platform sits in a clearing at the edge. Draft 3 targets: the fog as a
    mood (the shader) rather than blobs, the sea's surf line under the
    fog's edge, rain on the bench."""
    from _props.trees import make_conifer
    from _props.geometry import make_rot_box
    spots = ((1.8, 15.0, 12.0), (3.4, 11.2, 10.0), (-1.2, 17.8, 13.0), (2.6, 19.2, 11.0), (5.8, 15.4, 14.0),
             (6.4, 8.2, 12.0), (4.8, 3.8, 10.5), (-4.6, 18.6, 9.0), (8.8, 12.0, 13.5), (8.0, 20.5, 12.5),
             (-3.2, 22.4, 11.5), (5.2, 24.0, 13.0), (9.5, 4.5, 11.0), (-5.0, 2.0, 8.5))
    for i, (x, y, h) in enumerate(spots):
        make_conifer(f"Headland_Sitka_{i}", x, y, h, (0.14, 0.23, 0.16, 1.0) if i % 2 else (0.12, 0.20, 0.14, 1.0),
                     (0.32, 0.26, 0.20, 1.0), skirt=0.18)
    # two shore pines on the bluff's lip, bent landward by the wind
    for i, (x, y) in enumerate(((-5.2, 7.2), (-5.0, 16.8))):
        make_rot_box(f"Shore_Pine_Trunk_{i}", (x + 0.5, y, 1.4), (0.18, 0.18, 2.9), (0.30, 0.24, 0.18, 1.0), pitch=0.35)
        make_blob(f"Shore_Pine_Crown_{i}", (x + 1.4, y, 2.9), 1.3, (0.16, 0.26, 0.16, 1.0), noise=0.3, seed=80 + i, squash=0.45)


def build_lot():
    make_box("Lot_Gravel", (0.0, -6.0, -0.01), (12.0, 8.0, 0.04), GRAVEL)
    # the foundation maintenance truck, Vestergaard plaque on the tailgate
    # (pass 800) the three stand 3.1 m on centre (were 2.6: 0.8 m between
    # them, door to door — the user, 2026-12-20: "Parking spaces too tight")
    TX, SX = -3.1, 3.1
    make_box("Foundation_Truck_Body", (TX, -6.0, 0.62), (1.9, 4.6, 0.65), (0.88, 0.88, 0.86, 1.0))
    make_box("Foundation_Truck_Cab", (TX, -4.9, 1.22), (1.75, 1.6, 0.55), (0.82, 0.82, 0.80, 1.0))
    make_box("Foundation_Truck_Tailgate", (TX, -8.33, 0.83), (1.80, 0.06, 0.55), (0.86, 0.86, 0.84, 1.0))
    make_box("Vestergaard_Plaque", (TX, -8.367, 0.83), (0.42, 0.008, 0.16), (0.62, 0.52, 0.30, 1.0))
    for wi, (wx, wy) in enumerate(((TX - 0.975, -7.4), (TX + 0.975, -7.4), (TX - 0.975, -4.6), (TX + 0.975, -4.6))):
        make_cyl(f"Foundation_Truck_Wheel_{wi}", (wx, wy, 0.33), 0.33, 0.25, (0.14, 0.14, 0.15, 1.0), axis="X", segments=10)
    # the older Subaru he did not recognize
    make_box("Old_Subaru_Body", (SX, -6.0, 0.62), (1.8, 4.4, 0.62), (0.48, 0.50, 0.46, 1.0))
    make_box("Old_Subaru_Cabin", (SX, -5.9, 1.18), (1.7, 2.6, 0.50), (0.42, 0.44, 0.40, 1.0))   # on the body (2026-09-24: 2 cm over it)
    for wi, (wx, wy) in enumerate(((SX - 0.925, -7.3), (SX + 0.925, -7.3), (SX - 0.925, -4.7), (SX + 0.925, -4.7))):
        make_cyl(f"Old_Subaru_Wheel_{wi}", (wx, wy, 0.32), 0.32, 0.25, (0.14, 0.14, 0.15, 1.0), axis="X", segments=10)
    # (pass 472) HIS OWN TRUCK. "He pulled into the lot at Cape Perpetua at
    # eight-eighteen. Two other vehicles — a foundation maintenance truck ...
    # and an older Subaru" (vol7 ch12_morning n123): two OTHER vehicles; the
    # lot held only those two, so "Finn got in the truck" (n160) cut to the
    # maintenance truck's white tailgate. His truck — the older Toyota pickup
    # in the grey-green it is in the cabin's clearing (pass 602: it was cabin_road's
    # red here, a second colour for one truck) — parked between them, nose to the
    # trailhead. Named Pickup_Truck: a part named for Finn is judged as his
    # portrait's subject (marker_aim).
    from _props.vehicles import make_car
    make_car("Pickup_Truck", 0.0, -6.2, 4.40, (0.44, 0.48, 0.42, 1.0), pickup=True, along="Y", z0=0.01)
    # the trailhead post with its three-branch board
    make_box("Trailhead_Post", (0.0, -1.6, 0.6), (0.12, 0.12, 1.2), WOOD_WET)
    make_box("Trailhead_Board", (0.0, -1.53, 1.0), (0.50, 0.03, 0.30), (0.42, 0.34, 0.24, 1.0))
    # Finn's phone set on the post's top while he marks the coordinate (vol7
    # interlude II: "He marks the GPS coordinate on his phone") — the
    # insert's anchor, its screen a map with the dropped pin (2026-10-10)
    make_box("Finn_Phone", (0.0, -1.6, 1.206), (0.07, 0.14, 0.012), (0.10, 0.10, 0.12, 1.0))
    make_box("Finn_Phone_Screen", (0.0, -1.6, 1.2125), (0.062, 0.128, 0.001), (0.40, 0.62, 0.52, 1.0))
    make_box("Finn_Phone_Pin", (0.008, -1.59, 1.2132), (0.012, 0.016, 0.0006), (0.92, 0.26, 0.20, 1.0))


def build_trail():
    """The spur trail: packed earth in three legs from the trailhead
    north-west to the platform, salal mounds along both edges — the
    cuts fresh where the foundation's drones pruned them back."""
    legs = [((0.0, -1.2), (-1.0, 3.5)), ((-1.0, 3.5), (-2.6, 8.0)), ((-2.6, 8.0), (-3.6, 10.8))]
    for li, ((x0, y0), (x1, y1)) in enumerate(legs):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        make_box(f"Spur_Trail_{li}", (cx, cy, 0.005), (1.2, abs(y1 - y0) + 0.6, 0.02), EARTH)
    for si, (sx, sy, sr) in enumerate((
            (1.2, 0.5, 0.7), (-1.6, 1.0, 0.6), (1.4, 3.2, 0.8), (-2.6, 3.8, 0.6),
            (0.2, 6.0, 0.7), (-4.0, 6.5, 0.7), (-0.4, 8.6, 0.8), (-4.8, 9.0, 0.6),
            (-1.3, 10.8, 0.7), (-0.4, 12.6, 0.9), (-1.6, 15.0, 0.8), (-4.4, 15.8, 0.7))):
        make_blob(f"Salal_{si}", (sx, sy, sr * 0.45), sr, SALAL if si % 2 else SALAL_DK,
                  noise=0.26, seed=101 + si, squash=0.55)
    # fresh cuts: pale stubs at the trail edge
    for ci, (cx, cy) in enumerate(((0.75, 1.2), (-0.3, 4.6), (-1.9, 7.2), (-3.2, 9.6))):
        make_cyl(f"Salal_Cut_{ci}", (cx, cy, 0.09), 0.02, 0.18, (0.74, 0.70, 0.52, 1.0), segments=6)


def build_platform():
    """The overlook: an earthen platform about ten feet across at the
    bluff edge, a wooden rail along the seaward edge, the wet bench at
    the inner edge against the salal."""
    px, py = -4.0, 12.0
    make_cyl("Overlook_Platform", (px, py, 0.05), 1.55, 0.10, EARTH_WET, segments=18)
    make_cyl("Overlook_Platform_Edge", (px, py, 0.02), 1.75, 0.04, EARTH, segments=18)
    # rail along the seaward (west) edge
    for pi, ry in enumerate((py - 1.3, py, py + 1.3)):
        make_box(f"Overlook_Rail_Post_{pi}", (-5.35, ry, 0.60), (0.10, 0.10, 1.00), WOOD_WET)
    make_box("Overlook_Rail_Top", (-5.35, py, 1.12), (0.12, 2.80, 0.08), WOOD_WET)
    make_box("Overlook_Rail_Mid", (-5.35, py, 0.72), (0.06, 2.70, 0.06), WOOD_WET)
    # the bench at the inner edge, set against the salal
    make_box("Overlook_Bench_Seat", (-2.85, py, 0.46), (0.40, 1.50, 0.06), WOOD_WET)
    make_box("Overlook_Bench_Back", (-2.66, py, 0.700), (0.06, 1.50, 0.40), WOOD_WET)
    for li, ly in enumerate((py - 0.6, py + 0.6)):
        make_box(f"Overlook_Bench_Leg_{li}", (-2.85, ly, 0.215), (0.34, 0.08, 0.43), WOOD_WET)
    make_box("Bench_Wet_Sheen", (-2.85, py, 0.4915), (0.30, 1.30, 0.003), (0.42, 0.36, 0.28, 1.0))
    # (pass 400) ch12's morning only (tagged to the base view): the canvas bag,
    # the hexagon at his feet, his boot prints. Interlude II's walk on the
    # trail at 6:42 (cape_perpetua_trail) has his pack and none of them.
    # (pass 676) the morning's things are in the figure's view too (n132-143:
    # the fog lifts on the second stack while the hexagon is at his feet) —
    # the group cpo_mf (Background3D.VIEW_GROUPS) is both views
    O = "cpo_mf"
    # the canvas bag on the bench
    make_box("Canvas_Bag__" + O, (-2.85, py - 0.45, 0.58), (0.28, 0.20, 0.18), (0.62, 0.58, 0.48, 1.0))
    make_box("Canvas_Bag_Strap__" + O, (-2.85, py - 0.45, 0.682), (0.24, 0.05, 0.024), (0.48, 0.44, 0.36, 1.0))
    # THE HEXAGON on the platform's earthen floor between the boots and the rail
    hx, hy = -4.75, py + 0.15
    T = 0.10
    make_box("Hexagon_Cloth__" + O, (hx, hy, T + 0.002), (0.40, 0.36, 0.004), (0.78, 0.74, 0.64, 1.0))
    make_hexagon(hx, hy, T + 0.004, tag=O, aria=(0.155, -0.145))
    # the crow, landed on the rail beside him
    make_crow("Crow", -5.35, py - 0.55, 1.16, facing=1.0)
    # boot prints in the wet earth where he stood
    for bi, (bx, by) in enumerate(((-4.45, py + 0.32), (-4.45, py - 0.05))):
        make_box(f"Boot_Print_{bi}__" + O, (bx, by, 0.1015), (0.11, 0.30, 0.003), (0.20, 0.16, 0.12, 1.0))


def build_sea_stacks_2026_12():
    """THE SEA-STACKS AND THE FIGURE (pass 676). "The fog lifted enough that
    the row of sea-stacks two hundred yards out from the headland began to
    show. The sea-stacks came out of the fog one by one." "The figure was at
    the second stack from the headland. The figure was standing on the
    seaward edge of the second stack ... The figure was standing on the
    water. Or on nothing." "The figure was in a yellow slicker. The hood was
    up." "The figure was looking out to sea." (vol7 ch12_morning n131-138).
    The set had no stacks: n131-133 held the hexagon at his feet. Four basalt
    stacks in a row running out to sea west-north-west of the platform, the
    nearest ~150 m off; the figure on the seaward lip of the second, facing
    west, only in cape_perpetua_overlook_figure (n132-143; at n144 "the fog
    closed. The figure was gone. The sea-stack was the sea-stack").
    Draft N+1: surf at the stacks' feet, the fog moving back in between the
    headland and the stack (n144) as a view of its own."""
    from _props.view_tags import Views
    from _props import figures as FIG
    V = Views("cpo", {"m": "cape_perpetua_overlook", "f": "cape_perpetua_overlook_figure"})
    SEA_Z = -6.0
    BASALT = (0.22, 0.21, 0.20, 1.0)
    BASALT_LT = (0.30, 0.28, 0.26, 1.0)
    GRASS_TOP = (0.24, 0.32, 0.20, 1.0)
    # the row runs from the south-west out to the north-west, across the eye:
    # end-on (draft 1 of this pass) the four read from the rail as one block
    # and there was no "water between the stacks" (n132) to see
    # (pass 688) IN THE FOG until n131: the base view (n121-130, "The fog was in
    # the trees below the platform") and the trail have no stacks; the lifted
    # view (n131, n144-160) and the figure's (n132-143) have them (group cpo_stk)
    STK = "__cpo_stk"
    stacks = ((-140.0, -14.0, 4.6, 15.0), (-158.0, 6.0, 5.0, 17.0), (-178.0, 30.0, 4.0, 13.0), (-195.0, 52.0, 3.4, 10.0))
    for k, (cx, cy, r, h) in enumerate(stacks):
        make_cyl(f"Sea_Stack_{k}" + STK, (cx, cy, SEA_Z + h / 2.0), r, h, BASALT, segments=9)
        # craggy shoulders: the column is not a can
        for j in range(3):
            a = 0.9 + j * 2.1 + k * 0.7
            make_blob(f"Sea_Stack_{k}_Crag_{j}" + STK, (cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55,
                      SEA_Z + h * (0.30 + 0.18 * j)), r * 0.62, BASALT_LT if j % 2 else BASALT,
                      noise=0.32, seed=300 + k * 7 + j, squash=1.5)
        # the foot in the water
        make_blob(f"Sea_Stack_{k}_Foot" + STK, (cx, cy, SEA_Z + 0.6), r * 1.25, BASALT, noise=0.30, seed=330 + k, squash=0.35)
        # the flat top, grassed
        make_cyl(f"Sea_Stack_{k}_Top" + STK, (cx, cy, SEA_Z + h + 0.15), r * 0.96, 0.30, GRASS_TOP, segments=9)
    # the figure, on the seaward (west) lip of the second stack, facing west
    cx, cy, r, h = stacks[1]
    YELLOW = (0.95, 0.78, 0.10, 1.0)
    with V.tagged("f", FIG):
        FIG.make_standing_figure("Slicker_Figure", cx - r * 0.90, cy, heading=-math.pi / 2.0, h=1.66,
                                 coat=YELLOW, dress=YELLOW, pants=(0.18, 0.18, 0.20, 1.0),
                                 hair=YELLOW, z0=SEA_Z + h + 0.30)
    V.check()


def main():
    clear_scene()
    build_ground()
    build_lot()
    build_trail()
    build_platform()
    build_headland_trees_2026_10()
    build_sea_stacks_2026_12()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cape_perpetua_overlook.glb"))
    print(f"\n[build_cape_perpetua_overlook] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
