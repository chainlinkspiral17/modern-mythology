"""vehicle_cab — the inside of a parked vehicle, and the gravel turnout
it is parked in. vol6's car scenes, re-homed off louisiana_road
(2026-09-03).

The volume keeps putting two people in a parked car and letting them
say the thing they cannot say indoors: "Ben, in the driver's seat,
does not start the engine" (ch5, Eight Minutes — four of them in the
truck, the safe-deposit box, the fake wrist brace); Maya "in the dark
of the passenger seat" (ch5, 1776 kHz); BT and Diego eating El Rancho
in the lay-by — "a small gravel turnout the city has, at some point in
the past, paved over with a single picnic table that nobody uses" —
the flauta box open on the center console, the green-sauce packets,
the El Diablito packet leaking under BT's thigh (ch16); Jesse in the
Civic in the lot after the DJ (ch20); Claire in the white sedan "at
the gravel turnout past the last named road" (ch4, ch6). Those were
all rendered from the shoulder of a highway. This is the cab.

One cab stands for every vehicle: Ben's crew-cab pickup is the
model, because it is the volume's spine (Ben drives everyone home).
The camera sits at the center console looking forward over the dash
through the windshield, so the exterior color is mostly a hood and
the interior — dash, wheel, cradle, radio, console, the two front
seats — is what the frame is made of. Claire's white sedan is parked
further along the turnout and reads through the driver's window.

Coordinate frame: Blender Z-up. The truck sits at the origin facing
+Y (north); the two-lane road runs east-west across the top of the
windshield at y≈9.5, the turnout is the gravel south of it, the
picnic table east of the truck, the sedan west. glTF export remaps to
Godot (x, z, -y): the cab preset at godot (0, 1.28, -0.10) with zero
yaw looks straight up blender +Y, over the hood, at the road.

DRAFT 1 (2026-09-03): hollow crew cab (pan, floor, doors, glass,
pillars, roof, windshield, rear glass), dash with cluster + radio
head + phone in its cradle, wheel + column + key, two front buckets
and the console between them with the El Rancho spread (flauta tray,
guac cup, sauce packets, the foil ball, the fountain cup in the
holder, the leaking El Diablito on the driver's seat), the rear
bench, dome light + rearview + visors, the truck exterior (hood
block, fenders, grille, bumpers, bed + toolbox + cooler, tailgate,
wheels), the gravel turnout, the paved pad with the picnic table and
its barrel, the white sedan, the two-lane road with its shoulders and
a mile marker, cedar scrub, treeline far bands.
Draft 2 targets: headlight cones + dash-glow practical variants per
scene (the night preset), a second cab preset from the rear bench
(ch5's four-up), rain on the windshield for ch4_storm, a
Civic-shaped hatch variant behind the sedan for Jesse's scenes.

DRAFT 2 (2026-09-18, lore/_VISUAL_PROGRAM.md §3, 7 placements): treads
and lug rings on the truck's wheels, lathed fence and mile-marker
posts, the sedan from the vehicle kit, tapered scrub trunks, the picnic
table as planks on A-frame legs with somebody's initials; the cab's
WEAR (the heel-worn mat, the bolster's shine, the dash's dust line, a
door ding, the ruts deeper by the truck); D3 (the phone's charger cord
to the 12 V socket, the key ring, the pine tree on the mirror).
The draft-2 targets above stay open for draft 3.

DRAFT 3 (2026-10-09) — the wrong VEHICLE. ch16's El Rancho morning is
in BT's "2017, beige" Altima, a sedan; the flauta box, the cup, the
packets and BT's cradle phone were dressed into Ben's green pickup. The
Altima is now built into the turnout east of the truck
(build_altima_2026_10: the truck's cab run through plan.shifted 14 cm
lower in its own colours, a sedan body round it) and carries the spread;
the truck keeps Finn's duffel (vol7). New preset `vehicle_cab_altima`;
ch16 routes to it; its inserts + closeups are `__vehicle_cab_altima`.

Same night: Finn's truck (vol7) moved out to cabin_road, the duffel with it.

Draft 4 targets: the Civic (vol6 ch19/ch20 — Ben/Jesse "in the Civic")
still renders in the pickup: a hatch cab, or the Altima preset with a
per-scene note; the sedan's raked windshield and roofline (the shifted
cab keeps the truck's upright glass); Finn's truck (vol7) is not Ben's
green one — the crow on the dash, the shortwave in the back; the night
rig; rain for ch4_storm.

DRAFT 9 (2026-12-24, the splat pass): SAM'S COROLLA AT NIGHT is its own car
and its own street (SamCar_*, SamView_*, in vehicle_cab_corolla_night and in no
other view; that preset's `strip` list in Background3D.gd takes the other
vehicles and their turnout away). A sedan with thickness from every side, the
Kwik Stop's lot round it, Gallatin, the Gas & Go across, Fifth, shops, two
streets of houses, the woods. Live oaks and crape myrtles on the median. Its
lights are the Sam_* nodes of vehicle_cab.tscn: a bright moon from behind her
with a shadow, a sky fill, the two canopies, three street lamps.
Draft 10 targets: the same car by day (vehicle_cab_corolla still has draft
4's), headlights passing on Gallatin, the store's sign glow on wet tar.
"""
import os, sys, contextlib, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_cyl, make_blob, make_wedge, make_lathe, make_chamfer_box,
                             make_tube, make_rot_box, make_taper_cyl, export_glb)
from _props.detail import make_far_bands

GRAVEL = (0.56, 0.52, 0.44, 1.0)
ASPHALT = (0.30, 0.30, 0.32, 1.0)
CONCRETE = (0.62, 0.61, 0.58, 1.0)
TRUCK_GREEN = (0.22, 0.34, 0.24, 1.0)
TRUCK_GREEN_DK = (0.16, 0.26, 0.18, 1.0)
GLASS = (0.55, 0.62, 0.70, 0.35)
CHROME = (0.72, 0.74, 0.76, 1.0)
RUBBER = (0.12, 0.12, 0.13, 1.0)
DASH = (0.20, 0.19, 0.18, 1.0)
DASH_LT = (0.28, 0.27, 0.25, 1.0)
SEAT = (0.40, 0.36, 0.30, 1.0)
SEAT_DK = (0.32, 0.29, 0.24, 1.0)
HEADLINER = (0.66, 0.64, 0.58, 1.0)
SCREEN = (0.55, 0.72, 0.90, 1.0)
FOIL = (0.80, 0.82, 0.84, 1.0)
SAUCE_GREEN = (0.46, 0.66, 0.30, 1.0)
SAUCE_RED = (0.62, 0.16, 0.10, 1.0)
CARD = (0.86, 0.78, 0.60, 1.0)
WOOD = (0.50, 0.40, 0.28, 1.0)

# cab envelope (blender): floor top z 0.46, belt line z 1.20, roof z 1.72
Z_FLOOR = 0.46
Z_BELT = 1.20
Z_ROOF = 1.72


def build_ground():
    make_box("Ground_Far", (0.0, 0.0, -0.07), (700.0, 700.0, 0.02), (0.30, 0.34, 0.22, 1.0))
    # the turnout: gravel south of the road, the road east-west
    make_box("Gravel_Turnout", (0.0, -1.0, -0.02), (26.0, 12.0, 0.04), GRAVEL)
    make_box("Turnout_Ruts", (-2.0, 0.0, 0.0005), (14.0, 0.6, 0.001), (0.50, 0.46, 0.38, 1.0))
    make_box("Road_Shoulder_S", (0.0, 5.5, -0.025), (300.0, 1.0, 0.05), (0.50, 0.47, 0.40, 1.0))
    make_box("Road_Asphalt", (0.0, 9.5, -0.03), (300.0, 7.0, 0.06), ASPHALT)
    make_box("Road_Shoulder_N", (0.0, 13.5, -0.025), (300.0, 1.0, 0.05), (0.50, 0.47, 0.40, 1.0))
    make_box("Road_Ditch_N", (0.0, 15.0, -0.045), (300.0, 2.0, 0.03), (0.26, 0.30, 0.18, 1.0))
    for i in range(30):
        make_box(f"Road_Center_Dash_{i}", (-72.5 + i * 5.0, 9.5, 0.002), (2.4, 0.12, 0.004), (0.82, 0.80, 0.60, 1.0))
    make_box("Road_Edge_Line_S", (0.0, 6.15, 0.002), (300.0, 0.10, 0.004), (0.86, 0.86, 0.84, 1.0))
    make_box("Road_Edge_Line_N", (0.0, 12.85, 0.002), (300.0, 0.10, 0.004), (0.86, 0.86, 0.84, 1.0))
    # mile marker on the far shoulder
    make_lathe("Mile_Marker_Post", (3.5, 13.8, 0.0), [(0.04, 0.0), (0.04, 1.75), (0.03, 1.8), (0.0, 1.8)], (0.40, 0.42, 0.40, 1.0), segments=6)
    make_box("Mile_Marker_Sign", (3.5, 13.8, 1.75), (0.22, 0.02, 0.36), (0.16, 0.42, 0.24, 1.0))
    # a fence line along the far ditch
    for i in range(14):
        make_lathe(f"Fence_Post_{i}", (-39.0 + i * 6.0, 16.5, 0.0), [(0.05, 0.0), (0.05, 1.15), (0.035, 1.2), (0.0, 1.2)], (0.36, 0.30, 0.22, 1.0), segments=6)
    make_box("Fence_Wire_Top", (0.0, 16.5, 1.12), (80.0, 0.01, 0.01), (0.50, 0.50, 0.48, 1.0))
    make_box("Fence_Wire_Mid", (0.0, 16.5, 0.72), (80.0, 0.01, 0.01), (0.50, 0.50, 0.48, 1.0))


def build_truck_exterior():
    """Ben's crew-cab pickup — green, a bed with a toolbox and the
    cooler. Skins are 25 mm plates OUTSIDE the cab shell (x ±0.90),
    wheels outside the skins (x ±0.94..1.20) so nothing intersects."""
    # underbody pan, the floor of the cab, the bed
    make_box("Truck_Pan", (0.0, -0.8, 0.35), (1.80, 5.60, 0.10), RUBBER)
    make_box("Cab_Floor", (0.0, 0.0, 0.43), (1.80, 3.10, 0.06), DASH)
    make_box("Truck_Bed_Floor", (0.0, -2.80, 0.49), (1.87, 2.40, 0.06), TRUCK_GREEN_DK)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Truck_Bed_Side_{nm}", (sgn * 0.9175, -2.80, 0.795), (0.035, 2.40, 0.55), TRUCK_GREEN)
    make_box("Truck_Tailgate", (0.0, -4.025, 0.795), (1.80, 0.05, 0.55), TRUCK_GREEN)
    make_box("Truck_Rear_Bumper", (0.0, -4.11, 0.50), (2.00, 0.12, 0.16), CHROME)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Truck_Taillight_{nm}", (sgn * 0.70, -4.06, 0.85), (0.22, 0.02, 0.14), (0.70, 0.12, 0.10, 1.0))
    # bed contents: the crossbed toolbox and the cooler with the sandwiches
    make_box("Truck_Toolbox", (0.0, -1.85, 0.73), (1.70, 0.45, 0.42), (0.74, 0.76, 0.78, 1.0))
    make_box("Truck_Toolbox_Lid_Lip", (0.0, -1.85, 0.955), (1.72, 0.47, 0.03), (0.66, 0.68, 0.70, 1.0))
    make_box("Cooler_Body", (0.35, -3.20, 0.72), (0.55, 0.38, 0.40), (0.86, 0.86, 0.84, 1.0))
    make_box("Cooler_Lid", (0.35, -3.20, 0.945), (0.57, 0.40, 0.05), (0.22, 0.34, 0.60, 1.0))
    make_cyl("Bed_Rope_Coil", (-0.45, -3.30, 0.56), 0.16, 0.08, (0.72, 0.64, 0.46, 1.0), segments=10)
    # hood block + slope, cowl, fenders, grille, bumper, lights
    make_box("Truck_Hood_Block", (0.0, 2.45, 0.74), (1.80, 1.70, 0.56), TRUCK_GREEN)
    make_wedge("Truck_Hood_Slope", (0.0, 2.45, 1.10), (1.80, 1.70, 0.20), TRUCK_GREEN, high_end="-Y")
    make_box("Truck_Cowl", (0.0, 1.575, 0.83), (1.86, 0.05, 0.74), TRUCK_GREEN)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Truck_Fender_F_{nm}", (sgn * 0.9125, 2.45, 0.785), (0.025, 1.70, 0.55), TRUCK_GREEN)
        make_box(f"Truck_Mirror_Arm_{nm}", (sgn * 1.02, 1.30, 1.30), (0.20, 0.04, 0.04), RUBBER)
        make_box(f"Truck_Mirror_{nm}", (sgn * 1.16, 1.30, 1.30), (0.08, 0.14, 0.18), TRUCK_GREEN_DK)
    make_box("Truck_Grille", (0.0, 3.33, 0.75), (1.80, 0.06, 0.50), (0.22, 0.22, 0.24, 1.0))
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Truck_Headlight_{nm}", (sgn * 0.62, 3.37, 0.88), (0.34, 0.02, 0.18), (0.88, 0.88, 0.80, 1.0))
    make_box("Truck_Front_Bumper", (0.0, 3.43, 0.50), (2.00, 0.14, 0.18), CHROME)
    make_box("Truck_Plate", (0.0, 3.51, 0.50), (0.30, 0.01, 0.15), (0.88, 0.86, 0.80, 1.0))
    # wheels: outside the skins
    for wi, (wx, wy) in enumerate(((-1.07, 2.50), (1.07, 2.50), (-1.07, -2.60), (1.07, -2.60))):
        make_cyl(f"Truck_Wheel_{wi}", (wx, wy, 0.40), 0.40, 0.26, RUBBER, axis="X", segments=14)
        make_cyl(f"Truck_Tread_{wi}", (wx, wy, 0.40), 0.405, 0.18, (0.16, 0.16, 0.17, 1.0), axis="X", segments=14)
        make_cyl(f"Truck_Hubcap_{wi}", (wx + (0.135 if wx > 0 else -0.135), wy, 0.40), 0.18, 0.01,
                 (0.60, 0.62, 0.64, 1.0), axis="X", segments=10)
        make_cyl(f"Truck_Lug_{wi}", (wx + (0.142 if wx > 0 else -0.142), wy, 0.40), 0.05, 0.006, (0.40, 0.42, 0.44, 1.0), axis="X", segments=6)


def build_cab_shell():
    """Doors, pillars, glass, roof — the hollow the camera sits in."""
    for sgn, nm in ((1, "R"), (-1, "L")):
        x_skin = sgn * 0.9125
        x_glass = sgn * 0.915
        x_pillar = sgn * 0.91
        # door panels below the belt line, front and rear, the B pillar between
        make_box(f"Cab_Door_F_{nm}", (x_skin, 0.75, 0.83), (0.025, 1.30, 0.74), TRUCK_GREEN)
        make_box(f"Cab_Door_R_{nm}", (x_skin, -0.725, 0.83), (0.025, 1.35, 0.74), TRUCK_GREEN)
        make_box(f"Cab_Side_Cowl_{nm}", (x_skin, 1.475, 0.83), (0.025, 0.15, 0.74), TRUCK_GREEN)
        make_box(f"Cab_Side_Rear_{nm}", (x_skin, -1.475, 0.83), (0.025, 0.15, 0.74), TRUCK_GREEN)
        make_box(f"Cab_Pillar_A_{nm}", (x_pillar, 1.50, 1.46), (0.03, 0.10, 0.52), TRUCK_GREEN_DK)
        make_box(f"Cab_Pillar_B_{nm}", (x_pillar, 0.025, 1.46), (0.03, 0.15, 0.52), TRUCK_GREEN_DK)
        make_box(f"Cab_Pillar_C_{nm}", (x_pillar, -1.475, 1.46), (0.03, 0.15, 0.52), TRUCK_GREEN_DK)
        make_box(f"Cab_Glass_F_{nm}", (x_glass, 0.775, 1.46), (0.02, 1.25, 0.50), GLASS)
        make_box(f"Cab_Glass_R_{nm}", (x_glass, -0.75, 1.46), (0.02, 1.20, 0.50), GLASS)
        # interior door card + armrest + handle
        make_box(f"Cab_Door_Card_{nm}", (sgn * 0.885, 0.75, 0.83), (0.03, 1.28, 0.72), DASH_LT)
        make_box(f"Cab_Armrest_{nm}", (sgn * 0.82, 0.55, 0.98), (0.10, 0.50, 0.06), DASH)
        make_box(f"Cab_Door_Handle_{nm}", (sgn * 0.855, 1.05, 1.08), (0.03, 0.14, 0.03), CHROME)
    make_box("Cab_Windshield", (0.0, 1.565, 1.46), (1.76, 0.02, 0.50), GLASS)
    make_box("Cab_Windshield_Header", (0.0, 1.565, 1.71), (1.80, 0.03, 0.02), TRUCK_GREEN_DK)
    make_box("Cab_Rear_Glass", (0.0, -1.565, 1.46), (1.76, 0.02, 0.50), GLASS)
    make_box("Cab_Back_Wall", (0.0, -1.575, 0.83), (1.86, 0.05, 0.74), TRUCK_GREEN)
    make_box("Cab_Roof", (0.0, 0.0, 1.75), (1.86, 3.16, 0.06), TRUCK_GREEN)
    make_box("Cab_Headliner", (0.0, 0.0, 1.715), (1.76, 3.06, 0.01), HEADLINER)
    # dome light, rearview, visors
    make_box("Dome_Light", (0.0, -0.30, 1.70), (0.14, 0.10, 0.02), (0.96, 0.92, 0.80, 1.0))
    make_cyl("Rearview_Stalk", (0.0, 1.42, 1.66), 0.012, 0.09, RUBBER, segments=6)
    make_box("Rearview_Mirror", (0.0, 1.40, 1.58), (0.26, 0.05, 0.07), (0.30, 0.34, 0.38, 1.0))
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Sun_Visor_{nm}", (sgn * 0.47, 1.32, 1.695), (0.60, 0.30, 0.02), HEADLINER)


def build_dash():
    """Dash face + top, the cluster, the radio head, the vents, the
    phone in its dashboard cradle (BT presses play), the wheel."""
    make_box("Dash_Face", (0.0, 1.00, 0.77), (1.80, 0.10, 0.62), DASH)
    make_chamfer_box("Dash_Top", (0.0, 1.25, 1.13), (1.80, 0.60, 0.10), DASH_LT, chamfer=0.04)
    make_box("Dash_Defrost_Slot", (0.0, 1.45, 1.181), (1.30, 0.06, 0.002), RUBBER)
    # cluster behind the wheel
    make_box("Gauge_Cluster", (-0.46, 0.94, 0.98), (0.36, 0.02, 0.16), (0.10, 0.10, 0.11, 1.0))
    make_cyl("Gauge_Speedo", (-0.54, 0.928, 0.98), 0.055, 0.004, (0.80, 0.78, 0.70, 1.0), axis="Y", segments=12)
    make_cyl("Gauge_Tach", (-0.38, 0.928, 0.98), 0.055, 0.004, (0.80, 0.78, 0.70, 1.0), axis="Y", segments=12)
    # center stack: vents, the radio head with its dial, the climate knobs
    for vi, vx in enumerate((-0.16, 0.16)):
        make_box(f"Dash_Vent_{vi}", (vx, 0.94, 1.02), (0.14, 0.02, 0.06), (0.14, 0.14, 0.15, 1.0))
    make_box("Radio_Head", (0.0, 0.94, 0.90), (0.32, 0.02, 0.10), (0.12, 0.12, 0.13, 1.0))
    make_box("Radio_Display", (0.04, 0.928, 0.915), (0.14, 0.004, 0.03), (0.92, 0.62, 0.22, 1.0))
    make_cyl("Radio_Dial", (-0.11, 0.925, 0.90), 0.022, 0.014, CHROME, axis="Y", segments=10)
    make_cyl("Radio_Knob_Tune", (0.12, 0.925, 0.885), 0.012, 0.012, CHROME, axis="Y", segments=8)
    for ki, kx in enumerate((-0.10, 0.0, 0.10)):
        make_cyl(f"Climate_Knob_{ki}", (kx, 0.94, 0.76), 0.02, 0.014, DASH_LT, axis="Y", segments=8)   # on the dash face (0.95)
    make_box("Hazard_Button", (0.0, 0.948, 0.985), (0.03, 0.004, 0.02), (0.80, 0.18, 0.12, 1.0))
    # the phone in the dashboard cradle, screen lit
    make_box("Phone_Cradle", (0.22, 1.08, 1.25), (0.10, 0.03, 0.14), RUBBER)
    make_box("Phone_Cradle_Foot", (0.22, 1.08, 1.19), (0.06, 0.05, 0.02), RUBBER)
    make_box("Phone", (0.22, 1.058, 1.26), (0.076, 0.012, 0.152), (0.08, 0.08, 0.09, 1.0))
    make_box("Phone_Screen", (0.22, 1.0515, 1.26), (0.066, 0.001, 0.138), SCREEN)
    make_box("Phone_Play_Bar", (0.22, 1.0508, 1.21), (0.05, 0.0005, 0.012), (0.20, 0.24, 0.30, 1.0))
    # steering wheel, column, ignition key
    make_cyl("Steering_Column", (-0.46, 0.875, 0.98), 0.03, 0.15, DASH, axis="Y", segments=8)
    # the wheel is a torus (a lathe loop) — it lies in the XZ plane, so it
    # is built as a stack of thin rings around Y: a ring section revolved
    # about the column axis would need a Y-axis lathe; the loop lathe
    # revolves about Z, so we build the rim as a loop and tip it by
    # building it in the vertical: a Y-axis torus = a loop lathe rotated.
    # Simplest faithful stand-in: the rim as sixteen short chamfered
    # segments on the circle, which reads as a round grip in the hand.
    import math as _m
    for si in range(16):
        a = si * 2.0 * _m.pi / 16.0
        make_chamfer_box(f"Steering_Rim_{si}", (-0.46 + 0.19 * _m.cos(a), 0.78, 0.98 + 0.19 * _m.sin(a)), (0.075, 0.032, 0.032), (0.16, 0.15, 0.14, 1.0), chamfer=0.01)
    make_lathe("Steering_Hub", (-0.46, 0.78, 0.98), [(0.0, 0.0), (0.07, 0.0), (0.075, 0.02), (0.06, 0.05), (0.0, 0.055)], DASH, segments=12)
    make_box("Steering_Spoke_L", (-0.56, 0.78, 0.98), (0.10, 0.02, 0.03), DASH)
    make_box("Steering_Spoke_R", (-0.36, 0.78, 0.98), (0.10, 0.02, 0.03), DASH)
    make_box("Steering_Spoke_D", (-0.46, 0.78, 0.89), (0.03, 0.02, 0.18), DASH)   # hub to rim (2026-09-22)
    make_box("Steering_Spoke_U", (-0.46, 0.78, 1.10), (0.03, 0.02, 0.14), DASH)
    for di, ang_ in enumerate((0.785, 2.356, 3.927, 5.498)):   # four diagonal spokes: the rim segments between them ride these
        make_rot_box(f"Steering_Spoke_X{di}", (-0.46 + 0.105 * _m.cos(ang_), 0.78, 0.98 + 0.105 * _m.sin(ang_)), (0.14, 0.02, 0.03), DASH, pitch=-ang_)   # out to the rim (2026-09-22: 1.2 cm short of four segments)
    # the key in the column's right flank (2026-09-22: it hung 8 cm off the column)
    make_box("Ignition_Key", (-0.425, 0.86, 0.98), (0.01, 0.05, 0.02), CHROME)
    make_box("Ignition_Fob", (-0.425, 0.83, 0.96), (0.02, 0.01, 0.03), (0.30, 0.28, 0.26, 1.0))
    # pedals, floor mats
    for pi, px in enumerate((-0.52, -0.40)):
        make_box(f"Pedal_{pi}", (px, 1.10, 0.56), (0.06, 0.02, 0.10), RUBBER)
        make_box(f"Pedal_{pi}_Arm", (px, 1.075, 0.66), (0.02, 0.05, 0.20), DASH)   # to the dash's underside (2026-09-22)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Floor_Mat_F_{nm}", (sgn * 0.46, 0.65, 0.463), (0.55, 0.60, 0.006), (0.15, 0.15, 0.15, 1.0))
        make_box(f"Floor_Mat_R_{nm}", (sgn * 0.46, -0.60, 0.463), (0.55, 0.50, 0.006), (0.15, 0.15, 0.15, 1.0))
    make_box("Glovebox_Door", (0.46, 0.945, 0.86), (0.50, 0.01, 0.26), DASH_LT)
    # (pass 398) its latch: the closed glove box is a close-up's subject now
    make_box("Glovebox_Latch", (0.46, 0.934, 0.95), (0.09, 0.012, 0.026), (0.78, 0.78, 0.80, 1.0))
    # (pass 398) no map on the dash: vol 6 ch14 says "The map is in his glove
    # compartment", and this cab is every truck in vol 6 (ch8, ch14, ch18,
    # ch19, ch22) — the sheet lay on all their dashboards. The line looks at
    # the closed glove box now (shot_insert_glovebox).
    # (pass 598) ch14 and ch19 are not trucks: they are in the Civic
    # (build_civic_2026_12), which has its own glovebox frame.


def build_seats():
    """Two front buckets, the rear bench, and the console between the
    fronts — the console is where the El Rancho box opens."""
    for sgn, nm in ((-1, "Driver"), (1, "Passenger")):
        x = sgn * 0.46
        make_chamfer_box(f"Seat_{nm}_Base", (x, 0.15, 0.67), (0.62, 0.55, 0.42), SEAT, chamfer=0.05)
        make_chamfer_box(f"Seat_{nm}_Back", (x, -0.18, 1.23), (0.62, 0.12, 0.70), SEAT, chamfer=0.04)
        make_box(f"Seat_{nm}_Bolster", (x, 0.15, 0.905), (0.62, 0.55, 0.05), SEAT_DK)
        make_box(f"Seat_{nm}_Headrest", (x, -0.18, 1.645), (0.28, 0.10, 0.13), SEAT_DK)
        make_cyl(f"Seat_{nm}_Headrest_Post", (x, -0.18, 1.585), 0.008, 0.01, CHROME, segments=6)
        make_box(f"Seatbelt_Buckle_{nm}", (x - sgn * 0.26, 0.05, 0.955), (0.04, 0.10, 0.05), (0.14, 0.14, 0.15, 1.0))
    make_chamfer_box("Rear_Bench_Base", (0.0, -0.90, 0.66), (1.70, 0.50, 0.40), SEAT, chamfer=0.05)
    make_chamfer_box("Rear_Bench_Back", (0.0, -1.21, 1.21), (1.70, 0.12, 0.70), SEAT, chamfer=0.04)
    make_box("Rear_Bench_Bolster", (0.0, -0.90, 0.885), (1.70, 0.50, 0.05), SEAT_DK)
    # console
    make_chamfer_box("Console", (0.0, 0.15, 0.61), (0.28, 0.70, 0.30), DASH, chamfer=0.03)
    make_box("Console_Lid", (0.0, -0.10, 0.775), (0.26, 0.20, 0.03), DASH_LT)
    make_cyl("Cupholder_Ring", (0.0, 0.42, 0.765), 0.05, 0.01, DASH_LT, segments=12)
    make_cyl("Shifter_Boot", (0.0, 0.05, 0.775), 0.035, 0.03, RUBBER, segments=8)
    make_cyl("Shifter_Stalk", (0.0, 0.05, 0.86), 0.012, 0.14, CHROME, segments=6)
    make_lathe("Shifter_Knob", (0.0, 0.05, 0.93), [(0.0, 0.0), (0.02, 0.0), (0.032, 0.02), (0.03, 0.045), (0.0, 0.055)], (0.16, 0.15, 0.14, 1.0), segments=10)


def build_el_rancho():
    """The El Rancho spread — in BT's Altima since draft 3 (it is run
    inside build_altima_2026_10's shifted block). "He opens the box on the center console
    between them. The flautas are five rolled fried chicken cylinders
    with a small cup of guacamole in the corner of the box. He pours
    one of the green-sauce packets over the flautas." Later the
    dashboard accumulates the foil and three of the fourteen packets,
    and one El Diablito, dropped between BT's legs, ends up on the
    driver's seat under his thigh. "The packet leaks slowly."
    The fountain cup in the holder: "BT, in the driver's seat, looks
    at the cup." """
    bx, by, bz = 0.0, 0.25, 0.76   # tray bottom on the console top
    make_box("Flauta_Tray", (bx, by, bz + 0.004), (0.20, 0.14, 0.008), CARD)
    make_box("Flauta_Tray_Wall_S", (bx, by - 0.0675, bz + 0.024), (0.20, 0.005, 0.032), CARD)
    make_box("Flauta_Tray_Wall_N", (bx, by + 0.0675, bz + 0.024), (0.20, 0.005, 0.032), CARD)
    make_box("Flauta_Tray_Wall_W", (bx - 0.0975, by, bz + 0.024), (0.005, 0.13, 0.032), CARD)
    make_box("Flauta_Tray_Wall_E", (bx + 0.0975, by, bz + 0.024), (0.005, 0.13, 0.032), CARD)
    make_box("Flauta_Lid", (bx, by + 0.075, bz + 0.078), (0.20, 0.008, 0.14), CARD)
    for fi in range(5):
        make_cyl(f"Flauta_{fi}", (bx - 0.045 + fi * 0.0225, by - 0.015, bz + 0.02), 0.011, 0.11,
                 (0.72, 0.52, 0.26, 1.0), axis="Y", segments=8)
    make_box("Flauta_Sauce_Pour", (bx - 0.02, by - 0.01, bz + 0.0315), (0.10, 0.08, 0.002), SAUCE_GREEN)
    make_cyl("Guac_Cup", (bx + 0.075, by + 0.04, bz + 0.023), 0.02, 0.03, (0.94, 0.94, 0.92, 1.0), segments=10)
    make_cyl("Guac_Cup_Fill", (bx + 0.075, by + 0.04, bz + 0.0395), 0.018, 0.003, (0.46, 0.60, 0.26, 1.0), segments=10)
    # the fountain cup in the holder
    make_lathe("Cup", (0.0, 0.42, 0.77), [(0.0, 0.0), (0.034, 0.0), (0.036, 0.01), (0.044, 0.16), (0.045, 0.17), (0.0, 0.17)], (0.90, 0.30, 0.22, 1.0), segments=14)
    make_lathe("Cup_Lid", (0.0, 0.42, 0.94), [(0.0, 0.0), (0.047, 0.0), (0.047, 0.006), (0.036, 0.012), (0.014, 0.02), (0.0, 0.02)], (0.92, 0.92, 0.90, 1.0), segments=14)
    make_cyl("Cup_Straw", (0.012, 0.415, 1.02), 0.003, 0.14, (0.86, 0.86, 0.84, 1.0), segments=6)
    # the dash accumulates: foil, three packets
    make_blob("Foil_Ball", (-0.20, 1.20, 1.21), 0.03, FOIL, noise=0.3, seed=3, squash=0.9)
    make_box("Packet_Green_0", (0.02, 1.15, 1.182), (0.05, 0.032, 0.004), SAUCE_GREEN)
    make_box("Packet_Green_1", (0.09, 1.30, 1.182), (0.05, 0.032, 0.004), SAUCE_GREEN)
    make_box("Packet_Diablito_Dash", (-0.06, 1.34, 1.182), (0.05, 0.032, 0.004), SAUCE_RED)
    # the El Diablito on the driver's seat, leaking
    make_box("Packet_Leak", (-0.36, 0.30, 0.9305), (0.07, 0.055, 0.001), (0.40, 0.10, 0.07, 1.0))
    make_box("Packet_Diablito_Seat", (-0.36, 0.30, 0.9335), (0.05, 0.032, 0.005), SAUCE_RED)
    # the paper bag, folded, on the passenger floor
    make_box("El_Rancho_Bag", (0.52, 0.85, 0.53), (0.22, 0.14, 0.13), (0.72, 0.60, 0.42, 1.0))


def build_finn_duffel():
    """vol7 ch2_morning, in Finn's truck — split from the El Rancho
    spread (2026-10-09), which moved into BT's Altima. Not built in THIS
    set any more: Finn's truck is in cabin_road (build_finn_truck_2026_10
    runs this cab's functions there), and the duffel rode in Ben's pickup
    through every vol6 scene."""
    # Finn's duffel on the passenger seat (vol7 ch2_morning): the cloth
    # unwrapped, the piece of charred wood on it — "three inches long"
    make_box("Duffel", (0.50, 0.15, 1.035), (0.34, 0.26, 0.21), (0.32, 0.36, 0.30, 1.0))
    make_box("Duffel_Strap", (0.50, 0.15, 1.1425), (0.36, 0.05, 0.005), (0.24, 0.26, 0.22, 1.0))
    make_box("Duffel_Cloth", (0.50, 0.15, 1.147), (0.22, 0.18, 0.004), (0.78, 0.74, 0.66, 1.0))
    make_box("Charred_Wood", (0.50, 0.15, 1.162), (0.076, 0.028, 0.026), (0.10, 0.08, 0.07, 1.0))
    make_box("Charred_Wood_Ember_Line", (0.50, 0.15, 1.1755), (0.05, 0.004, 0.001), (0.36, 0.20, 0.10, 1.0))


def build_turnout_furniture():
    """The single picnic table nobody uses, on its paved pad, with a
    barrel; the white sedan further along the turnout."""
    px, py = 5.0, -3.5
    make_box("Picnic_Pad", (px, py, 0.03), (3.2, 2.8, 0.06), CONCRETE)
    # the picnic table nobody uses: planked top and benches on A-frame legs
    for pi3 in range(4):
        make_chamfer_box(f"Picnic_Table_Plank_{pi3}", (px, py - 0.27 + pi3 * 0.18, 0.785), (1.80, 0.16, 0.04), WOOD, chamfer=0.006)
    for sgn, nm in ((1, "N"), (-1, "S")):
        make_chamfer_box(f"Picnic_Bench_{nm}", (px, py + sgn * 0.60, 0.47), (1.80, 0.26, 0.04), WOOD, chamfer=0.006)
    for sgn, nm in ((1, "E"), (-1, "W")):
        for lsgn in (-1, 1):
            make_rot_box(f"Picnic_Leg_{nm}_{lsgn:+d}", (px + sgn * 0.70, py + lsgn * 0.30, 0.40), (0.06, 0.10, 0.80), (0.44, 0.34, 0.24, 1.0), roll=lsgn * 0.55)
        make_box(f"Picnic_Brace_{nm}", (px + sgn * 0.70, py, 0.45), (0.06, 1.50, 0.08), (0.44, 0.34, 0.24, 1.0))
    make_box("Picnic_Initials", (px + 0.30, py + 0.05, 0.811), (0.10, 0.06, 0.002), (0.34, 0.26, 0.18, 1.0))
    make_cyl("Trash_Barrel", (px + 1.9, py + 0.9, 0.45), 0.28, 0.90, (0.28, 0.30, 0.30, 1.0), segments=12)
    make_cyl("Trash_Barrel_Rim", (px + 1.9, py + 0.9, 0.915), 0.30, 0.03, (0.20, 0.22, 0.22, 1.0), segments=12)
    # Claire's white sedan, nose to the road, west of the truck
    # draft 2 (2026-09-18): Claire's sedan from the vehicle kit, nose to the road
    from _props.vehicles import make_car
    make_car("Sedan", -8.5, -2.5, 4.4, (0.90, 0.90, 0.88, 1.0), along="Y", z0=-0.02)


def build_scrub():
    """Cedar scrub across the road and behind the turnout."""
    for i, (x, y, r, s) in enumerate(((-14.0, 20.0, 2.2, 1), (-7.0, 21.5, 1.8, 2), (1.0, 19.5, 2.4, 3),
                                      (8.0, 22.0, 2.0, 4), (15.0, 20.5, 2.6, 5), (22.0, 21.0, 1.9, 6),
                                      (-10.0, -12.5, 2.0, 7), (0.5, -13.5, 2.4, 8), (11.0, -12.0, 1.8, 9),
                                      (-20.0, -11.0, 2.2, 10), (19.0, -13.0, 2.3, 11))):
        make_taper_cyl(f"Scrub_{i}_Trunk", (x, y, 0.9), 0.16, 0.09, 1.8, (0.30, 0.24, 0.18, 1.0), segments=6)
        make_blob(f"Scrub_{i}_Crown", (x, y, 1.8 + r * 0.8), r, (0.24, 0.32, 0.20, 1.0), noise=0.24, seed=s, squash=0.85)


def build_horizon():
    make_far_bands("FarTrees", (0.22, 0.28, 0.18),
                   [(60.0, 90.0, 7.0, 0.90), (120.0, 150.0, 9.0, 0.72),
                    (250.0, 260.0, 11.0, 0.55), (500.0, 420.0, 14.0, 0.42)],
                   cx=0.0, cy=0.0, profile="treeline")


def build_draft4_2026_09():
    """DRAFT 2 (2026-09-18, lore/_VISUAL_PROGRAM.md §3; the cab carries 7
    placements). The cab's WEAR: the driver's heel-worn mat, the
    bolster's shine, the dash's dust line under the windshield, a
    parking-lot ding on the passenger door skin, the turnout's tire
    ruts deeper by the truck. D3: the phone's charger cord to the 12 V
    socket, the key ring, a pine-tree freshener on the mirror.
    """
    from _props.detail import make_floor_stain
    make_box("Wear_Heel", (-0.52, 0.85, 0.467), (0.16, 0.20, 0.003), (0.24, 0.23, 0.22, 1.0))
    make_box("Wear_Bolster_Shine", (-0.46, 0.30, 0.933), (0.30, 0.22, 0.003), (0.46, 0.42, 0.35, 1.0))
    make_box("Wear_Dust_Line", (0.0, 1.50, 1.183), (1.60, 0.03, 0.002), (0.34, 0.33, 0.30, 1.0))
    make_chamfer_box("Ding", (0.928, 0.95, 0.72), (0.012, 0.10, 0.06), TRUCK_GREEN_DK, chamfer=0.004)
    make_floor_stain("Wear_Rut_Deep", (-1.07, 0.5), radius=0.6, tint=(0.48, 0.44, 0.36, 1.0), segments=10)
    make_tube("Cord_1", [(0.22, 1.07, 1.19), (0.22, 1.02, 1.05), (0.10, 0.96, 0.85), (0.02, 0.94, 0.80)], 0.004, (0.90, 0.90, 0.88, 1.0), segments=4)
    make_cyl("Socket_12V", (0.0, 0.925, 0.80), 0.014, 0.01, (0.12, 0.12, 0.13, 1.0), axis="Y", segments=8)
    make_tube("Key_Ring", [(-0.425, 0.845, 0.975), (-0.415, 0.845, 0.955), (-0.435, 0.845, 0.945), (-0.445, 0.845, 0.965), (-0.425, 0.845, 0.975)], 0.003, CHROME, segments=4)
    make_tube("Freshener_String", [(0.0, 1.40, 1.545), (0.0, 1.40, 1.46)], 0.002, (0.60, 0.60, 0.58, 1.0), segments=4)
    make_box("Freshener", (0.0, 1.40, 1.42), (0.06, 0.003, 0.08), (0.24, 0.50, 0.30, 1.0))


ALT_X, ALT_Y, ALT_DZ = 9.5, 0.5, -0.14          # the Altima's cab origin and how much lower it rides
COR_X, COR_Y, COR_DZ = -14.0, 0.5, -0.16        # (pass 78) Sam's Corolla, west of the turnout, lower still
COROLLA = (0.60, 0.64, 0.68, 1.0)
COROLLA_DK = (0.46, 0.50, 0.54, 1.0)
BEIGE = (0.72, 0.64, 0.52, 1.0)
BEIGE_DK = (0.58, 0.51, 0.42, 1.0)


def build_altima_2026_10():
    """DRAFT 3 (2026-10-09): BT'S ALTIMA. ch16's whole morning happens in
    "a 2017, beige, with the small clean of a car that has not been
    washed recently but has not, otherwise, been allowed to get dirty
    inside" — "BT, at the wheel ... The car is the space BT gets to set
    the terms of" — and the El Rancho spread, the cradle phone, the
    fountain cup were all dressed into Ben's green crew-cab pickup.
    The Altima parks east of the truck in the turnout, nose to the
    road, the picnic table off its left rear ("Eat in the car, eat at
    the table?"); its cab is the truck's cab run through plan.shifted
    14 cm lower and in its own colours (the doors, pillars, glass, dash,
    wheel, seats and console), and the sedan body is built round it:
    the long low hood, the trunk deck, the fascia, the wheels."""
    from _props.plan import shifted
    ax, ay, dz = ALT_X, ALT_Y, ALT_DZ
    # the body round the cab: pan, floor, hood, cowl, fenders, fascia, trunk, quarters, wheels
    make_box("Altima_Pan", (ax, ay - 0.10, 0.21), (1.80, 5.00, 0.10), RUBBER)
    make_box("Altima_Cab_Floor", (ax, ay, 0.29), (1.80, 3.10, 0.06), DASH)
    make_box("Altima_Hood_Block", (ax, ay + 2.27, 0.575), (1.80, 1.34, 0.50), BEIGE)
    make_wedge("Altima_Hood_Slope", (ax, ay + 2.27, 0.89), (1.80, 1.34, 0.13), BEIGE, high_end="-Y")
    make_box("Altima_Cowl", (ax, ay + 1.575, 0.69), (1.86, 0.05, 0.74), BEIGE)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Altima_Fender_F_{nm}", (ax + sgn * 0.9125, ay + 2.27, 0.575), (0.025, 1.34, 0.50), BEIGE)
        make_box(f"Altima_Quarter_{nm}", (ax + sgn * 0.9125, ay - 2.05, 0.60), (0.025, 0.90, 0.56), BEIGE)
        make_box(f"Altima_Mirror_Arm_{nm}", (ax + sgn * 1.00, ay + 1.30, 1.12), (0.16, 0.04, 0.04), BEIGE_DK)
        make_box(f"Altima_Mirror_{nm}", (ax + sgn * 1.12, ay + 1.30, 1.12), (0.08, 0.14, 0.12), BEIGE)
    make_box("Altima_Fascia", (ax, ay + 2.965, 0.52), (1.84, 0.05, 0.40), BEIGE)
    make_box("Altima_Grille", (ax, ay + 2.995, 0.56), (1.00, 0.01, 0.20), (0.14, 0.14, 0.15, 1.0))
    make_box("Altima_Grille_Chrome", (ax, ay + 2.999, 0.67), (1.10, 0.004, 0.025), CHROME)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"Altima_Headlight_{nm}", (ax + sgn * 0.66, ay + 2.995, 0.72), (0.38, 0.01, 0.10), (0.88, 0.88, 0.84, 1.0))
        make_box(f"Altima_Taillight_{nm}", (ax + sgn * 0.70, ay - 2.505, 0.80), (0.30, 0.01, 0.10), (0.70, 0.12, 0.10, 1.0))
    make_box("Altima_Plate", (ax, ay + 2.995, 0.40), (0.30, 0.01, 0.15), (0.88, 0.86, 0.80, 1.0))
    make_box("Altima_Trunk_Block", (ax, ay - 2.05, 0.60), (1.80, 0.90, 0.56), BEIGE)
    make_box("Altima_Trunk_Deck", (ax, ay - 2.05, 0.90), (1.80, 0.90, 0.04), BEIGE_DK)
    make_box("Altima_Rear_Fascia", (ax, ay - 2.52, 0.50), (1.84, 0.04, 0.36), BEIGE)
    make_box("Altima_Badge", (ax, ay - 2.542, 0.70), (0.16, 0.004, 0.05), CHROME)
    for wi, (wx, wy) in enumerate(((-1.06, 2.20), (1.06, 2.20), (-1.06, -1.95), (1.06, -1.95))):
        make_cyl(f"Altima_Wheel_{wi}", (ax + wx, ay + wy, 0.32), 0.32, 0.22, RUBBER, axis="X", segments=14)
        make_cyl(f"Altima_Hubcap_{wi}", (ax + wx + (0.115 if wx > 0 else -0.115), ay + wy, 0.32), 0.19, 0.01, (0.66, 0.68, 0.70, 1.0), axis="X", segments=10)
    # the cab, run lower and in the Altima's colours; the spread on its console
    with shifted(globals(), ax, ay, prefix="Altima_", dz=dz, extra=("make_blob", "make_wedge"),
                 TRUCK_GREEN=BEIGE, TRUCK_GREEN_DK=BEIGE_DK, SEAT=(0.30, 0.30, 0.32, 1.0),
                 SEAT_DK=(0.24, 0.24, 0.26, 1.0), HEADLINER=(0.70, 0.68, 0.64, 1.0)):
        build_cab_shell()
        build_dash()
        build_seats()
        build_el_rancho()
        _sedan_map()
        make_tube("Cord_1", [(0.22, 1.07, 1.19), (0.22, 1.02, 1.05), (0.10, 0.96, 0.85), (0.02, 0.94, 0.80)], 0.004, (0.90, 0.90, 0.88, 1.0), segments=4)
        make_cyl("Socket_12V", (0.0, 0.925, 0.80), 0.014, 0.01, (0.12, 0.12, 0.13, 1.0), axis="Y", segments=8)
        # (pass 467) "a single pine-tree air freshener on the rearview mirror":
        # the string and the little green tree — the mirror hung bare
        pine = (0.18, 0.50, 0.26, 1.0)
        make_box("Rearview_Freshener_String", (0.03, 1.40, 1.515), (0.010, 0.010, 0.07), (0.86, 0.86, 0.82, 1.0))
        for k, (wz, ww) in enumerate(((1.468, 0.030), (1.440, 0.050), (1.412, 0.070))):
            make_box(f"Rearview_Freshener_Tier_{k}", (0.03, 1.40, wz), (ww, 0.010, 0.030), pine)
        make_box("Rearview_Freshener_Trunk", (0.03, 1.40, 1.388), (0.016, 0.010, 0.020), (0.30, 0.22, 0.14, 1.0))


def _sedan_map():
    """(pass 398) The folded map on the two sedans' dashes over the glove box
    (Altima_Map_Folded, Corolla_Map_Folded under plan.shifted). They were
    clones of the truck's ch14 map and went with it; no line contradicts
    them, and each has its own picture (vehicle_cab_altima_map,
    vehicle_cab_corolla_map). The truck's own map is in its glove box."""
    make_box("Map_Folded", (0.46, 1.10, 1.186), (0.22, 0.16, 0.012), (0.92, 0.90, 0.82, 1.0))
    make_box("Map_Folded_Crease", (0.46, 1.10, 1.193), (0.004, 0.16, 0.002), (0.60, 0.58, 0.52, 1.0))


def _sedan_body(pfx, ax, ay, col, col_dk):
    """The body round a sedan's cab — pan, floor, hood, cowl, fenders, fascia,
    trunk, quarters, wheels — named with prefix `pfx` (pass 598: split out of
    build_corolla_2026_10 so the Civic is the same car in another paint)."""
    make_box(pfx + "Pan", (ax, ay - 0.10, 0.21), (1.80, 5.00, 0.10), RUBBER)
    # (pass 386) 0.43 + COR_DZ: at 0.29 (the Altima's, which rides 2 cm higher)
    # the floor mats lay inside the floor and the seats 2 cm into it
    make_box(pfx + "Cab_Floor", (ax, ay, 0.27), (1.80, 3.10, 0.06), DASH)
    make_box(pfx + "Hood_Block", (ax, ay + 2.27, 0.575), (1.80, 1.34, 0.50), col)
    make_wedge(pfx + "Hood_Slope", (ax, ay + 2.27, 0.89), (1.80, 1.34, 0.13), col, high_end="-Y")
    make_box(pfx + "Cowl", (ax, ay + 1.575, 0.69), (1.86, 0.05, 0.74), col)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"{pfx}Fender_F_{nm}", (ax + sgn * 0.9125, ay + 2.27, 0.575), (0.025, 1.34, 0.50), col)
        make_box(f"{pfx}Quarter_{nm}", (ax + sgn * 0.9125, ay - 2.05, 0.60), (0.025, 0.90, 0.56), col)
        make_box(f"{pfx}Mirror_Arm_{nm}", (ax + sgn * 1.00, ay + 1.30, 1.12), (0.16, 0.04, 0.04), col_dk)
        make_box(f"{pfx}Mirror_{nm}", (ax + sgn * 1.12, ay + 1.30, 1.12), (0.08, 0.14, 0.12), col)
    make_box(pfx + "Fascia", (ax, ay + 2.965, 0.52), (1.84, 0.05, 0.40), col)
    make_box(pfx + "Grille", (ax, ay + 2.995, 0.56), (1.00, 0.01, 0.20), (0.14, 0.14, 0.15, 1.0))
    make_box(pfx + "Grille_Chrome", (ax, ay + 2.999, 0.67), (1.10, 0.004, 0.025), CHROME)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"{pfx}Headlight_{nm}", (ax + sgn * 0.66, ay + 2.995, 0.72), (0.38, 0.01, 0.10), (0.88, 0.88, 0.84, 1.0))
        make_box(f"{pfx}Taillight_{nm}", (ax + sgn * 0.70, ay - 2.505, 0.80), (0.30, 0.01, 0.10), (0.70, 0.12, 0.10, 1.0))
    make_box(pfx + "Plate", (ax, ay + 2.995, 0.40), (0.30, 0.01, 0.15), (0.88, 0.86, 0.80, 1.0))
    make_box(pfx + "Trunk_Block", (ax, ay - 2.05, 0.60), (1.80, 0.90, 0.56), col)
    make_box(pfx + "Trunk_Deck", (ax, ay - 2.05, 0.90), (1.80, 0.90, 0.04), col_dk)
    make_box(pfx + "Rear_Fascia", (ax, ay - 2.52, 0.50), (1.84, 0.04, 0.36), col)
    make_box(pfx + "Badge", (ax, ay - 2.542, 0.70), (0.16, 0.004, 0.05), CHROME)
    for wi, (wx, wy) in enumerate(((-1.06, 2.20), (1.06, 2.20), (-1.06, -1.95), (1.06, -1.95))):
        make_cyl(f"{pfx}Wheel_{wi}", (ax + wx, ay + wy, 0.32), 0.32, 0.22, RUBBER, axis="X", segments=14)
        make_cyl(f"{pfx}Hubcap_{wi}", (ax + wx + (0.115 if wx > 0 else -0.115), ay + wy, 0.32), 0.19, 0.01, (0.66, 0.68, 0.70, 1.0), axis="X", segments=10)


def build_corolla_2026_10():
    """SAM'S COROLLA (pass 78, 2026-10-11): "Sam, in her Corolla in the parking
    lot of the Kwik Stop" (ch7), "watching the Gas & Go through her
    windshield" (ch2), "She starts the Corolla. She drives home." — her car
    had been the pickup's cab. The Altima's pattern: the cab run through
    plan.shifted lower, in the Corolla's faded silver-blue, a sedan body round
    it; on the passenger seat her Kwik Stop apron and the paper bag of her
    break. Draft 2 targets: the Corolla's own dash (a 2009 Toyota's, not the
    truck's); the kwik_stop lot through the windshield; the second-row seat."""
    from _props.plan import shifted
    ax, ay, dz = COR_X, COR_Y, COR_DZ
    # the body round the cab: pan, floor, hood, cowl, fenders, fascia, trunk, quarters, wheels
    _sedan_body("Corolla_", ax, ay, COROLLA, COROLLA_DK)
    # the cab, run lower and in the Altima's colours; the spread on its console
    with shifted(globals(), ax, ay, prefix="Corolla_", dz=dz, extra=("make_blob", "make_wedge"),
                 TRUCK_GREEN=COROLLA, TRUCK_GREEN_DK=COROLLA_DK, SEAT=(0.30, 0.30, 0.32, 1.0),
                 SEAT_DK=(0.24, 0.24, 0.26, 1.0), HEADLINER=(0.70, 0.68, 0.64, 1.0)):
        build_cab_shell()
        build_dash()
        build_seats()
        _sedan_map()
        make_box("Apron", (0.45, 0.30, 0.62), (0.40, 0.44, 0.03), (0.62, 0.16, 0.14, 1.0))   # her Kwik Stop apron on the passenger seat
        make_box("Break_Bag", (0.50, 0.10, 0.72), (0.16, 0.12, 0.18), (0.72, 0.60, 0.42, 1.0))
        make_tube("Cord_1", [(0.22, 1.07, 1.19), (0.22, 1.02, 1.05), (0.10, 0.96, 0.85), (0.02, 0.94, 0.80)], 0.004, (0.90, 0.90, 0.88, 1.0), segments=4)
        make_cyl("Socket_12V", (0.0, 0.925, 0.80), 0.014, 0.01, (0.12, 0.12, 0.13, 1.0), axis="Y", segments=8)


CIVIC = (0.42, 0.46, 0.52, 1.0)          # (pass 599) the grey-blue Ben's Civic already is in his driveway (build_kowalski_backyard
CIVIC_DK = (0.32, 0.35, 0.40, 1.0)       # Driveway_Civic) and near it in the school lot; the text gives it no colour. Pass 598 had a dark blue.


@contextlib.contextmanager
def _tagged(g, suffix):
    """Inside the block every make_* in `g` gets `suffix` (a view tag) on its
    part name. Entered BEFORE shifted(), so a part is prefix + name + tag."""
    saved = {n: f for n, f in g.items() if n.startswith("make_") and callable(f)}

    def wrap(f):
        def w(name, *a, **k):
            return f(str(name) + suffix, *a, **k)
        return w
    for n, f in saved.items():
        g[n] = wrap(f)
    try:
        yield
    finally:
        g.update(saved)


def build_civic_2026_12():
    """THE CIVIC (pass 598). Three vol 6 drives are in a Civic and played in
    the pickup's cab (this set was "every truck in vol 6"):
    - ch14_substation_nine n38-54, Jesse to practice: "The map is in his glove
      compartment" ... n138 "into Jesse's car", n163 "He gets in the Civic."
    - ch19_chains n0-8, Ben home with the depth chart: "The two things, in the
      Civic, sit beside each other in his interior ... The Civic drives."
    - ch20_bridge n214-225, Jesse outside the Foxhole at ten-fifteen: "In the
      parking lot, in the Civic, with the door closed, he sits for a minute."
    (Both boys drive one in the text — Ben from ch13 on. Not resolved here.)
    It stands where Sam's Corolla does, its parts tagged vc_civic
    (vehicle_cab_civic, _civic_night; those presets strip Corolla_): the same
    sedan in another paint, nothing on the seats — his Telecaster and amp ride
    "in the trunk" (ch22_foxhole n11) — and no map on the dash."""
    from _props.plan import shifted
    ax, ay, dz = COR_X, COR_Y, COR_DZ
    g = globals()
    with _tagged(g, "__vc_civic"):
        _sedan_body("Civic_", ax, ay, CIVIC, CIVIC_DK)
        with shifted(g, ax, ay, prefix="Civic_", dz=dz, extra=("make_blob", "make_wedge"),
                     TRUCK_GREEN=CIVIC, TRUCK_GREEN_DK=CIVIC_DK, SEAT=(0.26, 0.26, 0.28, 1.0),
                     SEAT_DK=(0.20, 0.20, 0.22, 1.0), HEADLINER=(0.62, 0.60, 0.56, 1.0)):
            build_cab_shell()
            build_dash()
            build_seats()


JD_X, JD_Y, JD_DZ = -700.0, -700.0, -0.16     # (2026-10-29) Judgement Day, on its own Houston street, far from the turnout
# (round 4) moved from (-80, -80): the turnout's far tree band (x -60) ran through its shops and overpass
JD_RED = (0.40, 0.18, 0.16, 1.0)
JD_RED_DK = (0.30, 0.13, 0.12, 1.0)


@contextlib.contextmanager
def _skipping(g, prefixes, names=("make_box", "make_cyl", "make_lathe", "make_chamfer_box", "make_rot_box", "make_taper_cyl")):
    """Inside the block, the builder's own helpers skip any part whose name
    starts with one of `prefixes` — so a shared build (build_dash) can be run
    for a car that has its own instruments. Wraps whatever is bound now (the
    shifted() wrappers, or the audits' recorders), so the gates skip them too."""
    saved = {n: g[n] for n in names if n in g}

    def wrap(fn):
        def w(name, *a, **k):
            if str(name).startswith(tuple(prefixes)):
                return None
            return fn(name, *a, **k)
        return w
    for n, fn in saved.items():
        g[n] = wrap(fn)
    try:
        yield
    finally:
        g.update(saved)


def build_old_dash_2026_10():
    """(round 3) Faust's older sedan's dash, in cab-local coordinates (run
    inside the JD shifted() block): a long sweep speedometer in a hooded pod
    behind the wheel, a push-button radio in the middle of the dash face,
    two big knobs, the ashtray, a pair of slider levers for the heat."""
    make_box("Old_Speedo_Hood", (-0.46, 0.93, 1.09), (0.52, 0.10, 0.04), DASH)
    make_box("Old_Speedo_Face", (-0.46, 0.944, 0.99), (0.46, 0.006, 0.08), (0.86, 0.82, 0.70, 1.0))
    for k in range(9):
        make_box(f"Old_Speedo_Tick_{k}", (-0.66 + k * 0.05, 0.940, 1.015), (0.004, 0.002, 0.02), (0.14, 0.14, 0.14, 1.0))
    make_box("Old_Speedo_Needle", (-0.50, 0.939, 0.99), (0.18, 0.002, 0.008), (0.86, 0.18, 0.12, 1.0))
    make_box("Old_Radio_Face", (0.0, 0.944, 0.90), (0.30, 0.006, 0.08), (0.20, 0.20, 0.22, 1.0))
    make_box("Old_Radio_Dial_Window", (0.0, 0.940, 0.915), (0.16, 0.002, 0.025), (0.92, 0.80, 0.54, 1.0))
    for k in range(5):
        make_box(f"Old_Radio_Button_{k}", (-0.08 + k * 0.04, 0.936, 0.88), (0.025, 0.012, 0.016), CHROME)
    for s in (-1, 1):
        make_cyl(f"Old_Radio_Knob_{s:+d}", (s * 0.12, 0.932, 0.90), 0.022, 0.02, CHROME, axis="Y", segments=10)
    make_box("Old_Ashtray", (0.0, 0.944, 0.79), (0.18, 0.006, 0.05), CHROME)
    for k in range(2):
        make_box(f"Old_Heat_Slider_{k}", (0.24 + k * 0.08, 0.944, 0.80), (0.012, 0.006, 0.05), (0.80, 0.80, 0.82, 1.0))


def _drop_parts(prefixes):
    """Remove built parts whose names start with any of `prefixes` (a shared
    builder brought them along). No-op without Blender."""
    try:
        import bpy as _bpy
    except ImportError:
        return
    for o in list(getattr(getattr(_bpy, "data", None), "objects", []) or []):
        try:
            nm = o.name
        except Exception:
            continue
        if isinstance(nm, str) and nm.startswith(tuple(prefixes)):
            _bpy.data.objects.remove(o, do_unlink=True)



def _frame_shirt(name, x, y, z_top):
    """(2026-11-02) The fourth shirt, tied by its sleeves to a rearview (vol1
    ch9): "a border of painted wood grain, knots and rings, and inside it
    nothing at all, just white cotton"; "It hangs there like fuzzy dice."
    The white torso hanging flat across the car (facing along it), the
    sleeves gathered up to the knot, the wood-grain border round the front
    and the back."""
    white, grain, knot_c = (0.92, 0.91, 0.88, 1.0), (0.52, 0.36, 0.20, 1.0), (0.84, 0.82, 0.78, 1.0)
    make_blob(f"{name}_Knot", (x, y, z_top), 0.035, knot_c, noise=0.2, seed=11, squash=0.9)
    for s in (-1, 1):
        make_rot_box(f"{name}_Sleeve_{'L' if s > 0 else 'R'}", (x + s * 0.07, y, z_top - 0.05), (0.15, 0.012, 0.06), white, pitch=s * 0.75)
    tz = z_top - 0.08 - 0.17
    make_box(f"{name}_Torso", (x, y, tz), (0.30, 0.012, 0.34), white)
    for f in (-1, 1):
        fy = y + f * 0.0075
        make_box(f"{name}_Grain_Top_{f:+d}", (x, fy, tz + 0.150), (0.30, 0.003, 0.035), grain)
        make_box(f"{name}_Grain_Bottom_{f:+d}", (x, fy, tz - 0.150), (0.30, 0.003, 0.035), grain)
        for s in (-1, 1):
            make_box(f"{name}_Grain_Side_{s:+d}_{f:+d}", (x + s * 0.1325, fy, tz), (0.035, 0.003, 0.34), grain)

def _raise_jd_roof(rise):
    """(2026-12-21, draft 8) Faust's sedan shares the pickup's cab shell, whose
    roof sits too low over a sedan's bench for two grown boys: lift the JD
    copy's roof, headliner and everything hung from it by `rise`, and stretch
    the pillars and the glass up to meet it. The pickup itself is untouched."""
    import bpy
    up = ("JD_Cab_Roof", "JD_Cab_Headliner", "JD_Cab_Windshield_Header", "JD_Dome_Light",
          "JD_Rearview_Stalk", "JD_Rearview_Mirror", "JD_Sun_Visor_", "JD_Rearview_Shirt")
    stretch = ("JD_Cab_Pillar_", "JD_Cab_Glass_", "JD_Cab_Windshield", "JD_Cab_Rear_Glass")
    # (2026-12-21) real Blender only: under the geometry audits' stubs bpy is a
    # stand-in and `o.location.z += rise` raised, stopping the whole builder
    # (the audits record the cab before the raise)
    if not isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple):
        return
    for o in bpy.data.objects:
        n = o.name
        if n.startswith("JD_Cab_Windshield_Header"):
            o.location.z += rise
        elif any(n.startswith(p) for p in up):
            o.location.z += rise
        elif any(n.startswith(p) for p in stretch) and o.type == 'MESH':
            zs = [v.co.z for v in o.data.vertices]
            lo, hi = min(zs), max(zs)
            if hi - lo < 1e-4:
                continue
            for v in o.data.vertices:
                v.co.z = lo + (v.co.z - lo) * (hi - lo + rise) / (hi - lo)


def build_judgement_day_2026_10():
    """JUDGEMENT DAY (2026-10-29, vol 1 ch 6): Faust's car — club_street's
    "beat-up maroon sedan" with its primer patch — and the three of them in
    it: "The boys sit in near silence for a moment."; "The street slides past
    the windshield, ordinary and bright."; "Judgement Day speeds off." Vol 1
    is 2010s Houston, weird. It played in Ben's green pickup on a West Texas
    turnout. The Corolla's pattern (the cab run lower, in the car's
    colours, a sedan body round it), parked at (-80, -80) on a bright Houston
    street of its own: live oaks, power lines, low strip shops, a painted
    wall, an overpass ahead. Draft 2: the bench-seat dash of an older car;
    the shirt on the rearview as hero art; the street in motion."""
    from _props.plan import shifted
    ax, ay, dz = JD_X, JD_Y, JD_DZ
    make_box("JD_Pan", (ax, ay - 0.10, 0.21), (1.80, 5.00, 0.10), RUBBER)
    make_box("JD_Cab_Floor", (ax, ay, 0.27), (1.80, 3.10, 0.06), DASH)   # (pass 386) 0.43 + JD_DZ, as the Corolla's
    make_box("JD_Hood_Block", (ax, ay + 2.27, 0.575), (1.80, 1.34, 0.50), JD_RED)
    make_wedge("JD_Hood_Slope", (ax, ay + 2.27, 0.89), (1.80, 1.34, 0.13), JD_RED, high_end="-Y")
    make_box("JD_Hood_Primer_Patch", (ax + 0.40, ay + 2.40, 0.965), (0.60, 0.50, 0.006), (0.56, 0.56, 0.54, 1.0))
    make_box("JD_Cowl", (ax, ay + 1.575, 0.69), (1.86, 0.05, 0.74), JD_RED)
    for sgn, nm in ((1, "R"), (-1, "L")):
        make_box(f"JD_Fender_F_{nm}", (ax + sgn * 0.9125, ay + 2.27, 0.575), (0.025, 1.34, 0.50), JD_RED)
        make_box(f"JD_Quarter_{nm}", (ax + sgn * 0.9125, ay - 2.05, 0.60), (0.025, 0.90, 0.56), JD_RED)
        make_box(f"JD_Mirror_Arm_{nm}", (ax + sgn * 1.00, ay + 1.30, 1.12), (0.16, 0.04, 0.04), JD_RED_DK)
        make_box(f"JD_Mirror_{nm}", (ax + sgn * 1.12, ay + 1.30, 1.12), (0.08, 0.14, 0.12), JD_RED)
    make_box("JD_Fascia", (ax, ay + 2.965, 0.52), (1.84, 0.05, 0.40), JD_RED)
    make_box("JD_Grille", (ax, ay + 2.995, 0.56), (1.00, 0.01, 0.20), (0.14, 0.14, 0.15, 1.0))
    make_box("JD_Trunk_Block", (ax, ay - 2.05, 0.60), (1.80, 0.90, 0.56), JD_RED)
    make_box("JD_Rear_Fascia", (ax, ay - 2.52, 0.50), (1.84, 0.04, 0.36), JD_RED)
    for wi, (wx, wy) in enumerate(((-1.06, 2.20), (1.06, 2.20), (-1.06, -1.95), (1.06, -1.95))):
        make_cyl(f"JD_Wheel_{wi}", (ax + wx, ay + wy, 0.32), 0.32, 0.22, RUBBER, axis="X", segments=14)
    with shifted(globals(), ax, ay, prefix="JD_", dz=dz, extra=("make_blob", "make_wedge"),
                 TRUCK_GREEN=JD_RED, TRUCK_GREEN_DK=JD_RED_DK, SEAT=(0.36, 0.30, 0.26, 1.0),
                 SEAT_DK=(0.28, 0.24, 0.20, 1.0), HEADLINER=(0.66, 0.62, 0.56, 1.0)):
        build_cab_shell()
        # (round 3) the truck's modern instrument cluster, vents, radio head,
        # climate knobs and phone are not built in this car (_skipping), and
        # the older dash's own go in after
        with _skipping(globals(), ("Gauge_", "Radio_", "Dash_Vent_", "Climate_Knob_", "Hazard_Button", "Phone", "Map_Folded")):
            build_dash()
        build_old_dash_2026_10()
        # (round 2) an older sedan's FRONT BENCH, not the truck's buckets and
        # console; the column shifter; the rear bench as the truck's
        # (2026-12-21, draft 8) the bench sits a sedan's height off the floor: its
        # cushion was 47 cm over the pan and its back 13 cm higher, which left
        # 0.79 m to the headliner and no room for two grown boys; now 34 cm
        make_chamfer_box("Front_Bench_Base", (0.0, 0.15, 0.61), (1.70, 0.55, 0.30), SEAT, chamfer=0.05)
        make_chamfer_box("Front_Bench_Back", (0.0, -0.18, 1.025), (1.70, 0.12, 0.55), SEAT, chamfer=0.04)
        make_box("Front_Bench_Bolster", (0.0, 0.15, 0.775), (1.70, 0.55, 0.05), SEAT_DK)
        for k in range(5):
            make_box(f"Front_Bench_Seam_{k}", (-0.68 + k * 0.34, 0.15, 0.802), (0.01, 0.52, 0.004), (0.22, 0.18, 0.15, 1.0))
        make_rot_box("Column_Shifter", (-0.30, 0.86, 1.00), (0.24, 0.015, 0.015), CHROME, yaw=0.3, roll=0.0)
        make_chamfer_box("Rear_Bench_Base", (0.0, -0.90, 0.66), (1.70, 0.50, 0.40), SEAT, chamfer=0.05)
        make_chamfer_box("Rear_Bench_Back", (0.0, -1.21, 1.21), (1.70, 0.12, 0.70), SEAT, chamfer=0.04)
        make_box("Rear_Bench_Bolster", (0.0, -0.90, 0.885), (1.70, 0.50, 0.05), SEAT_DK)
        make_box("Cat_Hair_Seat", (0.45, 0.20, 0.802), (0.34, 0.30, 0.004), (0.78, 0.74, 0.66, 1.0))   # the cat's (2026-12-21: on the cushion, it lay inside the bench)
        _frame_shirt("Rearview_Shirt", 0.0, 1.40, 1.50)   # knotted on the mirror itself, the frame shirt hanging
        make_box("Dash_Fast_Food_Bag", (-0.35, 1.05, 0.98), (0.20, 0.14, 0.10), (0.84, 0.70, 0.42, 1.0))
    # (2026-10-30) the truck's own things are not Faust's: Ben's map on the
    # dash (vol 6 ch14) and the phone in its cradle came along with
    # build_dash. Drop them from this car.
    _drop_parts(("JD_Map_Folded", "JD_Phone"))
    _raise_jd_roof(0.10)
    # "The boys sit in near silence for a moment." Faust at the wheel, the
    # third boy beside him on the bench; the narrator is the camera, in back
    from _props.figures import make_seated_figure
    # (2026-12-21, fit: z0 was 0.30 + dz, but JD_Cab_Floor is laid unshifted,
    # its top at 0.30, so the shoes sat 0.16 under it and the thighs 0.15 in
    # the bench base. Feet now on the floor (z0 0.30). Draft 8: the bench is
    # lowered (cushion top 0.64) and the roof raised 10 cm, so the two are their
    # full 1.80 and 1.76 m again, seated 4 cm into the cushion (seat_h 0.30))
    make_seated_figure("JD_Faust", ax - 0.42, ay + 0.12, heading=0.0, seat_h=0.30, h=1.80, z0=0.30,
                       coat=(0.16, 0.16, 0.18, 1.0), pants=(0.20, 0.22, 0.30, 1.0), hair=(0.10, 0.08, 0.06, 1.0), arms="table")
    make_seated_figure("JD_Front_Passenger", ax + 0.45, ay + 0.12, heading=0.05, seat_h=0.30, h=1.76, z0=0.30,
                       coat=(0.56, 0.20, 0.18, 1.0), pants=(0.30, 0.32, 0.40, 1.0), hair=(0.40, 0.28, 0.16, 1.0), arms="lap")
    # the shirt knotted on the rearview, hanging (the draft-1 knot was all of it)
    _frame_shirt("JD_Rearview_Shirt", ax + 0.0, ay + 1.40, 1.50 + dz + 0.10)   # (2026-12-21) with the mirror, on the raised roof
    # the street: asphalt, the yellow line, sidewalks, live oaks, power poles, low shops, a painted wall, the overpass
    make_box("JD_Street", (ax, ay + 40.0, 0.0), (14.0, 140.0, 0.04), (0.26, 0.26, 0.27, 1.0))
    for k in range(20):
        make_box(f"JD_Street_Dash_{k}", (ax - 1.9, ay - 20.0 + k * 6.0, 0.025), (0.12, 3.0, 0.01), (0.92, 0.80, 0.24, 1.0))
    for s_ in (-1, 1):
        make_box(f"JD_Sidewalk_{s_:+d}", (ax + s_ * 8.6, ay + 40.0, 0.06), (3.2, 140.0, 0.12), (0.72, 0.70, 0.66, 1.0))
        for k in range(12):
            oy = ay - 10.0 + k * 10.0
            make_cyl(f"JD_Oak_{s_:+d}_{k}_Trunk", (ax + s_ * 9.4, oy, 1.6), 0.24, 3.2, (0.32, 0.26, 0.20, 1.0), segments=8)
            make_blob(f"JD_Oak_{s_:+d}_{k}_Crown", (ax + s_ * 8.6, oy, 4.6), 3.2, (0.24, 0.36, 0.18, 1.0), noise=0.3, seed=k * 3 + (s_ > 0), squash=0.6)
            if k % 2 == 0:
                make_cyl(f"JD_Pole_{s_:+d}_{k}", (ax + s_ * 7.2, oy + 4.0, 4.5), 0.12, 9.0, (0.42, 0.34, 0.26, 1.0), segments=8)
                make_box(f"JD_Pole_{s_:+d}_{k}_Arm", (ax + s_ * 7.2, oy + 4.0, 8.6), (1.6, 0.08, 0.08), (0.42, 0.34, 0.26, 1.0))
        make_box(f"JD_Wire_{s_:+d}", (ax + s_ * 7.2, ay + 40.0, 8.3), (0.02, 140.0, 0.02), (0.10, 0.10, 0.10, 1.0))
    shop_cols = ((0.90, 0.80, 0.56, 1.0), (0.70, 0.84, 0.86, 1.0), (0.92, 0.66, 0.50, 1.0), (0.84, 0.84, 0.80, 1.0))
    for k in range(8):
        for s_ in (-1, 1):
            sy = ay - 6.0 + k * 14.0
            make_box(f"JD_Shop_{s_:+d}_{k}", (ax + s_ * 16.0, sy, 2.4), (9.0, 12.0, 4.8), shop_cols[(k + (s_ > 0)) % 4])
            make_box(f"JD_Shop_{s_:+d}_{k}_Sign", (ax + s_ * 11.45, sy, 4.0), (0.10, 8.0, 1.0),
                     ((0.86, 0.20, 0.18, 1.0), (0.16, 0.36, 0.70, 1.0), (0.96, 0.80, 0.20, 1.0))[k % 3])
            make_box(f"JD_Shop_{s_:+d}_{k}_Glass", (ax + s_ * 11.47, sy, 1.4), (0.04, 8.0, 2.2), (0.30, 0.36, 0.40, 1.0))
    # the painted wall: Houston's murals, weird and bright
    for k, col in enumerate(((0.96, 0.40, 0.30, 1.0), (0.30, 0.70, 0.86, 1.0), (0.96, 0.86, 0.30, 1.0), (0.60, 0.36, 0.80, 1.0))):
        make_box(f"JD_Mural_Band_{k}", (ax + 11.44, ay + 22.0 + k * 2.2, 2.4), (0.02, 2.2, 4.4), col)
    make_box("JD_Overpass_Deck", (ax, ay + 90.0, 8.0), (60.0, 12.0, 1.2), (0.70, 0.68, 0.64, 1.0))
    for s_ in (-1, 1):
        make_box(f"JD_Overpass_Pier_{s_:+d}", (ax + s_ * 10.0, ay + 90.0, 3.7), (1.6, 3.0, 7.4), (0.66, 0.64, 0.60, 1.0))
    make_box("JD_Ground", (ax, ay + 40.0, -0.06), (400.0, 400.0, 0.04), (0.42, 0.48, 0.32, 1.0))   # (round 4) on its own now, past Ground_Far


def build_miller_truck_2026_12():
    """(pass 613) VOL 6 CH8, MILLER'S TRUCK AT DAWN: "She is in the passenger
    seat with a thermos of coffee her mother had made at five and a denim
    jacket on her lap that the AC is, despite it being May, running cold
    enough for her to need" (n10) — the seat was bare. The thermos stands in
    the console's cupholder the whole ride (vc_miller); the jacket lies folded
    on the seat's front edge until "She unfolds the jacket. She puts it on"
    (n26: vehicle_cab_miller_worn)."""
    VM, VJ = "__vc_miller", "__vehicle_cab_miller"
    steel, steel_dk = (0.30, 0.42, 0.40, 1.0), (0.18, 0.24, 0.24, 1.0)
    make_cyl("Miller_Thermos" + VM, (0.0, 0.42, 0.76 + 0.13), 0.040, 0.26, steel, segments=14)
    make_cyl("Miller_Thermos_Cap" + VM, (0.0, 0.42, 0.76 + 0.275), 0.036, 0.03, steel_dk, segments=14)
    make_cyl("Miller_Thermos_Band" + VM, (0.0, 0.42, 0.76 + 0.20), 0.041, 0.012, steel_dk, segments=14)
    denim, denim_dk, brass = (0.26, 0.36, 0.52, 1.0), (0.18, 0.26, 0.40, 1.0), (0.62, 0.52, 0.30, 1.0)
    jx, jy, jz = 0.46, 0.30, 0.93
    make_chamfer_box("Denim_Jacket" + VJ, (jx, jy, jz + 0.03), (0.38, 0.24, 0.06), denim, chamfer=0.02)
    make_box("Denim_Jacket_Collar" + VJ, (jx, jy - 0.10, jz + 0.064), (0.30, 0.05, 0.012), denim_dk)
    make_box("Denim_Jacket_Seam" + VJ, (jx, jy + 0.02, jz + 0.0605), (0.36, 0.006, 0.002), (0.72, 0.56, 0.30, 1.0))
    for k, bx in enumerate((-0.08, 0.0, 0.08)):
        make_cyl(f"Denim_Jacket_Button_{k}" + VJ, (jx + bx, jy + 0.07, jz + 0.0615), 0.008, 0.003, brass, segments=6)


# ════════════════════════════════════════════════════════════════
# SAM'S COROLLA AT NIGHT, THE REAL ONE (draft 9, 2026-12-24)
# ════════════════════════════════════════════════════════════════
# For the painted sets (tools/splat/plans/v6_corolla.json). Everything here is
# tagged SAM: it is in vehicle_cab_corolla_night and in no other view. The
# car's own frame: x right, y toward the nose, z up from the ground, the
# origin between the front seats (world: + SAM_AT). The street's frame is the
# set's own. True sizes: an old Corolla's cabin (shoulders 1.42 m, cushion to
# headliner 0.95 m) made about 5 % roomier; the wheelbase 2.60 m, 4.53 m long.
SAM = "__vehicle_cab_corolla_night"
SAM_AT = (COR_X, COR_Y, 0.0)


def _kit(c):
    """a colour of the shared kit on this part's scale (see _Shape.done)"""
    return tuple(((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) ** (1 / 1.5)) for v in c[:3]) + (1.0,)


SAM_PAINT, SAM_PAINT_DK = _kit(COROLLA), _kit(COROLLA_DK)
S_TOP, S_ASH, S_LT = (0.17, 0.17, 0.18, 1.0), (0.40, 0.39, 0.37, 1.0), (0.54, 0.52, 0.49, 1.0)    # dash top, lower trim, pillar trim
S_CLOTH, S_SIDE, S_SEAM = (0.36, 0.38, 0.43, 1.0), (0.25, 0.26, 0.29, 1.0), (0.14, 0.14, 0.16, 1.0)   # seat middle, its sides, its seams
S_CARPET, S_LINER, S_RUB, S_IRON = (0.15, 0.15, 0.16, 1.0), (0.66, 0.64, 0.59, 1.0), (0.075, 0.075, 0.085, 1.0), (0.44, 0.45, 0.47, 1.0)
S_PANE = (0.34, 0.40, 0.44, 0.10)
KWIK_RED, NEX_BLUE = _kit((0.78, 0.18, 0.16)), _kit((0.16, 0.32, 0.56))        # as the two stores' own sets have them
LAMP_WARM, LAMP_COOL = (1.0, 0.80, 0.46, 1.0), (0.96, 0.98, 0.94, 1.0)


def _blender():
    """True in Blender itself; the geometry audits run the builder on stand-ins, which cannot hold hand-made meshes"""
    import bpy
    return isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple)


def _sh(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def _tab(tab, t):
    """the value at t of a table of (t, value), straight between its rows"""
    if t <= tab[0][0]: return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if t <= b: return va + (vb - va) * (t - a) / (b - a)
    return tab[-1][1]


def _bump(t):
    """1 in the middle, 0 from |t| = 1 on, round at both ends"""
    t = min(1.0, abs(t)); return (1.0 - t * t) ** 2


def _flat(t, edge=0.25):
    """1 across the middle, falling to 0 at |t| = 1 within the last `edge`"""
    k = max(0.0, min(1.0, (1.0 - abs(t)) / edge)); return k * k * (3.0 - 2.0 * k)


class _Shape:
    """One mesh of many CLOSED pieces, each face with its own paint. frame() sets where the next pieces go."""
    def __init__(self, name, at=(0.0, 0.0, 0.0)):
        self.name, self.at, self.v, self.f, self.c, self.T = name, at, [], [], [], None

    def frame(self, o=None, ex=(1, 0, 0), ey=(0, 1, 0), ez=(0, 0, 1)):
        self.T = None if o is None else (o, ex, ey, ez); return self

    def yaw(self, o, a):
        c, s = math.cos(a), math.sin(a); return self.frame(o, (c, s, 0), (-s, c, 0))

    def add(self, pts, faces, col):
        n = len(self.v)
        if self.T:
            o, ex, ey, ez = self.T; pts = [tuple(o[k] + p[0] * ex[k] + p[1] * ey[k] + p[2] * ez[k] for k in range(3)) for p in pts]
        self.v += [tuple(p) for p in pts]; self.f += [[n + i for i in q] for q in faces]; self.c += list(col) if isinstance(col, list) else [col] * len(faces)

    def box(self, x0, x1, y0, y1, z0, z1, col, cut=0.0):
        if cut <= 0.0:
            self.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                     [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], col); return
        c = min(cut, .45 * min(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))
        def ring(z, i): return [(x0 + i + c, y0 + i, z), (x1 - i - c, y0 + i, z), (x1 - i, y0 + i + c, z), (x1 - i, y1 - i - c, z), (x1 - i - c, y1 - i, z), (x0 + i + c, y1 - i, z), (x0 + i, y1 - i - c, z), (x0 + i, y0 + i + c, z)]
        self.loft([ring(z0, c * .7), ring(z0 + c, 0), ring(z1 - c, 0), ring(z1, c * .7)], col)

    def loft(self, rings, col, closed=False):
        """a skin over rings of the same number of points; col is a paint or col(ring, side)"""
        n, m = len(rings[0]), len(rings); F, C = [], []; get = col if callable(col) else (lambda i, j: col)
        for i in range(m if closed else m - 1):
            a, b = i * n, ((i + 1) % m) * n
            for j in range(n): F.append([a + j, a + (j + 1) % n, b + (j + 1) % n, b + j]); C.append(get(i, j))
        if not closed: F += [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]; C += [get(0, 0), get(m - 2, 0)]
        self.add([p for r in rings for p in r], F, C)

    def shell(self, A, B, ca, cb, ce, keep=None):
        """a sheet with thickness: A[i][j] its one face, B[i][j] its other; cells where keep(i, j) is false are openings"""
        m, n = len(A), len(A[0]); keep = keep or (lambda i, j: True); K = lambda i, j: 0 <= i < m - 1 and 0 <= j < n - 1 and keep(i, j)
        get = lambda c, i, j: c(i, j) if callable(c) else c; F, C = [], []; o = m * n
        for i in range(m - 1):
            for j in range(n - 1):
                if not K(i, j): continue
                q = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]; F += [q, [o + k for k in q[::-1]]]; C += [get(ca, i, j), get(cb, i, j)]
                for (a, b), nb in zip(((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])), ((i - 1, j), (i, j + 1), (i + 1, j), (i, j - 1))):
                    if not K(*nb): F.append([b, a, o + a, o + b]); C.append(get(ce, i, j))
        used = sorted({k for q in F for k in q}); at = {k: i for i, k in enumerate(used)}; P = [p for r in A for p in r] + [p for r in B for p in r]
        self.add([P[k] for k in used], [[at[k] for k in q] for q in F], C)

    def relief(self, A, B, ca, ce):
        """a modelled face A[i][j] with a plain, hidden back (the edge of B, closed by one face)"""
        m, n = len(A), len(A[0]); F, C = [], []; edge = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]
        for i in range(m - 1):
            for j in range(n - 1): F.append([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]); C.append(ca(i, j))
        o, k = m * n, len(edge)
        for q in range(k): (i, j), (i2, j2) = edge[q], edge[(q + 1) % k]; F.append([i2 * n + j2, i * n + j, o + q, o + (q + 1) % k]); C.append(ce)
        F.append([o + q for q in range(k)][::-1]); C.append(ce); self.add([p for r in A for p in r] + [B[i][j] for i, j in edge], F, C)

    def tube(self, path, r, col, n=8, closed=False, wide=None):
        """a line with thickness; wide: its second radius (a strap), lying across `up`"""
        m = len(path); R = []
        for i, p in enumerate(path):
            a, b = (path[(i - 1) % m], path[(i + 1) % m]) if closed else (path[max(i - 1, 0)], path[min(i + 1, m - 1)])
            t = [b[k] - a[k] for k in range(3)]; L = math.sqrt(sum(k * k for k in t)) or 1.0; t = [k / L for k in t]; up = (0, 0, 1) if abs(t[2]) < .92 else (0, 1, 0)
            u = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]; L = math.sqrt(sum(k * k for k in u)); u = [k / L for k in u]; w = [u[1] * t[2] - u[2] * t[1], u[2] * t[0] - u[0] * t[2], u[0] * t[1] - u[1] * t[0]]
            rr = r[i] if isinstance(r, (list, tuple)) else r; R.append([tuple(p[k] + u[k] * math.cos(math.tau * j / n) * (wide or rr) + w[k] * math.sin(math.tau * j / n) * rr for k in range(3)) for j in range(n)])
        self.loft(R, col, closed)

    def turned(self, c, axis, prof, col, n=14):
        """a turned piece: prof = [(radius, height along the axis), ...]; closed at both ends; col a paint or col(ring, side)"""
        L = math.sqrt(sum(k * k for k in axis)); a = [k / L for k in axis]; up = (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0)
        u = [a[1] * up[2] - a[2] * up[1], a[2] * up[0] - a[0] * up[2], a[0] * up[1] - a[1] * up[0]]; L = math.sqrt(sum(k * k for k in u)); u = [k / L for k in u]; w = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0]]
        self.loft([[tuple(c[k] + a[k] * h + max(r, .0004) * (u[k] * math.cos(math.tau * j / n) + w[k] * math.sin(math.tau * j / n)) for k in range(3)) for j in range(n)] for r, h in prof], col)

    def pad(self, c, size, col, e=0.35, axes=None, m=None, n=None):
        """a box with round edges and corners (e: 0.1 crisp .. 1 a ball), turned by `axes` (its three directions)"""
        big = max(size); m0, n0 = (4, 8) if big < .045 else (4, 10) if big < .10 else (5, 12) if big < .20 else (7, 16); m, n = min(m or m0, m0 + 2), min(n or n0, n0 + 4)
        ex, ey, ez = axes or ((1, 0, 0), (0, 1, 0), (0, 0, 1)); hx, hy, hz = (k / 2.0 for k in size); p = lambda q: math.copysign(abs(q) ** e, q); R = []
        for i in range(m + 1):
            v = -math.pi / 2 + math.pi * min(max(i, .02), m - .02) / m; ring = []
            for j in range(n):
                u = math.tau * (j + .5) / n; x, y, z = hx * p(math.cos(v)) * p(math.cos(u)), hy * p(math.cos(v)) * p(math.sin(u)), hz * p(math.sin(v)); ring.append(tuple(c[k] + x * ex[k] + y * ey[k] + z * ez[k] for k in range(3)))
            R.append(ring)
        self.loft(R, col)

    def plank(self, pts, d, col):
        """a flat piece over corner points, d = the way it is thick (a vector)"""
        n = len(pts); self.loft([list(pts), [tuple(p[k] + d[k] for k in range(3)) for p in pts]], col)

    def done(self, tag=SAM, smooth=36.0):
        from _props.geometry import _finalize_mesh
        if not self.v: return None
        o = _finalize_mesh(self.name + tag, [tuple(p[k] + self.at[k] for k in range(3)) for p in self.v], self.f, (0.5, 0.5, 0.5, 1.0))
        if o is None or not _blender(): return None
        layer = o.data.color_attributes.get("Col")                                    # .color is linear light; the paints here are c ** 1.5 of it (a night's scale)
        for p, c in zip(o.data.polygons, self.c):
            q = tuple(k ** 1.5 for k in c[:3]) + (c[3],)
            for li in p.loop_indices: layer.data[li].color = q
        if smooth:
            o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(smooth))
        return o


def _gather(name, build, tag=SAM):
    """run build() (shared kit parts) and join what it made into one mesh, its glass into a second"""
    import bpy
    from _props.geometry import turn_closed_meshes_outward
    was = set(bpy.data.objects); build(); new = [o for o in bpy.data.objects if o not in was and o.type == 'MESH']; turn_closed_meshes_outward(new, quiet=True)
    clear = lambda o: o.data.color_attributes and len(o.data.color_attributes[0].data) and o.data.color_attributes[0].data[0].color[3] < .98
    for nm, part in ((name, [o for o in new if not clear(o)]), (name + "_Glass", [o for o in new if clear(o)])):
        if not part: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in part: o.select_set(True)
        bpy.context.view_layer.objects.active = part[0]
        if len(part) > 1: bpy.ops.object.join()
        part[0].name = nm + tag
    bpy.ops.object.select_all(action='DESELECT')


# ── the car: how wide it is at a height, outside and inside, and how it narrows to both ends ──
_XO = [(0.16, .78), (0.24, .82), (0.34, .855), (0.60, .882), (0.80, .886), (0.95, .866), (1.37, .716), (1.44, .684), (1.50, .64)]
_XI = [(0.16, .735), (0.30, .742), (0.60, .768), (0.80, .772), (0.95, .776), (1.37, .655), (1.44, .625), (1.50, .58)]


def _narrow(y): return 1.0 - .035 * max(0.0, (y - .15) / .95) ** 2 - .085 * max(0.0, (-.60 - y) / 1.2) ** 2
def _xo(y, z): return _tab(_XO, z) * _narrow(y)
def _xi(y, z): return _tab(_XI, z) * _narrow(y)
def _glass_foot(x): return 1.20 - .22 * (x / .80) ** 2                          # where the windshield stands on the cowl


def _col_y(c, z):
    """the side's upright lines lean: c = (at the sill, at the belt, at the roof)"""
    return c[0] + (c[1] - c[0]) * (z - .20) / .75 if z <= .95 else c[1] + (c[2] - c[1]) * (z - .95) / .42


def _between(a, b, n): return [tuple(p + (q - p) * k / n for p, q in zip(a, b)) for k in range(n)]


_A0, _A1, _B0, _B1, _C0, _C1 = (1.12, 1.06, .41), (.88, .86, .30), (-.25, -.25, -.28), (-.37, -.37, -.385), (-1.15, -1.15, -1.00), (-1.80, -1.76, -1.27)
_COLS = _between(_A0, _A1, 2) + _between(_A1, _B0, 5) + [_B0] + _between(_B1, _C0, 4) + _between(_C0, _C1, 3) + [_C1]
_WIN = set(range(2, 7)) | set(range(8, 12))                                       # the cells with glass in them
_ROWS = [.20, .30, .45, .62, .78, .89, .95, 1.09, 1.23, 1.37, 1.435]


def _car_sides():
    for s, nm in ((-1, "L"), (1, "R")):
        m = _Shape(f"SamCar_Side_{nm}", SAM_AT); O = [[(s * _xo(_col_y(c, z), z), _col_y(c, z), z) for c in _COLS] for z in _ROWS]; I = [[(s * _xi(_col_y(c, z), z), _col_y(c, z), z) for c in _COLS] for z in _ROWS]
        m.shell(O, I, lambda i, j: SAM_PAINT if i else SAM_PAINT_DK, lambda i, j: S_LT if i > 5 else S_ASH, S_RUB, lambda i, j: not (6 <= i <= 8 and j in _WIN))
        # rubber round each window, the divider of the rear door's small fixed pane, the door edges outside
        for a, b in ((_A1, _B0), (_B1, _C0)):
            P = []
            for (c, z, dy, dz) in ((a, .955, -1, 1), (a, 1.365, -1, -1), (b, 1.365, 1, -1), (b, .955, 1, 1)):
                q = [(_col_y(c, z + .05 * dz), z + .05 * dz), (_col_y(c, z + .012 * dz) + .012 * dy, z + .012 * dz), (_col_y(c, z) + .05 * dy, z)]; P += q if dz * dy > 0 else q[::-1]      # along the leaning posts
            m.tube([(s * (_xi(y, z) + .012), y, z) for y, z in P], .0125, S_RUB, 6, closed=True)
        d0, d1 = (-.98, -.98, -.90), (-1.01, -1.01, -.93); m.shell(*[[[(s * (_xo(_col_y(c, z), z) - q), _col_y(c, z), z) for c in (d0, d1)] for z in (.93, 1.09, 1.23, 1.385)] for q in (.018, .046)], S_RUB, S_RUB, S_RUB)
        for y0 in (.90, -.31, -1.19): m.shell(*[[[(s * (_xo(y, z) + q), y, z) for y in (y0, y0 + .012)] for z in (.27, .45, .62, .78, .89, .945)] for q in (.0015, -.02)], S_RUB, S_RUB, S_RUB)
        for y0 in (.02, -1.08):                                                   # the handles outside
            m.pad((s * (_xo(y0, .80) + .012), y0, .80), (.04, .20, .035), SAM_PAINT_DK, .5)
        m.done()
        for nm2, a, b in (("F", _A1, _B0), ("R", _B1, _C0)):                          # the panes, set in the doors
            g = _Shape(f"SamCar_Glass_{nm2}{nm}", SAM_AT); a2, b2 = tuple(k + .02 for k in a), tuple(k - .02 for k in b); cs = _between(a2, b2, 4) + [b2]
            g.shell(*[[[(s * (_xo(_col_y(c, z), z) - q), _col_y(c, z), z) for c in cs] for z in (.93, 1.09, 1.23, 1.39)] for q in (.029, .035)], S_PANE, S_PANE, S_PANE); g.done()
    m = _Shape("SamCar_Mirrors", SAM_AT)                                                # the door mirrors
    for s in (-1, 1):
        m.pad((s * .985, .90, 1.035), (.21, .13, .145), SAM_PAINT, .5, axes=((1, s * .18, 0), (-s * .18, 1, 0), (0, 0, 1))); m.pad((s * .885, .905, .975), (.12, .09, .05), S_RUB, .5)
        m.shell(*[[[(s * (.985 + u * .085), .834 + q + abs(u) * .004 + u * .015, 1.035 + w * .055) for u in (-1, -.8, 0, .8, 1)] for w in (-1, 0, 1)] for q in (.0, .03)], (.42, .48, .56, 1.0), S_RUB, S_RUB)
    m.done()


def _roof_z(u, y, inner):
    d = (y + .22) / .665 if y > -.22 else (-.22 - y) / 1.02; z = 1.560 - .075 * d * d; drop = (.108 - .055 * d * d) * abs(u) ** 3.0; return z - drop - ((.050 - .008 * abs(u)) if inner else 0.0)


def _car_roof():
    us = [-1, -.93, -.82, -.62, -.36, 0, .36, .62, .82, .93, 1]; ts = [0, .05, .18, .36, .54, .72, .87, .96, 1]
    P = [[(u * .700 * _narrow(y), y, _roof_z(u, y, k)) for u in us for y in [(.445 - .10 * u * u) + (-1.685 + .16 * u * u) * t]] for k in (0,) for t in ts]
    Q = [[(u * .700 * _narrow(y), y, _roof_z(u, y, 1)) for u in us for y in [(.445 - .10 * u * u) + (-1.685 + .16 * u * u) * t]] for t in ts]
    m = _Shape("SamCar_Roof", SAM_AT); m.shell(P, Q, SAM_PAINT, lambda i, j: _sh(S_LINER, .93 if j in (0, 9) or i in (0, 7) else 1.0), S_LINER)
    # the seam where the headliner's front piece is stitched, the trim along both rails
    for t in (.10, .90): m.tube([(u * .640, (.445 - .10 * u * u) + (-1.685 + .16 * u * u) * t, _roof_z(u * .92, (.445 - .10 * u * u) + (-1.685 + .16 * u * u) * t, 1) + .004) for u in (-1, -.8, -.5, -.2, .2, .5, .8, 1)], .010, _sh(S_LINER, .80), 6)
    for s in (-1, 1): m.tube([(s * (_xi(y, 1.40) - .004), y, 1.402) for y in (.33, .10, -.15, -.45, -.75, -1.0, -1.2)], .016, _sh(S_LT, .92), 8)
    m.done()
    f = _Shape("SamCar_Roof_Fittings", SAM_AT)
    z = _roof_z(0, -.30, 1); f.pad((0, -.30, z - .008), (.19, .13, .034), (.72, .70, .66, 1.0), .35); f.pad((0, -.30, z - .024), (.13, .085, .018), (1.0, .95, .80, 1.0), .4); f.box(-.082, -.066, -.32, -.28, z - .034, z - .018, S_ASH, .004)
    for s in (-1, 1):
        c = (s * .345, .275, _roof_z(.45, .275, 1) - .024); r = .16; ax = ((1, 0, 0), (0, math.cos(r), -math.sin(r)), (0, math.sin(r), math.cos(r)))
        f.pad(c, (.40, .165, .026), _sh(S_LINER, .95), .16, ax, 6, 20); f.tube([(s * .16, .345, c[2] - .006), (s * .36, .352, c[2] - .008), (s * .545, .338, c[2] - .004)], .011, S_ASH, 6); f.pad((s * .555, .34, c[2] + .004), (.05, .035, .035), S_ASH, .5)
        f.box(s * .345 - .05, s * .345 + .05, .19, .206, c[2] + .004, c[2] + .022, _sh(S_LINER, .7), .004)
        for y0 in ((.02, -.72) if s > 0 else (-.72,)):                               # the grab handles over the doors
            x = s * (_xi(y0, 1.385) - .035); f.tube([(x + s * .045, y0 + .105, 1.408), (x, y0 + .085, 1.383), (x - s * .004, y0, 1.374), (x, y0 - .085, 1.383), (x + s * .045, y0 - .105, 1.408)], .012, S_LT, 8)
            for d in (-.10, .10): f.pad((x + s * .042, y0 + d, 1.405), (.035, .05, .03), S_LT, .5)
    # the mirror on its stalk, from the glass
    f.pad((0, .375, 1.425), (.05, .06, .035), S_RUB, .5); f.tube([(0, .372, 1.415), (0, .335, 1.392), (0, .315, 1.375)], .011, S_RUB, 8); r = .10; ax = ((1, 0, 0), (0, math.cos(r), math.sin(r)), (0, -math.sin(r), math.cos(r)))
    f.pad((0, .300, 1.364), (.255, .045, .070), S_RUB, .45, ax, 8, 20); f.pad((0, .280, 1.362), (.232, .014, .054), (.40, .46, .54, 1.0), .40, ax, 6, 20); f.pad((0, .283, 1.325), (.03, .022, .018), S_ASH, .5)
    f.done()


def _cowl_y(x): return 1.275 - .215 * (max(0.0, abs(x) - .5) / .3) ** 2                # the cowl's front edge, drawn in at both ends where the wings rise


def _car_screens():
    us = [-1, -.8, -.55, -.28, 0, .28, .55, .8, 1]; vs = [-.02, .15, .35, .55, .75, .9, 1.0]
    def pt(u, v, q): a = (u * .80, 1.20 - .22 * u * u, .940); b = (u * .672, .425 - .09 * u * u, 1.462 - .040 * u * u); return (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v + q * .5, a[2] + (b[2] - a[2]) * v + q)
    g = _Shape("SamCar_Glass_Windshield", SAM_AT); g.shell([[pt(u, v, .006) for u in us] for v in vs], [[pt(u, v, 0) for u in us] for v in vs], S_PANE, S_PANE, S_PANE); g.done()
    m = _Shape("SamCar_Screen_Trim", SAM_AT)                                             # the black border baked on the glass, the wipers, the cowl
    for v0, v1 in ((-.02, .055), (.945, 1.0)): m.shell([[pt(u, v, -.0015) for u in us] for v in (v0, v1)], [[pt(u, v, -.012) for u in us] for v in (v0, v1)], S_RUB, S_RUB, S_RUB)
    for s in (-1, 1): m.shell([[pt(s * u, v, -.0015) for u in (.90, .985)] for v in vs], [[pt(s * u, v, -.012) for u in (.90, .985)] for v in vs], S_RUB, S_RUB, S_RUB)
    xs = [-.80, -.6, -.4, -.2, 0, .2, .4, .6, .80]
    m.loft([[(x, _glass_foot(x) - .03, .62), (x, _glass_foot(x) - .03, .925), (x, _glass_foot(x) + .012, .948), (x, _glass_foot(x) + .05, .952), (x, _cowl_y(x), .938), (x, _cowl_y(x), .62)] for x in xs], lambda i, j: _sh(S_RUB, 1.0 + .5 * (i % 2)))
    for k in range(9): m.box(-.68 + k * .17 - .055, -.68 + k * .17 + .055, 1.235, 1.247, .938, .953, _sh(S_RUB, 2.2))
    for x0, x1 in ((-.60, -.02), (.02, .62)):
        P = [(x0 + (x1 - x0) * k / 5.0, 0, 0) for k in range(6)]; P = [(x, _glass_foot(x) - .028 + .006 * k, .980 + .004 * k) for k, (x, _, _) in enumerate(P)]; m.tube(P, .010, S_RUB, 6); m.tube([(x1 + .02, 1.235, .955), ((x0 + x1) / 2 + .06, _glass_foot((x0 + x1) / 2) + .035, .985), P[2]], .011, _sh(S_RUB, 1.6), 6); m.turned((x1 + .02, 1.235, .945), (0, 0, 1), [(.022, 0), (.022, .02), (.012, .03)], S_RUB, 10)
    m.done()
    def rt(u, v, q): a = (u * .715, -1.80 + .13 * u * u, 1.030); b = (u * .610, -1.225 + .055 * u * u, 1.460 - .036 * u * u); return (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v - q * .6, a[2] + (b[2] - a[2]) * v + q)
    g = _Shape("SamCar_Glass_Back", SAM_AT); g.shell([[rt(u, v, .006) for u in us] for v in vs], [[rt(u, v, 0) for u in us] for v in vs], S_PANE, S_PANE, S_PANE); g.done()
    m = _Shape("SamCar_Back_Trim", SAM_AT)
    for v0, v1 in ((-.02, .09), (.93, 1.0)): m.shell([[rt(u, v, -.0015) for u in us] for v in (v0, v1)], [[rt(u, v, -.012) for u in us] for v in (v0, v1)], S_RUB, S_RUB, S_RUB)
    # the parcel shelf: carpet over board, two speakers under their grilles, the third brake light, the anchor covers
    m.shell([[(u * (.752 - .035 * t), -1.262 - .56 * t + .125 * u * u * t, 1.050 + .008 * _flat(u, .3)) for u in us] for t in (0, .06, .5, 1)], [[(u * (.752 - .035 * t), -1.262 - .56 * t + .125 * u * u * t, 1.005) for u in us] for t in (0, .06, .5, 1)], lambda i, j: S_ASH if i else _sh(S_ASH, .8), S_RUB, _sh(S_ASH, .8))
    for s in (-1, 1):
        m.pad((s * .44, -1.50, 1.058), (.26, .17, .030), _sh(S_RUB, 1.9), .55, None, 6, 20)
        for k in range(5): m.box(s * .44 - .085, s * .44 + .085, -1.555 + k * .026, -1.543 + k * .026, 1.066, 1.077, S_RUB)
        m.pad((s * .20, -1.36, 1.060), (.06, .045, .016), _sh(S_ASH, .75), .4)
    m.pad((0, -1.66, 1.085), (.24, .10, .075), S_RUB, .3); m.box(-.10, .10, -1.7145, -1.700, 1.068, 1.102, (.50, .07, .06, 1.0), .004); m.done()


def _car_floor():
    m = _Shape("SamCar_Carpet", SAM_AT); xs = [-.80, -.66, -.45, -.25, -.16, -.12, -.06, 0, .06, .12, .16, .25, .45, .66, .80]
    path = [(-1.36, .285, 0), (-.56, .285, 0), (0, .285, 0), (.50, .285, 0), (.78, .287, 0), (.86, .325, .5), (.96, .45, .8), (1.03, .60, 1), (1.055, .78, 1), (1.06, .93, 1)]
    hump = lambda x: _bump(x / .19)
    A = [[(x, y - .10 * hump(x) * k, z + .11 * hump(x) * (1 - k)) for x in xs] for y, z, k in path]; B = [[(x, y + .05 * k, z - .06 * (1 - .6 * k)) for x in xs] for y, z, k in path]
    m.shell(A, B, lambda i, j: _sh(S_CARPET, 1.12 if (i + j) % 2 else 1.0), S_RUB, S_RUB)
    for s in (-1, 1):                                                               # the door sills' plates, the dead pedal, the pads on the toe board
        for y0, y1 in ((-.22, .80), (-1.05, -.42)): m.box(min(s * .70, s * .775), max(s * .70, s * .775), y0, y1, .284, .318, S_ASH, .008)
    m.done()
    r = _Shape("SamCar_Mats", SAM_AT); mat = (.115, .115, .125, 1.0)                              # rubber mats with their ribs and a raised lip
    for s in (-1, 1):
        for y0, y1, w in ((.28, .80, .21), (-.52, -.20, .22)):
            r.box(s * .40 - w, s * .40 + w, y0, y1, .284, .297, mat, .004)
            for k in range(7): x = s * .40 - w + .05 + k * (2 * w - .10) / 6; r.box(x - .010, x + .010, y0 + .05, y1 - .05, .296, .3035, _sh(mat, 1.55))
            for a, b, c, d in ((-w, w, y0, y0 + .018), (-w, w, y1 - .018, y1), (-w, -w + .018, y0, y1), (w - .018, w, y0, y1)): r.box(s * .40 + a, s * .40 + b, c + (.0007 if a != -w or b != w else 0), d - (.0007 if a != -w or b != w else 0), .290, .307, _sh(mat, 1.25))
    r.pad((-.43, .62, .302), (.13, .17, .012), (.22, .21, .20, 1.0), .6)                           # where her heel has worn it
    r.done()
    p = _Shape("SamCar_Pedals", SAM_AT)
    for x, w, h, y, z, long in ((-.285, .055, .13, .800, .400, .20), (-.405, .105, .062, .775, .455, .22)):      # gas, brake
        a = .55; ax = ((1, 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))); p.pad((x, y, z), (w, .022, h), S_RUB, .25, ax)
        for k in range(4): q = (k - 1.5) * h / 5; p.box(x - w * .38, x + w * .38, y - .019 - q * math.sin(a), y - .008 - q * math.sin(a), z + q - .004, z + q + .004, _sh(S_RUB, 2.4))
        p.tube([(x, y + .01, z), (x, y + .055, z + .08), (x, y + .13, z + long), (x, .985, z + long + .10)], .011, S_IRON, 8)
    a = .75; p.pad((-.60, .845, .375), (.085, .03, .19), _sh(S_RUB, 1.4), .2, ((1, 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a)))); p.done()


def _dash_line(x):
    """the dash cut across at x: a loop of (y, z), from under the glass, over the top, down the face, to the firewall"""
    b, c, e = _flat((x + .37) / .215, .22), _flat(x / .165, .22), abs(x / .76) ** 5; yb = _glass_foot(x) + .005; f = .640 + .05 * e - .020 * c; low = .545 - .03 * c
    d = lambda full, dip: full + (dip - full) * b
    return [(yb, .880), (yb, .945), ((yb + .80) / 2 + .02, .957), (.800, d(.962, .905)), (f + .085, d(.960, .868)), (f + .028, d(.950, .858)), (f + .002, d(.926, .845)), (f + .004, d(.885, .825)), (f + .022, .790), (f + .030, .700), (f + .052, .620), (f + .090, low), (f + .150, low - .025), (.985, low - .015), (1.075, .600)]


def _car_dash():
    m = _Shape("SamCar_Dash", SAM_AT); xs = [-.775, -.72, -.66, -.60, -.575, -.55, -.50, -.44, -.37, -.30, -.24, -.19, -.165, -.14, -.10, 0, .10, .14, .165, .20, .28, .38, .48, .58, .66, .72, .775]
    m.loft([[(x, y, z) for y, z in _dash_line(x)] for x in xs], lambda i, j: S_TOP if j < 7 else (_sh(S_TOP, 1.35) if j < 8 else S_ASH))
    # the hood over the gauges
    R = []
    for y, k in ((.86, .30), (.80, .72), (.72, .95), (.64, 1.0), (.588, .97)):
        R.append([(-.37 + .212 * math.cos(a), y, .875 + .155 * k * math.sin(a) ** .8 + (.0 if 0 < a < math.pi else -.03)) for a in [math.pi * q / 12 for q in range(13)]] + [(-.37 + .190 * math.cos(a), y, .862 + .150 * k * max(0, math.sin(a)) ** .8 - .012) for a in [math.pi * q / 12 for q in range(12, -1, -1)]])
    m.loft(R, S_TOP)
    m.box(-.575, -.165, .735, .775, .840, 1.000, S_RUB)                                                # behind the gauges
    m.pad((.42, .865, .963), (.40, .16, .012), _sh(S_TOP, 1.12), .2, None, 6, 20)                         # the air bag's lid
    m.shell([[(u * .62, _glass_foot(u * .62) - .075 - .03 * t, .9535) for u in (-1, -.6, -.2, .2, .6, 1)] for t in (0, 1)], [[(u * .62, _glass_foot(u * .62) - .075 - .03 * t, .930) for u in (-1, -.6, -.2, .2, .6, 1)] for t in (0, 1)], S_RUB, S_RUB, S_RUB)   # the defroster's slot
    # the face of the glove box: its lid a little proud, a groove round it, its latch
    face = lambda x, z, q: (x, _tab([(.52, .735), (.545, .732), (.62, .692), (.70, .670), (.79, .662), (.825, .645), (.885, .644)], z) + .05 * abs(x / .76) ** 5 - q, z)
    X = [.205, .22, .30, .38, .46, .54, .62, .645, .66]; Z = [.572, .585, .66, .74, .772, .785]; n = lambda i, j: .003 if i in (0, len(Z) - 1) or j in (0, len(X) - 1) else .016
    m.shell([[face(x, z, n(i, j)) for j, x in enumerate(X)] for i, z in enumerate(Z)], [[face(x, z, -.02) for x in X] for z in Z], lambda i, j: S_RUB if i in (0, 4) or j in (0, 7) else _sh(S_ASH, 1.06), S_RUB, S_RUB)
    m.pad(face(.43, .752, .026), (.085, .022, .030), S_TOP, .35); m.pad(face(.43, .752, .034), (.026, .014, .014), S_IRON, .5)
    # the round vents at the doors, and in the middle the two square ones with their slats
    for x in (-.655, .655):
        c = face(x, .868, .002); m.turned(c, (0, -1, .10), [(.050, -.02), (.052, .006), (.044, .014), (.040, .004), (.012, .003), (.010, .010), (0, .011)], lambda i, j: S_RUB if i > 2 else _sh(S_TOP, 1.6), 18)
        for k in (-1, 0, 1): m.box(x - .038, x + .038, c[1] - .013, c[1] - .003, c[2] + k * .021 - .0045, c[2] + k * .021 + .0045, _sh(S_TOP, 1.5))
    # the knee panel's screws and hood release, a coin tray by the driver's left knee
    m.pad(face(-.62, .70, .010), (.11, .03, .045), S_RUB, .3); m.pad(face(-.655, .605, .012), (.05, .035, .030), S_TOP, .4)
    for x in (-.54, -.20): m.turned(face(x, .60, .001), (0, -1, 0), [(.009, -.01), (.009, .004), (0, .005)], S_RUB, 8)
    m.done()
    g = _Shape("SamCar_Gauges", SAM_AT); dial, mark = (.115, .12, .135, 1.0), (.80, .80, .74, 1.0)                    # the gauges, unlit: the car stands with its engine off
    t = .20; ez = (0, math.sin(t), math.cos(t)); g.frame((-.37, .728, .930), (1, 0, 0), (0, math.cos(t), -math.sin(t)), ez); g.pad((0, .004, 0), (.385, .03, .140), S_RUB, .25, None, 6, 20)
    for x, r, needle in ((0, .061, -2.3), (-.120, .047, -2.3), (.115, .044, -.8)):
        g.turned((x, -.010, 0), (0, -1, 0), [(r + .006, -.004), (r + .006, .005), (r, .006), (r, .002), (0, .0015)], lambda i, j: _sh(S_IRON, .8) if i < 2 else dial, 22)
        for k in range(9): a = -2.36 + k * 4.72 / 8; q = .82 * r; g.frame((-.37, .728, .930), (1, 0, 0), (0, math.cos(t), -math.sin(t)), ez); g.plank([(x + math.sin(a) * q + math.cos(a) * w, -.0145, math.cos(a) * q - math.sin(a) * w) for w in (-.0022, .0022)] + [(x + math.sin(a) * .98 * r + math.cos(a) * w, -.0145, math.cos(a) * .98 * r - math.sin(a) * w) for w in (.0022, -.0022)], (0, .003, 0), mark)
        g.plank([(x + math.cos(needle) * .003, -.017, -math.sin(needle) * .003), (x - math.cos(needle) * .003, -.017, math.sin(needle) * .003), (x + math.sin(needle) * .72 * r, -.017, math.cos(needle) * .72 * r)], (0, .004, 0), (.86, .28, .12, 1.0)); g.turned((x, -.012, 0), (0, -1, 0), [(.008, 0), (.007, .009), (0, .010)], S_RUB, 10)
    g.done()
    # the middle: clock and hazard, two vents, the radio, the heater's three knobs, the cubby with the 12 V socket
    c = _Shape("SamCar_Radio_Heater", SAM_AT); a0, a1 = (0, .616, .925), (0, .676, .545); L = math.dist(a0, a1); dn = tuple((q - p) / L for p, q in zip(a0, a1)); out = (0, -abs(dn[2]), -dn[1] * 1.0); out = (0, dn[2], -dn[1])
    c.frame(a0, (1, 0, 0), dn, out)                                                                 # x across, y down the face, z toward us
    c.loft([[(x * k, y, z) for x, y in ((-.128, .012), (.128, .012), (.134, .05), (.128, .345), (.118, .372), (-.118, .372), (-.128, .345), (-.134, .05))] for k, z in ((1.05, -.035), (1.03, .004), (1, .010), (.97, .011))], _sh(S_TOP, 1.35))
    for s in (-1, 1):
        x = s * .068; c.pad((x, .068, .010), (.112, .066, .016), S_RUB, .22)
        for k in range(4): c.box(x - .049, x + .049, .046 + k * .0145 - .0035, .046 + k * .0145 + .0035, .012, .023, _sh(S_TOP, 1.9))
        c.box(x - .006, x + .006, .044, .092, .013, .025, _sh(S_TOP, 1.6))
    c.pad((-.052, .022, .012), (.082, .020, .010), S_RUB, .3); c.box(-.084, -.020, .0165, .0275, .0155, .0195, (.30, .62, .56, 1.0)); c.pad((.042, .022, .014), (.030, .022, .014), (.70, .16, .11, 1.0), .35)
    c.pad((0, .155, .010), (.215, .096, .020), (.10, .10, .11, 1.0), .16); c.box(-.052, .078, .124, .148, .018, .0225, (.92, .62, .22, 1.0)); c.box(-.052, .052, .155, .161, .018, .022, S_RUB)
    for k in range(6): c.pad((-.045 + k * .024, .184, .021), (.019, .013, .010), _sh(S_IRON, .7), .3)
    for x, y in ((-.084, .150), (.094, .176)): c.turned((x, y, .016), (0, 0, 1), [(.016, 0), (.015, .016), (.011, .019), (0, .019)], _sh(S_IRON, .9), 14)
    for x in (-.080, 0, .080): c.turned((x, .250, .008), (0, 0, 1), [(.030, 0), (.030, .004), (.022, .005), (.020, .022), (.017, .024), (0, .024)], lambda i, j: S_RUB if i < 1 else _sh(S_TOP, 1.9), 18); c.box(x - .0035, x + .0035, .231, .246, .030, .035, (.82, .82, .78, 1.0))
    c.pad((0, .328, .006), (.195, .068, .016), S_RUB, .25); c.turned((.058, .330, .010), (0, 0, 1), [(.016, 0), (.016, .010), (.011, .010), (.011, .003), (0, .003)], S_IRON, 14); c.box(-.085, .025, .352, .360, .006, .022, _sh(S_TOP, 1.5)); c.done()
    # her phone in its holder on the dash
    p = _Shape("SamCar_Phone", SAM_AT); r = .25; q = .32; ax = ((math.cos(q), -math.sin(q), 0), (math.sin(q) * math.cos(r), math.cos(q) * math.cos(r), -math.sin(r)), (math.sin(q) * math.sin(r), math.cos(q) * math.sin(r), math.cos(r)))
    o = (.185, .700, 1.050); p.pad((.185, .725, .966), (.075, .070, .020), S_RUB, .5); p.tube([(.185, .728, .970), (.186, .735, 1.000), (.186, .722, 1.035)], .014, S_RUB, 8)
    p.frame(o, *ax); p.pad((0, .012, 0), (.092, .022, .080), S_RUB, .3); p.box(-.046, .046, -.012, .014, -.083, -.068, S_RUB, .004); p.pad((0, 0, 0), (.077, .013, .155), (.10, .10, .115, 1.0), .16, None, 6, 20); p.box(-.0345, .0345, -.0085, -.004, -.071, .071, (.62, .74, .86, 1.0))
    for z, w, sd, col in ((.050, .036, -1, (.88, .90, .92, 1.0)), (.026, .044, 1, (.24, .46, .80, 1.0)), (.000, .030, -1, (.88, .90, .92, 1.0)), (-.022, .040, 1, (.24, .46, .80, 1.0))): x = sd * (.031 - w / 2); p.box(x - w / 2, x + w / 2, -.0100, -.0080, z - .008, z + .008, col)
    p.done()


def _car_wheel():
    m = _Shape("SamCar_Wheel", SAM_AT); W, a = (-.37, .430, .900), .42; ey, ez, black = (0, math.sin(a), math.cos(a)), (0, -math.cos(a), math.sin(a)), (.13, .13, .14, 1.0)
    # its own plane: x right, y up along the wheel, z toward her
    m.frame(W, (1, 0, 0), ey, ez); R = .186
    m.tube([(R * math.sin(t), R * math.cos(t), 0) for t in [math.tau * k / 36 for k in range(32)]], .0165, lambda i, j: _sh(black, 1.18) if i % 8 in (4,) else black, 8, closed=True)
    m.pad((0, -.006, -.004), (.170, .150, .066), _sh(black, 1.2), .55, None, 10, 22); m.pad((0, .006, .031), (.050, .034, .010), S_IRON, .6)
    for t in (-1, 1): m.loft([[(t * x, .012 - d * h, z + k * th) for d, k in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for x, h, z, th in ((.06, .034, -.006, .012), (.11, .022, -.010, .011), (.15, .020, -.006, .011), (.182, .026, 0, .012))], _sh(black, 1.1)); m.pad((t * .108, .012, .004), (.034, .026, .014), _sh(S_IRON, .6), .4)
    m.loft([[(x * h, y, z + k * .011) for x, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, h, z in ((-.05, .034, -.008), (-.10, .024, -.010), (-.15, .022, -.006), (-.182, .028, 0))], _sh(black, 1.1)); m.frame()
    d = (0, math.cos(a), -math.sin(a)); P = lambda s, x=0.0, h=0.0: (W[0] + x + 0, W[1] + d[1] * s + ey[1] * h, W[2] + d[2] * s + ey[2] * h)
    m.loft([[P(s, w * math.cos(t), h * math.sin(t)) for t in [math.tau * k / 14 for k in range(14)]] for s, w, h in ((.030, .040, .038), (.055, .062, .056), (.13, .064, .058), (.25, .066, .060), (.33, .062, .056))], _sh(S_TOP, 1.25))
    for t, up in ((-1, .02), (1, .03)): m.tube([P(.085, t * .05, .012), P(.080, t * .10, .018 + up * .4), P(.070, t * .160, .022 + up)], [.0095, .009, .011], S_RUB, 8); m.pad(P(.070, t * .170, .023 + up), (.034, .022, .022), S_RUB, .6)
    # the key in its lock, on the right of the column, with its ring and a tag
    k = P(.100, .066, -.030); m.turned(k, (1, 0, 0), [(.017, -.02), (.017, .006), (0, .006)], S_IRON, 12); m.pad((k[0] + .022, k[1], k[2]), (.036, .010, .024), S_RUB, .4); m.tube([(k[0] + .034 + .013 * math.sin(t), k[1], k[2] - .020 + .013 * math.cos(t)) for t in [math.tau * q / 10 for q in range(10)]], .0035, S_IRON, 5, closed=True); m.pad((k[0] + .036, k[1], k[2] - .056), (.030, .014, .050), KWIK_RED, .3)
    m.done()


def _car_console():
    m = _Shape("SamCar_Console", SAM_AT); st = [(.700, .118, .575), (.600, .112, .535), (.500, .104, .500), (.400, .100, .488), (.250, .098, .478), (.060, .098, .474), (-.080, .098, .474), (-.115, .098, .474), (-.420, .098, .470), (-.445, .092, .440)]
    prof = lambda w, z: [(-w * 1.04, .290), (-w * 1.02, z - .10), (-w, z - .022), (-w + .014, z), (-w * .4, z + .002), (w * .4, z + .002), (w - .014, z), (w, z - .022), (w * 1.02, z - .10), (w * 1.04, .290)]
    m.loft([[(x, y, zz) for x, zz in prof(w, z)] for y, w, z in st], lambda i, j: S_ASH if j in (0, 1, 7, 8, 9) else _sh(S_TOP, 1.35))
    # the shifter in its gate, the cup holders with a rim and a depth, the hand brake, the armrest box
    m.pad((0, .395, .492), (.118, .210, .022), S_RUB, .25); m.box(-.012, .012, .315, .475, .498, .5065, _sh(S_RUB, 1.9)); m.box(.030, .040, .33, .46, .499, .5055, (.62, .62, .58, 1.0))
    m.turned((0, .385, .496), (0, -.10, 1), [(.030, 0), (.026, .020), (.016, .030), (.011, .040), (.011, .118), (.014, .122), (.025, .134), (.029, .160), (.026, .184), (.014, .196), (0, .197)], lambda i, j: S_RUB if i < 3 else (S_IRON if i < 5 else _sh(S_RUB, 1.7)), 16)
    for y in (.215, .118):
        m.turned((-.040, y, .474), (0, 0, 1), [(.047, -.004), (.047, .014), (.042, .017), (.037, .016), (.034, .0045), (0, .004)], lambda i, j: _sh(S_TOP, 1.8) if i < 3 else S_RUB, 18)
    m.loft([[(.058 + x * w, y, z + h * q) for x, q in ((-1, -1), (1, -1), (1.1, 0), (1, 1), (-1, 1), (-1.1, 0))] for y, z, w, h in ((-.095, .478, .018, .014), (.02, .495, .017, .015), (.10, .520, .016, .016), (.20, .548, .016, .017), (.215, .550, .010, .010))], S_RUB); m.turned((.058, .213, .551), (0, 1, .18), [(.009, -.01), (.009, .012), (0, .014)], S_IRON, 10)
    m.pad((0, -.275, .524), (.188, .335, .120), _sh(S_TOP, 1.25), .18, None, 8, 20); m.pad((0, -.272, .594), (.194, .340, .052), S_SIDE, .28, None, 8, 24); m.box(-.030, .030, -.106, -.096, .556, .574, S_RUB, .003); m.pad((0, -.447, .400), (.13, .03, .08), S_RUB, .3); m.done()


def _seat_ring(hw, z0, zt, bol, n_in=.0):
    """a cushion cut across: a loop of (x, z), its two side bolsters standing up by `bol`"""
    top = [(-1, -.055), (-.985, -.020), (-.94, .010 + bol * .55), (-.84, .010 + bol), (-.72, .006 + bol * .55), (-.58, .000), (-.30, .004), (0, .006), (.30, .004), (.58, .000), (.72, .006 + bol * .55), (.84, .010 + bol), (.94, .010 + bol * .55), (.985, -.020), (1, -.055)]
    return [(k * hw, zt + d) for k, d in top] + [(.97 * hw, z0 + .02), (.90 * hw, z0), (-.90 * hw, z0), (-.97 * hw, z0 + .02)]


def _cloth(i, j, light=1.0):
    if j in (4, 9): return S_SEAM
    return _sh(S_CLOTH, light * (1.06 if i % 2 else .94)) if 5 <= j <= 8 else _sh(S_SIDE, light)


def _car_front_seats():
    for s, nm in ((-1, "Driver"), (1, "Passenger")):
        x0 = s * .372; m = _Shape(f"SamCar_Seat_{nm}", SAM_AT)
        st = [(-.175, .215, .400, .540, .020), (-.150, .238, .375, .560, .032), (-.05, .250, .362, .562, .042), (.08, .252, .360, .566, .044), (.20, .252, .362, .574, .040), (.31, .250, .368, .582, .030), (.385, .246, .385, .580, .018), (.425, .238, .410, .562, .008), (.445, .222, .440, .530, .000)]
        m.loft([[(x0 + x, y, z) for x, z in _seat_ring(w, z0, zt, b)] for y, w, z0, zt, b in st], _cloth)
        # the back, leaning: from the hinge up; its front has the same bolsters, its rear a hard shell with a map pocket
        r = .33; B = (-.150, .470); up, fw = (-math.sin(r), math.cos(r)), (math.cos(r), math.sin(r)); at = lambda k, d: (B[0] + up[0] * k + fw[0] * d, B[1] + up[1] * k + fw[1] * d)
        bk = [(-.035, .205, .075, .018), (.00, .232, .098, .030), (.10, .246, .108, .046), (.22, .250, .108, .052), (.34, .248, .104, .046), (.45, .240, .098, .032), (.545, .222, .090, .016), (.605, .195, .078, .004), (.640, .150, .060, .000)]
        def ring(k, hw, t, b):
            front = [(-1, -.045), (-.985, -.012), (-.94, .010 + b * .55), (-.84, .010 + b), (-.72, .006 + b * .55), (-.58, 0), (-.30, .004), (0, .006), (.30, .004), (.58, 0), (.72, .006 + b * .55), (.84, .010 + b), (.94, .010 + b * .55), (.985, -.012), (1, -.045)]
            pts = [(x0 + q * hw, *at(k, .050 + d)) for q, d in front] + [(x0 + q * hw, *at(k, .050 - t + d)) for q, d in ((.985, .012), (.90, -.004), (-.90, -.004), (-.985, .012))]; return pts
        m.loft([ring(*q) for q in bk], lambda i, j: _cloth(i, j) if j < 14 else (_sh(S_TOP, 1.5) if j == 16 else S_SIDE))
        # the pocket on its back, the head rest on two posts, the shields, the slides, the levers
        P = lambda u, k, d: (x0 + u * .205, *at(k, .050 - .106 - d)); us = [-1, -.9, -.45, 0, .45, .9, 1]; ks = [.10, .115, .20, .29, .345, .36]
        m.shell([[P(u, k, .004 + .026 * _flat(u, .25) * _tab([(.10, .4), (.13, 1), (.36, .75)], k)) for u in us] for k in ks], [[P(u, k, -.02) for u in us] for k in ks], lambda i, j: _sh(S_SIDE, .82 if i == 4 else 1.12), S_SIDE, _sh(S_SIDE, .7))
        ax = ((1, 0, 0), (0, fw[0], fw[1]), (0, up[0], up[1]))
        for k in (-1, 1): m.tube([(x0 + k * .062, *at(.60, .010)), (x0 + k * .062, *at(.70, .012))], .0085, S_IRON, 8); m.turned((x0 + k * .062, *at(.632, .010)), (0, *up), [(.016, -.01), (.016, .010), (.010, .012)], S_RUB, 10)
        m.pad((x0, *at(.760, .022)), (.246, .094, .152), S_SIDE, .42, ax, 10, 22); m.pad((x0, *at(.762, .058)), (.168, .038, .100), _sh(S_CLOTH, .96), .45, ax, 8, 18)
        for t in (-1, 1): m.box(x0 + t * .190 - .022, x0 + t * .190 + .022, -.245, .40, .284, .325, S_IRON, .006); m.box(x0 + t * .190 - .015, x0 + t * .190 + .015, -.17, .36, .32, .375, S_RUB); m.pad((x0 + t * .190, .40, .305), (.06, .05, .05), S_RUB, .4)
        o = x0 + s * .254; m.pad((o, .06, .415), (.030, .44, .105), _sh(S_ASH, .85), .3, None, 8, 20); m.pad((o + s * .016, -.115, .455), (.030, .12, .11), _sh(S_ASH, .85), .7); m.tube([(o + s * .022, -.09, .435), (o + s * .030, .03, .428), (o + s * .026, .10, .425)], [.011, .013, .012], S_RUB, 8); m.tube([(x0 - .10, .435, .318), (x0, .452, .314), (x0 + .10, .435, .318)], .010, S_IRON, 8)
        # the buckle on the tunnel side
        b = x0 - s * .262; m.tube([(b, -.13, .400), (b, -.115, .50), (b, -.10, .555)], .014, S_RUB, 8); m.pad((b, -.093, .585), (.030, .040, .085), S_RUB, .3); m.pad((b, -.086, .628), (.018, .024, .010), (.70, .13, .10, 1.0), .4); m.done()


def _car_bench():
    m = _Shape("SamCar_Bench", SAM_AT); xs = [-.775, -.74, -.66, -.52, -.36, -.22, -.17, -.155, 0, .155, .17, .22, .36, .52, .66, .74, .775]
    dip = lambda x: .022 * (_bump((abs(x) - .43) / .25)); hi = lambda x: .012 * _bump(x / .17)
    def cushion(x): t = .578 - dip(x) + hi(x); f = -.500 - .02 * abs(x / .75) ** 3; return [(-1.10, .30), (f - .060, .284), (f - .045, .36), (f - .012, .42), (f, .49), (f - .010, t - .025), (f - .045, t + .004), (f - .12, t + .008), (f - .24, t - .012), (-.93, t - .034), (-1.10, t - .040)]
    m.loft([[(x, y, z) for y, z in cushion(x)] for x in xs], lambda i, j: S_CARPET if j in (0, 1, 10) else (S_SEAM if i in (6, 9) else (_sh(S_CLOTH, 1.05 if j % 2 else .95) if i not in (0, 1, 2, 13, 14, 15) and j > 4 else S_SIDE)))
    def back(x): d = .030 * _bump((abs(x) - .43) / .24) - .012 * _bump(x / .16); y = lambda q: q - d; e = .03 * abs(x / .75) ** 4; return [(-1.02, .48), (y(-.985) + e, .55), (y(-1.010) + e, .66), (y(-1.060) + e, .80), (y(-1.110) + e, .92), (y(-1.150) + e, 1.01), (-1.185 + e, 1.052), (-1.225, 1.066), (-1.285, 1.052), (-1.32, .98), (-1.34, .28), (-1.12, .28)]
    m.loft([[(x, y, z) for y, z in back(x)] for x in xs], lambda i, j: S_SEAM if i in (6, 9) and j < 8 else (_sh(S_CLOTH, 1.05 if j % 2 else .95) if i not in (0, 1, 2, 13, 14, 15) and 0 < j < 6 else S_SIDE))
    a = .30; ax = ((1, 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a)))
    for x, w in ((-.43, .245), (.43, .245), (0, .20)):
        h = .115 if x else .080; m.pad((x, -1.232, 1.120 if x else 1.098), (w, .085, h), S_SIDE, .42, ax, 8, 20); m.pad((x, -1.196, 1.122 if x else 1.100), (w * .7, .030, h * .62), _sh(S_CLOTH, .96), .45, ax, 6, 16)
        if x:
            for t in (-1, 1): m.tube([(x + t * .055, -1.236, 1.04), (x + t * .055, -1.234, 1.09)], .0085, S_IRON, 8)
    for x in (-.60, .60, .205):                                                             # the rear buckles standing out of the seam
        m.pad((x * .47 if abs(x) > .5 else x, -.965, .575), (.030, .075, .034), S_RUB, .3, ax); m.pad((x * .47 if abs(x) > .5 else x, -.930, .588), (.018, .010, .020), (.70, .13, .10, 1.0), .4, ax)
    m.done()


def _strap(m, path, col, w=.0235, t=.0075):
    """seat-belt webbing along a path; each step gives (point, the way across it)"""
    R = []
    for i, (p, ac) in enumerate(path):
        q, r = path[max(i - 1, 0)][0], path[min(i + 1, len(path) - 1)][0]; d = [r[k] - q[k] for k in range(3)]; L = math.sqrt(sum(k * k for k in d)); d = [k / L for k in d]; n = (d[1] * ac[2] - d[2] * ac[1], d[2] * ac[0] - d[0] * ac[2], d[0] * ac[1] - d[1] * ac[0])
        R.append([tuple(p[k] + ac[k] * w * a + n[k] * t * b for k in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.loft(R, col)


def _car_belts():
    m = _Shape("SamCar_Belts", SAM_AT); web = (.20, .20, .21, 1.0); Y = (0, 1, 0)
    for s in (-1, 1):
        x = lambda z, q=.010: s * (_xi(-.31, z) - q); m.pad((x(1.235, .006), -.312, 1.235), (.035, .070, .085), _sh(S_LT, .85), .4); m.pad((x(1.235, .026), -.312, 1.228), (.030, .085, .040), S_RUB, .45); m.shell(*[[[(s * (_xi(-.31, z) - q), -.312 + u * .034, z) for u in (-1, 1)] for z in (.97, 1.08, 1.18, 1.28, 1.34)] for q in (.004, -.01)], _sh(S_LT, .86), S_LT, S_LT)
        _strap(m, [((x(z, .016), -.312, z), Y) for z in (1.215, 1.08, .96, .84, .70, .56, .44, .36)], web); m.pad((x(.72, .026), -.312, .72), (.018, .060, .070), S_IRON, .3); m.pad((x(.72, .032), -.312, .755), (.022, .066, .030), S_RUB, .4); m.pad((x(.35, .020), -.312, .345), (.05, .09, .09), S_ASH, .4)
        # the rear pair, lying on the outer edge of the back rest
        _strap(m, [((s * q, y + .012, z), (1, 0, 0)) for q, y, z in ((.590, -1.265, 1.074), (.592, -1.215, 1.078), (.598, -1.165, 1.040), (.604, -1.120, .945), (.610, -1.070, .820), (.616, -1.018, .680), (.620, -.985, .580))], web); m.pad((s * .590, -1.270, 1.074), (.075, .055, .034), S_RUB, .35); m.pad((s * .607, -1.080, .880), (.062, .024, .055), S_IRON, .3)
    m.done()


def _car_doors():
    """the doors' inner faces: one modelled surface each (roll at the top, cloth middle, armrest, pocket, speaker), and what a hand uses"""
    for s, sd in ((-1, "L"), (1, "R")):
        for nm, y0, y1, dy in (("F", -.235, .925, 0.0), ("R", -1.165, -.385, -.96)):
            f = nm == "F"; ny, nz = (28, 22) if f else (20, 22); m = _Shape(f"SamCar_Door_{nm}{sd}", SAM_AT); mid = (y0 + y1) / 2; hw = (y1 - y0) / 2
            arm = lambda y, z: _flat((y - (.02 if f else -.80)) / (.32 if f else .27), .35) * _flat((z - .665) / .062, .45)
            def rel(y, z):
                e = _flat((y - mid) / hw, .06) * min(1.0, max(0.0, (z - .325) / .02)); spk = math.hypot(y - (.66 if f else -.55), (z - .435) * 1.0) / .088
                r = .016 + .016 * _bump((z - .915) / .055) - .008 * _flat((z - .795) / .062, .3) * _flat((y - mid) / (hw * .86), .1) + .055 * arm(y, z)
                if .345 < z < .520: r += .030 * _flat((z - .425) / .085, .35) * _flat((y - (.17 if f else -.86)) / (.36 if f else .20), .15)
                if spk < 1: r += .010 * _flat(spk, .2)
                return r * e + .004
            def paint(y, z):
                if math.hypot(y - (.66 if f else -.55), z - .435) < .075: return _sh(S_RUB, 1.8)
                if z > .865: return S_TOP
                if z > .735: return S_CLOTH if abs(y - mid) < hw * .86 else _sh(S_TOP, 1.3)
                if z > .600: return _sh(S_TOP, 1.35)
                if z > .500 and abs(y - (.17 if f else -.86)) < (.33 if f else .18) and z < .525: return S_RUB
                return S_ASH
            Y, Z = [y0 + (y1 - y0) * k / ny for k in range(ny + 1)], [.322 + (.953 - .322) * k / nz for k in range(nz + 1)]
            m.relief([[(s * (_xi(y, z) - rel(y, z)), y, z) for y in Y] for z in Z], [[(s * (_xi(y, z) + .025), y, z) for y in Y] for z in Z], lambda i, j: paint((Y[j] + Y[j + 1]) / 2, (Z[i] + Z[i + 1]) / 2), S_RUB)
            X = lambda y, z, q=0.0: s * (_xi(y, z) - rel(y, z) - q)
            # the release in its cup, the lock, the pull in the armrest, the window's crank, the speaker's ring
            yr = .46 if f else -.62; m.pad((X(yr, .800, -.002), yr, .800), (.020, .135, .062), S_RUB, .5); m.pad((X(yr, .800, .012), yr + .012, .800), (.018, .088, .024), S_IRON, .45); m.pad((X(yr + .075, .800, .006), yr + .078, .803), (.022, .018, .020), S_RUB, .4)
            yp = .10 if f else -.76; m.tube([(X(yp + .075, .700, -.004), yp + .080, .722), (X(yp + .05, .700, .018), yp + .055, .742), (X(yp, .700, .020), yp, .746), (X(yp - .05, .700, .018), yp - .055, .742), (X(yp - .075, .700, -.004), yp - .080, .722)], .0115, _sh(S_TOP, 1.2), 8)
            yc, zc = (.36, .560) if f else (-.50, .600); x = X(yc, zc); t = 2.5 if s < 0 else 2.1; h = (yc + .115 * math.sin(t), zc - .115 * math.cos(t) * .6)
            m.turned((x, yc, zc), (-s, 0, 0), [(.031, -.01), (.031, .008), (.022, .018), (.016, .028), (0, .029)], lambda i, j: S_RUB if i < 1 else _sh(S_ASH, .8), 16); m.tube([(x - s * .022, yc, zc), (x - s * .030, (yc + h[0]) / 2, (zc + h[1]) / 2), (x - s * .032, *h)], [.012, .0095, .0095], _sh(S_ASH, .8), 8); m.turned((x - s * .026, *h), (-s, 0, 0), [(.010, 0), (.015, .008), (.016, .030), (.011, .038), (0, .039)], S_RUB, 12)
            m.turned((s * (_xi(yr, .95) + .012), -.175 if f else -1.02, .945), (0, 0, 1), [(.012, -.01), (.010, .012), (.008, .034), (.004, .040)], S_RUB, 10)
            ys = .66 if f else -.55; m.turned((X(ys, .435, -.006), ys, .435), (-s, 0, 0), [(.089, 0), (.088, .010), (.078, .012), (.076, .005), (0, .0045)], lambda i, j: _sh(S_ASH, .9) if i < 2 else _sh(S_RUB, 1.7), 22)
            for q in range(5): z = .435 + (q - 2) * .024; w = math.sqrt(max(0, .070 ** 2 - (z - .435) ** 2)); m.box(min(X(ys, .435, .004), X(ys, .435, .012)), max(X(ys, .435, .004), X(ys, .435, .012)), ys - w, ys + w, z - .0045, z + .0045, S_RUB)
            m.done()
    k = _Shape("SamCar_Door_Pocket_Things", SAM_AT)                                       # what lives in the pockets: a folded map, an ice scraper's handle, napkins
    k.box(-.742, -.722, .02, .24, .42, .575, (.80, .78, .70, 1.0)); k.box(-.746, -.739, .02, .24, .42, .582, (.56, .62, .60, 1.0)); k.pad((-.730, .40, .53), (.026, .040, .17), (.20, .36, .58, 1.0), .4); k.box(.722, .744, .10, .26, .42, .560, (.88, .86, .80, 1.0)); k.box(.724, .738, .115, .245, .42, .572, (.74, .70, .62, 1.0)); k.done()


def _car_things():
    """what she has with her: the red Kwik Stop apron thrown on the passenger seat, the paper bag of her break"""
    x0 = .372; top = lambda x, y: _tab([(-.18, .540), (-.05, .562), (.08, .566), (.20, .574), (.31, .582), (.385, .580), (.425, .562), (.445, .52), (.455, .44), (.462, .37)], y) + .006 + .046 * _bump((abs(x - x0) / .25 - .84) / .24)
    a = _Shape("SamCar_Apron", SAM_AT); red = (.62, .16, .14, 1.0); us = [k / 13.0 for k in range(14)]; vs = [k / 15.0 for k in range(16)]; A, B = [], []
    for v in vs:
        ra, rb = [], []
        for u in us:
            hw = .150 + .055 * min(1, v * 2.2) + .012 * math.sin(v * 9); x = x0 + .02 + (u - .5) * 2 * hw + .018 * math.sin(v * 7 + u * 3); y = -.08 + v * .52 + .02 * math.sin(u * 8 + 1); y = min(y, .452 + .012 * (v - .8)); hang = max(0.0, (-.08 + v * .52) - .43)
            z = top(x, y) - hang * 1.6 + .012 * abs(math.sin(u * 11 + v * 5)) * _flat((u - .5) * 2, .3) + .018 * _bump((v - .30 - .3 * u) / .10) + .014 * _bump((v - .62 + .2 * u) / .08)
            ra.append((x, y + (.020 if hang > 0 else 0), z + .010)); rb.append((x, y + (.004 if hang > 0 else 0), z - .004))
        A.append(ra); B.append(rb)
    a.shell(A, B, lambda i, j: _sh(red, .90 + .16 * ((i * 5 + j * 3) % 4) / 3), _sh(red, .7), _sh(red, .8)); P = lambda u, v: A[min(15, int(v * 15))][min(13, int(u * 13))]
    a.tube([(P(.2, 0)[0], P(.2, 0)[1] + .01, P(.2, 0)[2]), (x0 - .10, -.105, .600), (x0 + .02, -.128, .612), (x0 + .13, -.102, .604), (P(.85, 0)[0], P(.85, 0)[1] + .01, P(.85, 0)[2])], .010, _sh(red, .82), 6)
    a.tube([P(1, .45), (x0 + .235, .16, .600), (x0 + .268, .20, .545), (x0 + .285, .22, .470)], .009, _sh(red, .82), 6); q = P(.5, .5); a.pad((q[0] + .01, q[1] + .03, q[2] + .004), (.13, .10, .014), _sh(red, 1.12), .3); a.done()
    b = _Shape("SamCar_Bag", SAM_AT); kraft = (.70, .57, .39, 1.0); w, d = .080, .052; b.yaw((x0 + .085, -.020, .598), .35)
    R = [[(-w * k, -d * k, z), (0, -d * k * j, z), (w * k, -d * k, z), (w * k * j, 0, z), (w * k, d * k, z), (0, d * k * j, z), (-w * k, d * k, z), (-w * k * j, 0, z)] for z, k, j in ((-.030, 1, 1), (.03, 1.02, 1.03), (.09, 1.0, .97), (.14, .98, .94), (.165, 1.02, .95))]; R += [[(p[0] * .91, p[1] * .87, p[2] + .001) for p in R[-1]], [(p[0] * .86, p[1] * .80, .02) for p in R[1]]]
    b.loft(R, lambda i, j: _sh(kraft, (.9, 1.0, 1.06, 1.12, 1.15, .45)[min(i, 5)] * (1 + .06 * (j % 2)))); b.pad((.0, .0, .06), (.07, .05, .06), (.88, .87, .83, 1.0), .6); b.done()


def _car_body():
    """the body seen past the glass and from the close-ups: hood, wings, nose, trunk, wheels"""
    m = _Shape("SamCar_Body", SAM_AT); half = lambda hw, zt, lo: [(0, zt), (.30 * hw / .87, zt - .003), (.52 * hw / .87, zt - .012), (.60 * hw / .87, zt - .004), (.72 * hw / .87, zt - .030), (.81 * hw / .87, zt - .070), (hw, zt - .165), (hw + .004, zt - .30), (hw - .004, max(lo + .10, .42)), (hw - .03, lo + .02), (hw - .12, lo)]
    ring = lambda hw, zt, lo: [(x, z) for x, z in half(hw, zt, lo)] + [(-x, z) for x, z in half(hw, zt, lo)[:0:-1]]; side = lambda i, j: SAM_PAINT if j not in (10,) else S_RUB
    m.loft([[(x, y - .10 * (x / .87) ** 2 * bow, z) for x, z in ring(hw, zt, lo)] for y, hw, zt, lo, bow in ((1.262, .858, .932, .22, 0), (1.40, .866, .922, .22, .1), (1.62, .872, .895, .22, .3), (1.84, .870, .858, .22, .6), (2.04, .855, .810, .22, .9), (2.18, .825, .750, .23, 1.2), (2.262, .770, .665, .25, 1.4), (2.285, .72, .56, .30, 1.4))], side)
    m.loft([[(x, y + .09 * (x / .87) ** 2 * bow, z) for x, z in ring(hw, zt, lo)] for y, hw, zt, lo, bow in ((-1.795, .806, 1.050, .24, 0), (-1.90, .812, 1.052, .24, .2), (-2.08, .806, 1.040, .24, .7), (-2.20, .785, 1.000, .26, 1.0), (-2.255, .745, .900, .30, 1.2), (-2.245, .70, .60, .32, 1.2))], side)
    for s in (-1, 1): m.box(min(s * .66, s * .83), max(s * .66, s * .83), -1.80, 1.27, .17, .235, S_RUB)
    back = ((.780, .942), (.836, .936), (.846, .880), (.852, .800), (.851, .700), (.846, .560), (.832, .430), (.810, .300), (.792, .225)); front = ((.690, .902), (.760, .876), (.800, .850), (.848, .775), (.858, .690), (.856, .560), (.848, .430), (.836, .300), (.822, .225))
    for s in (-1, 1):                                                              # the wings between the front doors and the hood
        st = [(1.035, 0, 0), (1.12, .30, .004), (1.20, .66, .004), (1.275, 1.0, -.004)]; P = lambda q: [[(s * (a[0] + (b_[0] - a[0]) * k + g - q), y, a[1] + (b_[1] - a[1]) * k - q * .6) for a, b_ in zip(back, front)] for y, k, g in st]
        m.shell(P(0), P(.03), SAM_PAINT, S_RUB, SAM_PAINT_DK)
    for s in (-1, 1): m.tube([(s * .035 + s * .20 * k, 1.29 + .16 * k, .934 - .018 * k * k) for k in (0, .5, 1, 2, 3)], .006, SAM_PAINT_DK, 6)     # the hood's two creases
    for s in (-1, 1):
        for y, r in ((1.385, .352), (-1.250, .352)):
            m.turned((s * .800, y, .325), (s, 0, 0), [(r, -.10), (r, .084 if y > 0 else .068), (0, .086 if y > 0 else .070)], S_RUB, 16); w = .812 if y > 0 else .795
            m.turned((s * w, y, .316), (s, 0, 0), [(0, -.12), (.310, -.12), (.316, .050), (.300, .082), (.215, .088), (.205, .078), (.150, .070), (.060, .084), (0, .086)], lambda i, j: S_RUB if i < 4 else (_sh(S_IRON, 1.1) if (j // 2) % 2 or i > 6 else _sh(S_IRON, .72)), 16)
        m.pad((s * .640, 2.135, .690), (.32, .13, .125), (.86, .88, .86, 1.0), .5, ((1, -s * .35, 0), (s * .35, 1, 0), (0, 0, 1))); m.pad((s * .655, -2.165, .850), (.26, .12, .155), (.52, .08, .07, 1.0), .5, ((1, s * .30, 0), (-s * .30, 1, 0), (0, 0, 1)))
    m.box(-.36, .36, 2.23, 2.292, .600, .690, S_RUB, .012); m.box(-.55, .55, 2.21, 2.290, .335, .440, S_RUB, .012); m.pad((0, 2.297, .645), (.12, .018, .075), S_IRON, .7); m.box(-.155, .155, 2.283, 2.300, .455, .545, (.84, .83, .78, 1.0), .004); m.box(-.155, .155, -2.275, -2.252, .700, .800, (.84, .83, .78, 1.0), .004); m.box(-.30, .30, -2.272, -2.250, .815, .845, S_IRON, .006); m.done()


def build_sams_corolla_night_2026_12():
    """draft 9: the car itself, 27 meshes; see the top of this part"""
    if not _blender():                                                              # what the geometry audits may measure: the real parts' own boxes (x, y from her seat; z)
        for nm, x0, x1, y0, y1, z0, z1 in (("Body", -.90, .90, -1.80, 2.30, 0.0, .285), ("Dash", -.77, .77, .60, 1.20, .285, .962), ("Console", -.12, .12, -.46, .60, .285, .69), ("Seat_Driver", -.67, -.10, -.44, .46, .28, 1.28),
                                          ("Seat_Passenger", .10, .67, -.44, .46, .28, 1.28), ("Wheel", -.57, -.17, .34, .75, .71, 1.08), ("Phone", .13, .23, .66, .76, .962, 1.13)):
            make_box("SamCar_" + nm + SAM, (COR_X + (x0 + x1) / 2, COR_Y + (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), SAM_PAINT)
        return
    for f in (_car_sides, _car_roof, _car_screens, _car_floor, _car_dash, _car_wheel, _car_console, _car_front_seats, _car_bench, _car_belts, _car_doors, _car_things, _car_body): f()


# ── the street: the Kwik Stop's lot, Gallatin and Fifth, the Gas & Go across ──
# The Gas & Go's own set (build_nexcorp_gas_go.py, its draft 8) has Sam's car in
# the Kwik Stop lot at (-1, -41), nose to the store: its frame is this one's
# moved by GG = (-13, +41.5). The store's front, the canopy and its islands,
# the wash and its screen wall, the pylon, the driveways, Gallatin, Fifth and
# the lube shop stand where that set has them. (Not taken over: the two trees
# that would stand between Sam's eye and the store's door.)
GG_X, GG_Y = -13.0, 41.5
N_LAWN, N_TAR, N_LOT, N_WALK, N_CURB = (.13, .17, .11, 1.0), (.155, .155, .17, 1.0), (.20, .20, .215, 1.0), (.42, .41, .39, 1.0), (.50, .49, .46, 1.0)
N_LEAF, N_BARK, N_GLASS = (.11, .16, .11, 1.0), (.17, .14, .12, 1.0), (.075, .09, .12, 1.0)
X_W0, X_W1 = -47.8, -36.2                                                      # Fifth, crossing Gallatin at the Gas & Go's corner
Y_S, Y_N = 8.0, 21.0                                                           # Gallatin's two curbs


def _rnd(seed):
    import random
    return random.Random(seed)


def _windowed(m, w, h, z, u, v, col, trim, sill=True, cross=True, plain=False):
    """a house window in the plane v (looking toward -v): trim round a pane set back, a sill"""
    if plain: m.box(u - w / 2 - .09, u + w / 2 + .09, v - .04, v + .02, z - h / 2 - .09, z + h / 2 + .09, trim); m.box(u - w / 2, u + w / 2, v - .07, v + .02, z - h / 2, z + h / 2, col); return
    for a, b, c, d in ((u - w / 2 - .09, u + w / 2 + .09, z + h / 2, z + h / 2 + .11), (u - w / 2 - .09, u + w / 2 + .09, z - h / 2 - .09, z - h / 2), (u - w / 2 - .09, u - w / 2, z - h / 2, z + h / 2), (u + w / 2, u + w / 2 + .09, z - h / 2, z + h / 2)): m.box(a, b, v - .07, v + .02, c, d, trim)
    m.box(u - w / 2, u + w / 2, v - .02, v + .02, z - h / 2, z + h / 2, col)
    if cross: m.box(u - .025, u + .025, v - .05, v + .01, z - h / 2, z + h / 2, trim); m.box(u - w / 2, u + w / 2, v - .05, v + .01, z - .025, z + .025, trim)
    if sill: m.box(u - w / 2 - .14, u + w / 2 + .14, v - .14, v + .01, z - h / 2 - .14, z - h / 2 - .07, trim)


def _home(m, x, y, yaw, seed, near=True):
    """a planned suburb's one-storey house in the dark: brick and board, a hipped or gabled roof, a garage wing, a lamp here and there.
    Its front looks toward local -y; its back has windows and a patio door too, because the lot sees backs."""
    r = _rnd(seed); w, d, h = r.uniform(12, 15.5), r.uniform(8.5, 10), 2.75; k = r.uniform(.8, 1.15); wall = _sh(r.choice(((.34, .29, .25, 1), (.30, .30, .30, 1), (.36, .33, .27, 1), (.27, .24, .23, 1))), k); roof = _sh(r.choice(((.15, .14, .14, 1), (.18, .15, .13, 1), (.13, .14, .16, 1))), k); trim = _sh((.48, .47, .44, 1), k)
    m.yaw((x, y, 0), yaw); m.box(-w / 2, w / 2, -d / 2, d / 2, -.05, h, wall); e = .55; rh = 2.1 + r.uniform(0, .6)
    def gable(x0, x1, y0, y1, z, hh, along):
        t = .16
        if along == "x": c = (y0 + y1) / 2; A = lambda q: [(q, y0, z), (q, c, z + hh), (q, y1, z), (q, y1, z - t), (q, c, z + hh - t * 1.3), (q, y0, z - t)]; m.loft([A(x0), A(x1)], roof); m.loft([[(q, y0 + e, z - t), (q, c, z + hh - t * 1.4), (q, y1 - e, z - t)] for q in (x0 + e, x1 - e)], wall)
        else: c = (x0 + x1) / 2; A = lambda q: [(x0, q, z), (c, q, z + hh), (x1, q, z), (x1, q, z - t), (c, q, z + hh - t * 1.3), (x0, q, z - t)]; m.loft([A(y0), A(y1)], roof); m.loft([[(x0 + e, q, z - t), (c, q, z + hh - t * 1.4), (x1 - e, q, z - t)] for q in (y0 + e, y1 - e)], wall)
    gable(-w / 2 - e, w / 2 + e, -d / 2 - e, d / 2 + e, h + .10, rh, "x"); side = r.choice((-1, 1)); gx = side * (w / 2 - 3.1)
    m.box(gx - 3.0, gx + 3.0, -d / 2 - 3.4, -d / 2 + .5, -.05, h - .04, wall); gable(gx - 3.0 - e, gx + 3.0 + e, -d / 2 - 3.4 - e, .3, h + .04, 1.9, "y")
    m.box(w * .22 * -side - .35, w * .22 * -side + .35, .6, 1.3, h + .5, h + rh + .75, _sh(wall, .8)); m.box(w * .22 * -side - .42, w * .22 * -side + .42, .53, 1.37, h + rh + .75, h + rh + .86, _sh(wall, 1.2))
    lit = lambda: r.random() < .34; warm = lambda: r.choice((LAMP_WARM, (.96, .72, .42, 1), (.80, .86, .92, 1)))
    if near:
        yb = d / 2                                                                      # the back: windows, the patio's glass door, its step and a lamp
        m.yaw((x - math.sin(yaw) * 0, y, 0), yaw + math.pi)
        for u, ww, hh, z in ((-w * .36, 1.5, 1.1, 1.55), (-w * .16, .8, .8, 1.75), (w * .37, 1.7, 1.2, 1.5)): _windowed(m, ww, hh, z, u, -yb, warm() if lit() else N_GLASS, trim, cross=ww > 1.6)
        m.box(w * .06, w * .06 + 1.9, -yb - .05, -yb + .02, .08, 2.18, warm() if lit() else N_GLASS); m.box(w * .06 + .92, w * .06 + .98, -yb - .09, -yb, .08, 2.18, trim)
        for a, b, c, dd in ((-.09, 1.99, 2.18, 2.29), (-.09, 0, .02, 2.18), (1.9, 1.99, .02, 2.18)): m.box(w * .06 + a, w * .06 + b, -yb - .08, -yb + .02, c, dd, trim)
        m.box(w * .06 - .6, w * .06 + 2.8, -yb - 3.0, -yb, -.05, .09, N_WALK); m.box(w * .06 + 2.25, w * .06 + 2.40, -yb - .16, -yb, 1.90, 2.14, LAMP_WARM if r.random() < .5 else trim); m.yaw((x, y, 0), yaw)
    for u, ww, z in ((-side * w * .34, 1.6, 1.5), (-side * w * .12, 1.2, 1.55)): _windowed(m, ww, 1.2, z, u, -d / 2, warm() if lit() else N_GLASS, trim, plain=True)
    m.box(gx - 2.45, gx + 2.45, -d / 2 - 3.46, -d / 2 - 3.38, 0, 2.2, _sh(trim, .85))
    if near:
        for q in range(3): m.box(gx - 2.35, gx + 2.35, -d / 2 - 3.475, -d / 2 - 3.45, .52 + q * .54, .55 + q * .54, _sh(trim, .55))
    if not near: m.frame(); return
    dx = side * w * .06; m.box(dx - .5, dx + .5, -d / 2 - .06, -d / 2 + .02, .05, 2.12, (.22, .12, .10, 1)); m.box(dx - 1.1, dx + 1.1, -d / 2 - 1.6, -d / 2, -.05, .13, N_WALK); m.box(dx + .72, dx + .86, -d / 2 - .16, -d / 2, 1.75, 2.0, LAMP_WARM)
    m.frame()


def _shops(m, x0, x1, y, face, seed, depth=13.0, h=4.7, bay=6.4, lit=()):
    """a row of small shops, closed for the night: piers, recessed glass with something behind it, a blank sign band, awnings, a stepped top.
    face = +1 looks toward +y, -1 toward -y. No lettering: the text names none of them."""
    r = _rnd(seed); n = max(1, round((x1 - x0) / bay)); b = (x1 - x0) / n; W = x1 - x0        # local: u along the front, v inward; face 2 looks toward +x, x0..x1 then run along y
    m.frame((y, x0, 0), (0, 1, 0), (-1, 0, 0)) if face == 2 else m.frame(((x0 if face < 0 else x1), y, 0), (-face, 0, 0), (0, -face, 0))
    brick = _sh(r.choice(((.30, .20, .16, 1), (.33, .27, .22, 1), (.27, .24, .22, 1), (.36, .32, .27, 1))), 1.0); cap = _sh(brick, 1.35)
    m.box(0, W, 1.6, depth, -.05, h - .2, _sh(brick, .9)); m.box(0, W, 0, depth, h - .25, h, _sh(brick, .7)); m.box(0, W, -.02, .34, 3.05, h + .1, brick); m.box(-.05, W + .05, -.10, .40, h + .10, h + .26, cap); m.box(0, .30, 0, 1.8, -.05, h, brick); m.box(W - .30, W, 0, 1.8, -.05, h, brick)
    for q in (0, W): m.box(min(q, q + (.3 if q == 0 else -.3)), max(q, q + (.3 if q == 0 else -.3)), .3, depth, h, h + .45, brick)
    m.box(0, W, depth - .3, depth, h, h + .45, brick); m.box(0, W, .30, 1.62, -.05, .10, N_WALK)
    for i in range(n):
        u = i * b; c = u + b / 2; on = i in lit; m.box(u - .30 if i else 0, u + .30, -.08, .36, -.05, h + .10, _sh(brick, 1.08)); tone = r.choice(((.20, .24, .28, 1), (.26, .16, .14, 1), (.16, .22, .18, 1), (.30, .27, .20, 1)))
        m.box(u + .55, u + b - .55, -.10, .05, 3.30, 4.08, tone); m.box(u + .50, u + b - .50, -.13, .02, 4.08, 4.16, cap); m.box(u + .50, u + b - .50, -.13, .02, 3.22, 3.30, cap)
        dr = r.choice((-1, 1)); du = c + dr * (b / 2 - 1.15); bulk = _sh(tone, .8); g0, g1 = (u + .30, du - .62) if dr > 0 else (du + .62, u + b - .30)
        m.box(g0, g1, .10, .36, -.05, .55, bulk); m.box(g0, g1, .13, .33, .55, .62, cap)                                      # the low wall under the glass
        inside = (.62, .55, .42, 1) if on else (.085, .095, .115, 1); m.box(u + .30, u + b - .30, 1.50, 1.62, .1, 3.05, inside)
        k = max(1, int((g1 - g0) / 1.5))
        for j in range(k + 1): q = g0 + (g1 - g0) * j / k; m.box(q - .035, q + .035, .18, .27, .62, 3.05, _sh(S_IRON, .45))
        m.box(g0, g1, .17, .28, 2.38, 2.45, _sh(S_IRON, .45))
        for j in range(r.randint(2, 4)): q = r.uniform(g0 + .4, g1 - .5); hh = r.uniform(.5, 1.3); m.box(q - .25, q + r.uniform(.05, .35), .75, 1.2, .55, .62 + hh, _sh((.22, .22, .24, 1), r.uniform(.7, 1.6) * (1.8 if on else 1)))
        m.box(g0, g1, .62, 1.55, .45, .55, _sh(inside, 1.3))
        for a in (-.55, .55): m.box(du + a - .045, du + a + .045, .20, .30, .1, 3.05, _sh(S_IRON, .5))
        m.box(du - .55, du + .55, .20, .30, 2.22, 2.32, _sh(S_IRON, .5)); m.box(du - .50, du + .50, .22, .28, .12, .34, _sh(S_IRON, .45)); m.box(du - dr * .40 - .02, du - dr * .40 + .02, .14, .19, .95, 1.35, S_IRON); m.box(du - .50, du + .50, .23, .27, 1.02, 1.09, _sh(S_IRON, .45))
        if r.random() < .55:                                                             # an awning with its valance
            col = _sh(r.choice(((.36, .13, .12, 1), (.12, .22, .30, 1), (.14, .26, .18, 1), (.34, .30, .22, 1))), 1.0); A = [(3.12, .02), (3.12, .10), (2.62, -1.25), (2.40, -1.25), (2.40, -1.19), (2.56, -1.19), (3.02, .02)]; nst = 5; L0, L1 = u + .5, u + b - .5
            for j in range(nst): m.loft([[(q, v, z) for z, v in A] for q in (L0 + (L1 - L0) * j / nst + .001, L0 + (L1 - L0) * (j + 1) / nst - .001)], col if j % 2 else _sh(col, 1.5))
        for a in (0,):                                                                   # a gooseneck lamps over the band
            m.tube([(c + a, .0, 4.42), (c + a, -.28, 4.55), (c + a, -.48, 4.40)], .025, S_RUB, 4); m.turned((c + a, -.50, 4.36), (0, -.25, -1), [(.05, -.04), (.14, .10), (.12, .10), (0, .06)], lambda i_, j_: S_RUB if i_ < 2 else (LAMP_WARM if on or (i + seed) % 3 == 0 else _sh(LAMP_WARM, .30)), 8)
        if i % 2 == 0: q = u + b * .5; m.box(q - .9, q + .9, depth * .5, depth * .5 + 1.5, h, h + 1.05, _sh(S_IRON, .55)); m.box(q - .75, q + .75, depth * .5 - .03, depth * .5, h + .15, h + .85, _sh(S_IRON, .35))
    for sx, u in ((-1, 0), (1, W)):
        o = lambda p, q: (min(u + sx * p, u + sx * q), max(u + sx * p, u + sx * q))
        for v in (2.0, 4.8, 7.6, 10.4): m.box(*o(-.02, .13), v - .22, v + .22, -.05, h - .02, _sh(brick, 1.10))
        m.box(*o(-.02, .09), .3, depth, .0, .62, _sh(brick, .72)); m.box(*o(-.02, .10), .3, depth, 3.30, 3.44, cap); m.box(*o(-.02, .05), 8.45, 9.50, .0, 2.15, _sh(S_IRON, .55)); m.box(*o(-.02, .09), 8.35, 9.60, 2.15, 2.27, cap); m.box(*o(-.02, .22), 8.80, 9.15, 2.52, 2.74, LAMP_WARM if seed % 2 else _sh(LAMP_WARM, .35))
        m.box(*o(-.02, .08), 5.55, 6.85, 2.30, 2.95, _sh(S_IRON, .42)); [m.box(*o(.06, .11), 5.62, 6.78, 2.36 + k * .14, 2.44 + k * .14, _sh(S_IRON, .7)) for k in range(4)]; m.box(*o(-.02, .24), 3.05, 3.55, .95, 1.75, _sh(S_IRON, .75)); m.tube([(u + sx * .10, 3.3, 1.75), (u + sx * .10, 3.3, h + .2)], .04, _sh(S_IRON, .7), 5)
    for q in (.45, W - .45): m.tube([(q, -.12, h - .05), (q, -.13, 2.0), (q, -.13, .05)], .045, _sh(brick, 1.4), 6)
    m.frame()


def _tree_at(m, x, y, h, seed, col=N_LEAF, trunk=True, lumps=4, near=True):
    """an oak or an elm by night: a forked trunk and a crown of several leaf masses"""
    r = _rnd(seed); R = h * .30; cz = h * .66
    if trunk:
        m.tube([(x, y, -.1), (x + r.uniform(-.1, .1), y, h * .22), (x + r.uniform(-.25, .25), y + r.uniform(-.2, .2), h * .50)], [.045 * h ** .8, .034 * h ** .8, .020 * h ** .8], N_BARK, 6)
        for k in range(2 if near else 0): a = r.uniform(0, 6.28); m.tube([(x, y, h * .26), (x + math.cos(a) * R * .35, y + math.sin(a) * R * .35, h * .42), (x + math.cos(a) * R * .75, y + math.sin(a) * R * .75, h * .62)], [.022 * h ** .8, .016 * h ** .8, .008 * h ** .8], N_BARK, 4)
    for k in range(lumps):
        a = k * 2.4 + r.uniform(-.4, .4); d = 0 if k == 0 else R * r.uniform(.50, .72); q = R * (r.uniform(.62, .80) if k else .95); zz = cz + (R * .38 if k == 0 else r.uniform(-.30, .22) * R); c = _sh(col, r.uniform(.80, 1.25)); ring = []; n, rows = (8, 5) if near else (6, 4)
        for i in range(rows + 1):
            v = -math.pi / 2 + math.pi * min(max(i, .04), rows - .04) / rows; ring.append([(x + math.cos(a) * d + math.cos(v) * q * (1 + r.uniform(-.17, .17)) * math.cos(math.tau * j / n + i * .4), y + math.sin(a) * d + math.cos(v) * q * (1 + r.uniform(-.17, .17)) * math.sin(math.tau * j / n + i * .4), zz + math.sin(v) * q * .78 * (1 + r.uniform(-.10, .10))) for j in range(n)])
        m.loft(ring, lambda i, j, c=c: _sh(c, .72 + .11 * i))


def _shrub_at(m, x, y, r_, h, seed, col=(.12, .18, .11, 1)):
    r = _rnd(seed); n = 7; m.loft([[(x + math.cos(math.tau * j / n) * r_ * q * r.uniform(.86, 1.12), y + math.sin(math.tau * j / n) * r_ * q * r.uniform(.86, 1.12), z * h) for j in range(n)] for z, q in ((-.05, .80), (.35, 1.0), (.78, .74), (1.0, .20))], lambda i, j: _sh(col, .8 + .16 * i + .1 * (j % 2)))


def _oak_at(m, x, y, h, seed, col=(.17, .23, .15, 1.0)):
    """a live oak limbed up over the lanes: a short forked trunk, four limbs, a wide low crown of many leaf masses"""
    r = _rnd(seed); a0 = r.uniform(0, 6.28); R = h * .36; cz = h * .72; fork = (x + r.uniform(-.12, .12), y, h * .30)
    m.tube([(x, y, -.1), (x + r.uniform(-.06, .06), y, h * .14), fork], [.040 * h, .031 * h, .027 * h], N_BARK, 8)
    for k in range(4):
        a = a0 + k * 1.57 + r.uniform(-.3, .3); e = (x + math.cos(a) * R * .66, y + math.sin(a) * R * .66, cz + r.uniform(-.02, .06) * h); m.tube([fork, ((fork[0] + e[0]) / 2 - math.cos(a) * .1, (fork[1] + e[1]) / 2, fork[2] + (e[2] - fork[2]) * .62), e], [.021 * h, .015 * h, .008 * h], N_BARK, 6)
    for k in range(13):
        a = k * 2.4 + a0; d = R * (0 if k == 0 else r.uniform(.40, .55) if k < 5 else r.uniform(.74, .98)); q = R * (.52 if k < 5 else r.uniform(.30, .42)); z = cz + (R * .34 if k < 5 else r.uniform(-.10, .26) * R); c = _sh(col, r.uniform(.78, 1.22)); n, rows, ring = 9, 6, []
        for i in range(rows + 1):
            v = -math.pi / 2 + math.pi * min(max(i, .05), rows - .05) / rows; w = [(1 + r.uniform(-.15, .15)) for _ in range(n)]; ring.append([(x + math.cos(a) * d + math.cos(v) * q * w[j] * math.cos(math.tau * (j + .5 * (i % 2)) / n), y + math.sin(a) * d + math.cos(v) * q * w[j] * math.sin(math.tau * (j + .5 * (i % 2)) / n), z + math.sin(v) * q * .72 * w[j]) for j in range(n)])
        m.loft(ring, lambda i, j, c=c: _sh(c, .70 + .10 * i + .10 * ((i * 3 + j * 5) % 3 - 1)))


def _myrtle_at(m, x, y, h, seed):
    """a crape myrtle in bloom, gone grey-rose in the dark: four thin trunks from one foot, a loose crown of small masses"""
    r = _rnd(seed); q = _sh((.36, .20, .25, 1.0), r.uniform(.85, 1.15)); a0 = r.uniform(0, 6.28)
    for k in range(4): a = a0 + k * 1.6; m.tube([(x + math.cos(a) * .06, y + math.sin(a) * .06, -.05), (x + math.cos(a) * h * .07, y + math.sin(a) * h * .07, h * .30), (x + math.cos(a) * h * .15, y + math.sin(a) * h * .15, h * .66)], [.055, .045, .025], _sh(N_BARK, 1.8), 5)
    _tree_at(m, x, y, h * 1.12, seed, q, trunk=False, lumps=5)


def _lamp_at(m, x, y, sy, h=8.0):
    """a street lamp: base, tapered pole, an arm of 2 m over the road (sy: which way), a flat head with its lens"""
    g = (.30, .30, .32, 1.0); m.turned((x, y, 0), (0, 0, 1), [(.22, -.05), (.22, .10), (.16, .30), (.10, .36), (.065, h), (0, h + .02)], g, 7); m.tube([(x, y, h - .10), (x, y + sy * .9, h + .06), (x, y + sy * 1.9, h + .04)], .045, g, 5); m.pad((x, y + sy * 2.15, h + .02), (.32, .75, .15), g, .4, None, 4, 8); m.box(x - .12, x + .12, min(y + sy * 1.90, y + sy * 2.40), max(y + sy * 1.90, y + sy * 2.40), h - .085, h - .05, (1.0, .84, .55, 1.0))


def _signal_at(m, x, y, dx, L, on, face):
    """a mast-arm signal: the pole on its corner, the arm over the road along x (dx), the heads looking along y (face), lamps: on = 0 red, 2 green"""
    g = (.34, .35, .36, 1.0); m.turned((x, y, 0), (0, 0, 1), [(.24, -.05), (.24, .12), (.15, .30), (.11, 6.5), (0, 6.52)], g, 10); m.tube([(x, y, 6.0), (x + dx * L * .4, y, 6.28), (x + dx * L, y, 6.35)], [.10, .08, .055], g, 8)
    for k in (.55, .95):
        hx = x + dx * L * k; m.box(hx - .20, hx + .20, y - .13, y + .13, 5.25, 6.42, (.42, .34, .10, 1.0), .03); m.box(hx - .30, hx + .30, y - face * .02 - .02, y - face * .02 + .02, 5.12, 6.55, S_RUB)
        for q, col in enumerate(((.95, .16, .10, 1), (.95, .66, .16, 1), (.24, .92, .58, 1))):
            z = 6.20 - q * .37; m.turned((hx, y + face * .12, z), (0, face, 0), [(.13, 0), (.115, .02), (0, .035)], lambda i, j, c=(col if q == on else _sh(col, .22)): S_RUB if i < 1 else c, 8); m.plank([(hx - .15, y + face * .12, z + .13), (hx + .15, y + face * .12, z + .13), (hx + .13, y + face * .32, z + .11), (hx - .13, y + face * .32, z + .11)], (0, 0, .025), S_RUB)
    m.box(x - .17, x + .17, y - .17, y + .17, 2.3, 3.0, _sh(g, .8), .03); m.box(x + dx * .15 - .10, x + dx * .15 + .10, y - .08, y + .08, 2.42, 2.86, S_RUB)


def _run(m, a0, a1, b0, b1, z0, z1, col, gaps=(), axis="x", wing=.9):
    """a curb or a walk along an axis, let down to 2 cm over each drive"""
    P = lambda a, b, z: (a, b, z) if axis == "x" else (b, a, z); marks = [(a0, z1)]
    for g0, g1 in sorted(gaps):
        if g1 > a0 and g0 < a1: marks += [(g0 - wing, z1), (g0, .02), (g1, .02), (g1 + wing, z1)]
    marks.append((a1, z1)); marks = marks if axis == "x" else marks[::-1]; m.loft([[P(a, b0, z0), P(a, b1, z0), P(a, b1, z), P(a, b0, z)] for a, z in marks], lambda i, j: col if j == 2 else _sh(col, .85))


def _street_ground():
    g = _Shape("SamView_Ground"); g.box(-420, 420, -420, 420, -.30, -.06, N_LAWN)
    r = _rnd(4)                                                                      # the lawns and verges near by: patches, not one flat green
    for k in range(40): x, y = r.uniform(-120, 90), r.choice((r.uniform(-60, -27), r.uniform(50, 90), r.uniform(23, 60) if r.random() < .5 else r.uniform(-24, 4))); q = r.uniform(1.6, 5.0); n = 8; g.loft([[(x + math.cos(math.tau * j / n) * q * s * (1 + .25 * math.sin(j * 2.3 + k)), y + math.sin(math.tau * j / n) * q * s * (1 + .25 * math.cos(j * 1.7 + k)), z) for j in range(n)] for s, z in ((1, -.062), (.96, -.048 + .004 * (k % 3)))], _sh(N_LAWN, r.uniform(.78, 1.35)))
    g.done(smooth=0)
    a = _Shape("SamView_Gallatin_Road"); a.box(-330, 330, Y_S, Y_N, -.25, 0, N_TAR)
    for y0, y1, x0, x1 in ((-330, Y_S, X_W0, X_W1), (Y_N, 330, X_W0, X_W1)): a.box(x0, x1, y0, y1, -.25, 0, N_TAR)
    for k in range(16): x, y = r.uniform(-60, 40), r.uniform(8.6, 20.4); w, d = r.uniform(.8, 4), r.uniform(.5, 1.6); a.box(x, x + w, y, min(y + d, 20.9), -.02, .003 + .0012 * k, _sh(N_TAR, r.choice((.82, .88, 1.14))))        # patches in the tar
    a.done(smooth=0)
    p = _Shape("SamView_Street_Paint_Stripe"); white, yel = (.62, .62, .58, 1), (.62, .48, .16, 1)
    for k in range(-20, 21):
        x = k * 8.0 - 14.0
        for y in (11.3, 17.7):
            if not X_W0 - 4 < x + 1.5 < X_W1 + 4: p.box(x, x + 3.0, y - .07, y + .07, -.01, .014, white)
    for y0, y1, s in ((-70, 3.2, 1), (26, 110, 1)):
        for q in (-.16, .16): p.box((X_W0 + X_W1) / 2 + q - .06, (X_W0 + X_W1) / 2 + q + .06, y0, y1, -.01, .014, yel)
    for k in range(9): x = X_W0 + .9 + k * 1.2; [p.box(x, x + .55, y0, y0 + 2.6, -.01, .014, white) for y0 in (4.6, 21.9)]                    # the four crossings
    for k in range(10): y = Y_S + .8 + k * 1.22; [p.box(x0, x0 + 2.6, y, y + .55, -.01, .014, white) for x0 in (X_W0 - 3.7, X_W1 + 1.1)]
    for x0, x1, y in ((X_W0 - 6.0, X_W0 - 5.5, Y_S), (X_W1 + 5.5, X_W1 + 6.0, 15.8)): p.box(x0, x1, y + .3, y + 5.0, -.01, .014, white)
    p.done(smooth=0)
    c = _Shape("SamView_Sidewalk_Curb")                                                     # curbs and walks, let down at every drive
    KS, GG = [(-7.6, -1.4)], [(-29.0, -23.0), (-5.0, 1.0), (11.0, 18.0)]
    for x0, x1, gaps in ((-160, X_W0 - 1.2, [(-84, -78)]), (X_W1 + 1.2, 160, KS + [(34, 40)])): _run(c, x0, x1, Y_S - .32, Y_S, -.2, .15, N_CURB, gaps); _run(c, x0, x1, Y_S - 2.3, Y_S - .32, -.2, .125, N_WALK, gaps)
    for x0, x1, gaps in ((-160, X_W0 - 1.2, [(-84, -78)]), (X_W1 + 1.2, 160, GG + [(29, 37)])): _run(c, x0, x1, Y_N, Y_N + .32, -.2, .15, N_CURB, gaps); _run(c, x0, x1, Y_N + .32, Y_N + 2.2, -.2, .125, N_WALK, gaps)
    for xa, xb, xw in ((X_W0 - .32, X_W0, X_W0 - 2.1), (X_W1, X_W1 + .32, X_W1 + 2.1)):
        for y0, y1 in ((-90, Y_S - 2.3), (Y_N + 2.2, 120)): _run(c, y0, y1, xa, xb, -.2, .15, N_CURB, (), "y"); _run(c, y0, y1, min(xw, xa if xw < xa else xb), max(xw, xa if xw < xa else xb), -.2, .125, N_WALK, (), "y")
    for x in [k * 1.8 - 30 for k in range(28)]:                                              # the walk's joints, where one can see them
        if not (-8.5 < x < -.5): c.box(x - .015, x + .015, Y_S - 2.28, Y_S - .34, .10, .1285, _sh(N_WALK, .55))
        if not (-29.9 < x < -22 or -5.9 < x < 1.9): c.box(x - .015, x + .015, Y_N + .34, Y_N + 2.18, .10, .1285, _sh(N_WALK, .55))
    c.done(smooth=0)
    d = _Shape("SamView_Median"); 
    for x0, x1 in ((-150, X_W0 - 5.0), (X_W1 + 5.0, 150)): d.box(x0, x1, 13.4, 15.6, -.2, .16, N_CURB, .05); d.box(x0 + .25, x1 - .25, 13.65, 15.35, .10, .20, (.15, .20, .12, 1))
    d.done(smooth=0); t = _Shape("SamView_Median_Trees")                                      # live oaks limbed up over the lanes, crape myrtles where they hide nothing she looks at
    for k, x in enumerate((9.0, 33.0, -19.6, -5.2, -30.4, -57.0)): _oak_at(t, x, 14.5, 7.4 + (k * 37 % 5) * .22, 700 + k)
    for k, x in enumerate((17.5, 24.5, 41.0, 48.5, -65.0, -72.5)): _myrtle_at(t, x, 14.5, 4.3 + (k * 23 % 4) * .2, 720 + k)
    for k in range(17):
        x = -66 + k * 6.3
        if not X_W0 - 6 < x < X_W1 + 6: _shrub_at(t, x, 14.5 + .3 * math.sin(k), .55, .42, k)
    t.done()
    s = _Shape("SamView_Street_Lamps")
    for x in (-25.0, -11.0, 3.0, 31.0, 59.0, -56.0, -84.0): _lamp_at(s, x, Y_N + .5, -1)
    for x in (17.0, 45.0, -67.0): _lamp_at(s, x, Y_S - .5, 1)
    _signal_at(s, X_W1 + 1.6, Y_N + 1.6, -1, 7.5, 0, -1); _signal_at(s, X_W0 - 1.6, Y_S - 1.6, 1, 7.5, 0, 1)
    for x, y, sx in ((X_W1 + 1.7, Y_S - 1.7, -1), (X_W0 - 1.7, Y_N + 1.7, 1)):                 # the other two corners: heads for Gallatin's traffic
        g = (.34, .35, .36, 1.0); s.turned((x, y, 0), (0, 0, 1), [(.24, -.05), (.24, .12), (.15, .30), (.11, 6.5), (0, 6.52)], g, 10); sy = 1 if y < 14 else -1; s.tube([(x, y, 6.0), (x, y + sy * 3, 6.28), (x, y + sy * 7.4, 6.35)], [.10, .08, .055], g, 8)
        for q in (3.6, 7.0):
            hy = y + sy * q; s.box(x - .13, x + .13, hy - .20, hy + .20, 5.25, 6.42, (.42, .34, .10, 1.0), .03); s.box(x - sx * -.02 - .02, x - sx * -.02 + .02, hy - .30, hy + .30, 5.12, 6.55, S_RUB)
            for w, col in enumerate(((.95, .16, .10, 1), (.95, .66, .16, 1), (.24, .92, .58, 1))): z = 6.20 - w * .37; s.turned((x - sx * .12, hy, z), (-sx, 0, 0), [(.13, 0), (.115, .02), (0, .035)], lambda i, j, c=(col if w == 2 else _sh(col, .22)): S_RUB if i < 1 else c, 8)
    s.done()


def _store_shell(m, x0, x1, y0, y1, h, wall, holes, band, trim, face, floor=(.40, .38, .35, 1), sides=None):
    """a small store: front wall with holes (u0, u1, z0, z1) at y0 (local, looking toward -y), walls with thickness, floor, ceiling, parapet"""
    m.box(x0, x1, y0, y1, -.25, .02, floor); o = sides or wall; m.box(x0, x0 + .2, y0 + .2, y1, 0, h, o); m.box(x1 - .2, x1, y0 + .2, y1, 0, h, o); m.box(x0, x1, y1 - .2, y1, 0, h, o); m.box(x0, x1, y0, y1, 3.0, 3.25, (.62, .62, .58, 1)); m.box(x0 - .02, x1 + .02, y0 - .02, y1 + .02, h - .25, h - .05, _sh(wall, .5))
    u = x0
    for a, b, c, d in sorted(holes) + [(x1, x1, 0, 0)]:
        if a > u: m.box(u, a, y0, y0 + .2, 0, h, wall)
        if b > a:
            if c > .01: m.box(a, b, y0, y0 + .2, 0, c, wall)
            m.box(a, b, y0, y0 + .2, d, h, wall)
            for p, q, r_, s in ((a, b, c, c + .07), (a, b, d - .07, d), (a, a + .07, c, d), (b - .07, b, c, d), ((a + b) / 2 - .035, (a + b) / 2 + .035, c, d)): m.box(p, q, y0 - .02, y0 + .12, max(r_, .03), s, trim)
        u = b
    for p, q, r_, s in ((x0 - .10, x1 + .10, y0 - .14, y0 + .30), (x0 - .10, x0 + .25, y0, y1), (x1 - .25, x1 + .10, y0, y1), (x0 - .10, x1 + .10, y1 - .25, y1 + .10)): m.box(p, q, r_, s, h - .06, h + .62, band[0]); m.box(p - .03, q + .03, r_ - .03, s + .03, h + .62, h + .74, band[1]); m.box(p - .02, q + .02, r_ - .02, s + .02, h - .06, h + .04, band[1])


def _pump(m, x, y, z, col, top, sides=("W", "E")):
    m.box(x - .24, x + .24, y - .48, y + .48, z, z + .16, S_RUB); m.box(x - .23, x + .23, y - .47, y + .47, z + .14, z + 1.86, col); m.box(x - .27, x + .27, y - .52, y + .52, z + 1.84, z + 2.12, top)
    for s in (-1, 1):
        a = lambda p, q: (min(x + s * p, x + s * q), max(x + s * p, x + s * q)); m.box(*a(.22, .255), y - .02, y + .38, z + 1.18, z + 1.58, (.52, .70, .90, 1)); m.box(*a(.22, .25), y - .02, y + .38, z + .78, z + 1.10, (.60, .60, .58, 1)); m.box(*a(.22, .30), y - .36, y - .20, z + .72, z + 1.02, S_RUB)
        m.tube([(x + s * .27, y - .28, z + .98), (x + s * .34, y - .30, z + .60), (x + s * .36, y - .10, z + .28), (x + s * .32, y + .22, z + .40), (x + s * .24, y + .42, z + 1.0)], .024, S_RUB, 5)


def _gas_and_go():
    ox, oy = GG_X, GG_Y; W, E, S, N = -33.5, 21.0, 23.05, 56.1; tar = _Shape("SamView_GasGo_Asphalt"); tar.box(W, E, S, N, -.24, .0, N_LOT)
    for k in range(6): tar.box(-26.2, -21.0, oy - .85 + k * 2.75, oy - .75 + k * 2.75, -.01, .014, (.55, .55, .52, 1))
    r = _rnd(8)
    for k in range(11): x, y, q = r.uniform(-30, 8), r.uniform(25.4, 41), r.uniform(.3, 1.3); tar.loft([[(x + math.cos(math.tau * j / 9) * q * s * (1 + .3 * math.sin(j * 2.1 + k)), y + math.sin(math.tau * j / 9) * q * .7 * s * (1 + .3 * math.cos(j * 1.9 + k)), z) for j in range(9)] for s, z in ((1, -.004), (.97, .006 + .001 * k))], _sh(N_LOT, r.choice((.66, .78, 1.16))))
    tar.box(ox - 16.9, ox + 3.9, oy - 10.3, oy - 1.6, -.1, .004, (.40, .40, .39, 1)); tar.box(ox - 6.1, ox + 6.1, oy - 1.55, oy + .05, -.2, .02, N_WALK); tar.box(ox - 6.1, ox + 6.1, oy - 1.62, oy - 1.50, -.1, .028, (.62, .50, .16, 1)); tar.box(-21.0, -19.1, oy - 1, N, -.2, .11, N_WALK)
    bed = (.15, .20, .12, 1)
    for x0, x1, y0, y1 in ((W, W + 2.2, S, N), (W + 2.2, -30.2, S, S + 1.8), (-21.8, -6.2, S, S + 1.8), (2.2, 9.8, S, S + 1.8), (W + 2.2, -19.1, N - 1, N), (20.0, E, S, N)): tar.box(x0, x1, y0, y1, -.2, .15, N_CURB); tar.box(x0 + .16, x1 - .16, y0 + .16, y1 - .16, .1, .17, bed)
    tar.done(smooth=0)
    h = _Shape("SamView_GasGo_Hedge")
    for k in range(15): _shrub_at(h, -21.1 + k * 1.02, S + .95, .50, .56, 120 + k)
    for k in range(6): _shrub_at(h, 2.9 + k * 1.2, S + .95, .50, .56, 140 + k)
    for x, y, q in ((-32.4, 26.1, 6.2), (-32.4, 34.1, 6.8), (-32.4, 43.5, 6.4), (-32.4, 52.1, 7.0), (6.0, 23.95, 5.8), (-27.6, 55.6, 6.0)): _tree_at(h, x, y, q, 500 + int(y), lumps=3, near=False)
    h.done(smooth=0)
    m = _Shape("SamView_GasGo_Store", (ox, oy, 0)); white, frame_, block = (.82, .84, .84, 1), (.52, .54, .56, 1), (.66, .67, .66, 1); _store_shell(m, -6.1, 6.1, -.1, 13.6, 3.55, NEX_BLUE, [(-5.55, -2.85, .55, 2.45), (-1.58, 1.58, 0, 2.38), (2.85, 5.55, .55, 2.45)], (NEX_BLUE, white), frame_, -1, (.62, .60, .56, 1), sides=block)
    for x in (-6.1, 6.1): s = -1 if x < 0 else 1; m.box(min(x, x + s * .05), max(x, x + s * .05), 0, 13.6, 0, 1.10, NEX_BLUE); m.box(min(x, x + s * .07), max(x, x + s * .07), 0, 13.6, 1.10, 1.18, white); [m.box(min(x, x + s * .10), max(x, x + s * .10), y - .2, y + .2, 0, 3.4, _sh(block, 1.06)) for y in (.3, 3.6, 6.9, 10.2, 13.3)]
    m.box(-6.1, 6.1, -1.40, -.08, 3.00, 3.10, (.80, .82, .82, 1)); m.box(-6.15, 6.15, -1.48, -1.40, 2.94, 3.80, NEX_BLUE); m.box(-6.15, -6.07, -1.40, -.1, 2.94, 3.80, NEX_BLUE); m.box(6.07, 6.15, -1.40, -.1, 2.94, 3.80, NEX_BLUE); m.box(-6.17, 6.17, -1.50, -1.47, 3.04, 3.14, white); m.box(-6.2, 6.2, -1.52, -.1, 3.78, 3.86, white)      # the overhang
    m.box(-1.8, 1.8, -1.54, -1.48, 3.26, 3.68, white); m.box(-1.45, 1.45, -1.56, -1.53, 3.36, 3.58, NEX_BLUE)                                                            # the sign box as that set has it: a navy bar on white, no words
    for x in (-4.8, -2.4, 0.0, 2.4, 4.8): m.turned((x, -.78, 2.975), (0, 0, 1), [(.15, 0), (.17, .03), (0, .035)], LAMP_COOL, 10)
    m.box(-5.9, 5.9, 8.90, 9.02, .02, 3.0, (.86, .88, .88, 1)); m.box(-5.92, -5.8, .1, 9.0, .02, 3.0, (.78, .80, .82, 1)); m.box(5.8, 5.92, .1, 9.0, .02, 3.0, (.78, .80, .82, 1)); m.box(-5.85, 5.85, .09, .13, 2.46, 3.0, (.80, .82, .84, 1))
    for i in (-1, 0, 1):
        for j in (2.5, 5.3): m.box(i * 2.4 - .9, i * 2.4 + .9, j - .2, j + .2, 2.94, 3.01, LAMP_COOL)
    for k in range(4): x = -5.1 + k * 1.3; m.box(x - .60, x + .60, 8.35, 8.93, .02, 2.35, (.16, .18, .22, 1)); m.box(x - .52, x + .52, 8.30, 8.36, .22, 2.18, (.62, .78, .84, 1)); [m.box(x - .50, x + .50, 8.26, 8.32, .30 + q * .46, .56 + q * .46, _sh(((.74, .22, .16, 1), (.20, .40, .70, 1), (.90, .74, .22, 1), (.28, .56, .32, 1))[(k + q) % 4], 1.0)) for q in range(4)]      # the drinks along the back
    for x in (-3.9, -1.4):                                                              # two gondolas of snacks
        m.box(x - .45, x + .45, 2.8, 6.6, .02, 1.35, (.70, .70, .68, 1)); [m.box(x - .48, x + .48, 2.9 + q * .46, 3.28 + q * .46, .30 + z * .42, .58 + z * .42, _sh(((.86, .34, .18, 1), (.92, .74, .22, 1), (.24, .44, .72, 1), (.36, .60, .30, 1), (.82, .80, .74, 1))[(q * 3 + z) % 5], 1.0)) for q in range(8) for z in (0, 2)]
    m.box(1.5, 5.5, 1.10, 1.70, .02, 1.00, (.42, .40, .38, 1)); m.box(1.45, 5.55, 1.05, 1.75, 1.00, 1.07, S_RUB); m.box(2.32, 2.68, 1.30, 1.70, 1.07, 1.40, (.20, .20, .22, 1)); m.box(3.75, 4.30, 1.35, 1.65, 1.07, 1.45, (.32, .34, .38, 1)); [m.box(2.0 + q * .62, 2.45 + q * .62, 8.78, 8.93, 1.45 + z * .42, 1.72 + z * .42, _sh(((.80, .78, .72, 1), (.70, .20, .16, 1), (.24, .34, .60, 1))[(q + z) % 3], 1.0)) for q in range(5) for z in range(3)]
    for x in (-1.02, 1.02, 0): m.box(x - .035, x + .035, -.12, .06, .02, 2.36, frame_)
    m.box(-1.5, 1.5, -.12, .06, 2.06, 2.14, frame_); [m.box(s * .10 - (.0 if s > 0 else .8), s * .10 + (.8 if s > 0 else 0), -.16, -.10, .98, 1.05, frame_) for s in (-1, 1)]
    for u, w, col in ((-4.75, .40, (.88, .88, .84, 1)), (3.65, .40, (.88, .74, .24, 1))): m.box(u - w / 2, u + w / 2, -.035, -.01, 1.06, 1.34, col)         # papers in the windows
    m.box(-5.35, -4.05, -.88, -.24, .02, 1.34, (.30, .32, .35, 1))                          # the propane cage, the bin, the bollards, the plant on the roof
    for q in range(4):
        for z in (.10, .71): m.turned((-5.16 + q * .31, -.86, z), (0, 0, 1), [(.10, 0), (.135, .05), (.135, .30), (.08, .38), (0, .45)], (.78, .78, .76, 1), 7)
    m.turned((-2.05, -.62, .02), (0, 0, 1), [(.24, 0), (.27, .82), (.15, .98), (0, .99)], NEX_BLUE, 10)
    for u in (-5.7, -3.4, -1.7, 1.7, 3.5, 5.7): m.turned((u, -1.30, 0), (0, 0, 1), [(.085, -.1), (.085, 1.0), (0, 1.05)], (.74, .62, .16, 1), 8)
    for u, v in ((-2.6, 5.0), (3.2, 8.6)): m.box(u - 1.05, u + 1.05, v - .8, v + .8, 3.3, 4.85, (.52, .52, .50, 1))
    m.done()
    g = _Shape("SamView_GasGo_Glass", (ox, oy, 0)); [g.box(p, q, -.03, -.01, c, d, (.60, .72, .78, .12)) for p, q, c, d in ((-5.55, -2.85, .55, 2.45), (2.85, 5.55, .55, 2.45), (-1.58, 1.58, .05, 2.38))]; g.done(smooth=0)
    c = _Shape("SamView_GasGo_Pumps", (ox, oy, 0)); cx, cy = -6.5, -6.0; body, blue = (.74, .75, .75, 1), NEX_BLUE                      # canopy, islands, eight pumps
    c.box(cx - 10.5, cx + 10.5, cy - 4.4, cy + 4.4, 4.36, 4.70, (.66, .68, .70, 1)); c.box(cx - 10.4, cx + 10.4, cy - 4.3, cy + 4.3, 4.32, 4.37, (.80, .82, .82, 1))
    for p, q, d, e in ((cx - 10.60, cx + 10.60, cy - 4.50, cy - 4.38), (cx - 10.60, cx + 10.60, cy + 4.38, cy + 4.50), (cx - 10.60, cx - 10.48, cy - 4.45, cy + 4.45), (cx + 10.48, cx + 10.60, cy - 4.45, cy + 4.45)): c.box(p, q, d, e, 4.00, 4.76, blue); c.box(p - .02, q + .02, d - .02, e + .02, 4.10, 4.20, white); c.box(p - .03, q + .03, d - .03, e + .03, 4.76, 4.82, white)
    for k in range(10): c.box(cx - 10.4 + k * 2.08, cx - 10.385 + k * 2.08, cy - 4.3, cy + 4.3, 4.305, 4.325, (.56, .58, .60, 1))         # the soffit's seams
    for i, x in enumerate((-14.0, -9.0, -4.0, 1.0)):
        c.box(x - .55, x + .55, cy - 3.65, cy + 3.65, -.1, .16, (.58, .58, .56, 1))
        for s in (-1, 1):
            c.turned((x, cy + s * 3.65, -.1), (0, 0, 1), [(.55, 0), (.55, .26), (0, .262)], (.58, .58, .56, 1), 14); c.turned((x, cy + s * 4.0, .0), (0, 0, 1), [(.32, 0), (.32, .18), (.205, .18), (.205, 1.07), (.20, 1.07), (.20, 4.33), (0, 4.34)], lambda i_, j_: (.58, .58, .56, 1) if i_ < 2 else (blue if i_ < 3 else (.68, .69, .70, 1)), 12)
            for u in (-.30, .30): c.turned((x + u, cy + s * 3.92, .1), (0, 0, 1), [(.075, 0), (.075, .95), (0, 1.0)], (.74, .62, .16, 1), 7)
        for y in (cy + 1.5, cy - 1.5): _pump(c, x, y, .16, body, blue); [c.box(x + q - .38, x + q + .38, y - .55, y + .55, 4.27, 4.33, LAMP_COOL) for q in ((0, 2.5) if i < 3 else (0,))]
        c.box(x - .20, x + .20, cy - .20, cy + .20, .16, 1.0, blue)
    c.done()
    w = _Shape("SamView_GasGo_CarWash", (ox, oy, 0)); x0, x1, y0, y1, h = 9.5, 21.5, -6.4, -2.2, 4.0; wall = (.62, .63, .63, 1); w.box(x0, x1, y0, y1, -.2, .03, (.30, .30, .32, 1)); w.box(x0 - .2, x1 + .2, y0 - .2, y1 + .2, h, h + .30, (.50, .52, .55, 1)); w.box(12.0, 14.2, -5.2, -3.6, 4.3, 5.1, (.50, .51, .51, 1))
    w.box(6.5, x1, y1 - .2, y1, 0, h, wall); w.box(6.4, x1 + .1, y1 - .28, y1 + .08, h - .02, h + .10, white); w.box(6.45, x0 - .12, y1 - .25, y1 - .18, 0, .95, NEX_BLUE); w.box(6.45, x0 - .12, y1 - .25, y1 - .18, h - .60, h - .08, NEX_BLUE)               # its north wall runs on west: the screen before the back lot
    w.box(6.95, 9.05, y1 - .28, y1 - .2, 1.20, 2.90, white); [w.box(7.05 + q * .66, 7.63 + q * .66, y1 - .30, y1 - .27, 1.32, 2.78, col) for q, col in enumerate(((.20, .38, .66, 1), (.76, .56, .16, 1), (.20, .46, .30, 1)))]
    u = x0
    for xx in (12.0, 14.6, 17.2, 19.8, None):                                                 # the long south wall and its four windows on the brushes
        q = x1 if xx is None else xx - .95; w.box(u, q, y0, y0 + .2, 0, h, wall)
        if xx is None: break
        w.box(xx - .95, xx + .95, y0, y0 + .2, 0, 1.2, wall); w.box(xx - .95, xx + .95, y0, y0 + .2, 2.7, h, wall); [w.box(p, q_, y0 - .02, y0 + .12, c_, d_, (.24, .28, .34, 1)) for p, q_, c_, d_ in ((xx - .95, xx + .95, 1.2, 1.28), (xx - .95, xx + .95, 2.62, 2.7), (xx - .95, xx - .88, 1.2, 2.7), (xx + .88, xx + .95, 1.2, 2.7), (xx - .03, xx + .03, 1.2, 2.7))]; w.box(xx - 1.0, xx + 1.0, y0 - .08, y0, 1.12, 1.20, N_CURB); u = xx + .95
    w.box(x0, x1, y0 - .05, y0 + .02, 0, .95, NEX_BLUE); w.box(x0, x1, y0 - .06, y0 + .02, .95, 1.02, white); w.box(x0 - .06, x1 + .06, y0 - .06, y0 + .02, h - .6, h - .1, NEX_BLUE); [w.box(xx - .16, xx + .16, y0 - .09, y0 + .02, 1.02, 3.4, _sh(wall, 1.08)) for xx in (10.6, 13.3, 15.9, 18.5, 21.1)]
    for x in (x0, x1 - .2): s = -1 if x == x0 else 1; X = x if s < 0 else x + .2; w.box(x, x + .2, y0 + .1, y1 - .1, 3.1, h, wall); w.box(min(X, X + s * .12), max(X, X + s * .12), y0, y1, h - .6, h, NEX_BLUE); [w.box(min(X, X + s * .10), max(X, X + s * .10), p, q, 0, h - .6, NEX_BLUE) for p, q in ((y0, y0 + .42), (y1 - .42, y1 - .19))]
    w.box(x0 + .3, x1 - .3, y1 - .24, y1 - .20, .3, .62, (.24, .38, .62, 1)); w.box(x0 + .3, x1 - .3, y1 - .26, y1 - .2, 2.86, 3.04, LAMP_COOL)
    for k, x in enumerate((12.0, 14.6)):
        for y in (y0 + .80, y1 - .80): w.turned((x, y, .1), (0, 0, 1), [(.10, 0), (.40, .1), (.47, 1.2), (.40, 2.5), (.08, 2.6), (.06, 3.9), (0, 3.9)], (.20, .36, .66, 1) if k == 0 else (.66, .20, .18, 1), 10)
    w.turned((17.2, y0 + .5, 2.4), (0, 1, 0), [(.06, 0), (.42, .05), (.44, 1.6), (.42, 3.1), (0, 3.2)], (.18, .44, .30, 1), 10); w.box(19.5, 20.1, y0 + .2, y1 - .2, 3.35, 3.75, S_IRON)
    w.box(6.75, 7.05, y0 + .20, y0 + .50, 0, 1.2, (.32, .34, .38, 1)); w.box(6.65, 7.15, y0 + .15, y0 + .55, 1.15, 1.75, NEX_BLUE); w.box(6.75, 7.05, y0 + .54, y0 + .57, 1.38, 1.62, (.42, .62, .88, 1))
    P = [(x0 - 1.3, y0 + .1, 0), (x0 - 1.3, y0 + .1, 3.3), (x0 - 1.3, y1 - .4, 3.3), (x0 - 1.3, y1 - .4, 0)]; [w.tube([P[k], P[k + 1]], .05, (.74, .62, .16, 1), 6) for k in range(3)]; w.done()
    b = _Shape("SamView_GasGo_Back"); wood = (.27, .23, .18, 1)                                      # what closes the lot: the board fence, the pylon at the corner, the lot's lamps
    for k in range(int((E + .2 - W) / 1.6)): x = W + k * 1.6; b.box(x, x + 1.57, N + .20, N + .26, -.1, 1.95, _sh(wood, .85 + .25 * (k * 7 % 5) / 4)); b.box(x - .05, x + .05, N + .12, N + .20, 0, 2.05, _sh(wood, .8))
    for k in range(17): y = 28.5 + k * 1.63; b.box(E + .20, E + .26, y, y + 1.60, -.1, 1.95, _sh(wood, .85 + .25 * (k * 5 % 4) / 3))
    px, py = -31.0, 24.9; b.box(px - 1.25, px + 1.25, py - .45, py + .45, 0, .75, (.40, .28, .22, 1)); b.box(px - 1.32, px + 1.32, py - .52, py + .52, .75, .85, N_CURB)
    for s in (-.85, .85): b.box(px + s - .13, px + s + .13, py - .13, py + .13, .85, 6.6, (.50, .52, .54, 1))
    b.box(px - 1.30, px + 1.30, py - .22, py + .22, 4.75, 6.75, NEX_BLUE); b.box(px - 1.20, px + 1.20, py - .19, py + .19, 2.35, 4.60, white); b.box(px - 1.0, px + 1.0, py - .24, py + .24, 5.35, 6.15, white); b.box(px - .78, px + .78, py - .26, py + .26, 5.55, 5.95, NEX_BLUE); [b.box(px - 1.02, px + 1.02, py - .22, py + .22, 2.52 + q * .70, 3.08 + q * .70, S_RUB) for q in range(3)]
    for q, col in enumerate(((.90, .28, .20, 1), (.34, .80, .44, 1), (.94, .70, .24, 1))): [b.box(px - .05 + d * .34, px + .20 + d * .34, py - .24, py + .24, 2.62 + q * .70, 2.98 + q * .70, col) for d in range(3)]          # the price panels: lit bars, no numbers
    for x, y, ix, iy in ((-31.9, 30.3, 1, 0), (11.0, 23.95, 0, 1), (20.5, 46.0, -1, 0), (-25.0, 55.6, 0, -1)): b.box(x - .07, x + .07, y - .07, y + .07, 0, 6.9, (.24, .26, .30, 1)); b.box(x + ix * .7 - .42, x + ix * .7 + .42, y + iy * .7 - .42, y + iy * .7 + .42, 6.82, 6.96, (.24, .26, .30, 1)); b.box(x + ix * .7 - .28, x + ix * .7 + .28, y + iy * .7 - .28, y + iy * .7 + .28, 6.79, 6.83, LAMP_COOL)
    b.done(smooth=0)
    from _props.figures import make_standing_figure
    _gather("SamView_GasGo_Clerk_NPC_Figure", lambda: make_standing_figure("SamView_Clerk_NPC", ox + 3.35, oy + 2.05, heading=math.pi, h=1.68, coat=(.18, .32, .54, 1.0), hair=(.16, .12, .10, 1.0), arms="front", z0=.02))      # "There's a woman behind the Gas & Go counter Sam has seen exactly once"


def _kwik_stop():
    """behind and beside her: the Kwik Stop's front (its own set turned to face Gallatin), its canopy and two pumps, the lot"""
    cx, y0 = -1.5, -13.2; a = _Shape("SamView_Kwik_Asphalt"); a.box(-22.0, 13.5, -26.0, 5.0, -.24, 0.0, N_LOT); r = _rnd(3)
    for k in range(16): x, y, q = r.uniform(-21, 12), r.uniform(-12, 4.6), r.uniform(.25, 1.2); a.loft([[(x + math.cos(math.tau * j / 9) * q * s * (1 + .3 * math.sin(j * 2.1 + k)), y + math.sin(math.tau * j / 9) * q * .7 * s * (1 + .3 * math.cos(j * 1.9 + k)), z) for j in range(9)] for s, z in ((1, -.004), (.97, .008))], _sh(N_LOT, r.choice((.66, .78, 1.16))))
    a.box(-8.75, -.25, 4.9, 5.80, -.24, .004, N_LOT)
    for x in (-21.0, -18.2, -15.4, -12.6, -9.8): a.box(x - .05, x + .05, -2.0, 3.3, -.01, .014, (.62, .57, .20, 1))
    for x in (-19.6, -16.8, -14.0, -11.2): a.box(x - .90, x + .90, 3.32, 3.50, -.05, .13, (.56, .55, .52, 1), .03)                            # wheel stops; her stall is the third
    for x in [cx + k * 2.8 for k in (-4, -3, -2, -1, 1, 2, 3, 4)]: a.box(x - .05, x + .05, y0 + 1.7, y0 + 6.7, -.01, .014, (.62, .57, .20, 1))
    a.box(cx - 6.9, cx + 6.9, y0 - .05, y0 + 1.6, -.2, .13, N_WALK, .03); a.done(smooth=0)
    e = _Shape("SamView_Kwik_Edge")                                                       # the strip between the lot and the walk, the corner with its sign
    for x0, x1 in ((-34.1, -8.6), (-.4, 13.5)): e.box(x0, x1, 4.95, 5.12, -.2, .15, N_CURB); e.box(x0, x1, 5.10, 5.75, -.2, .10, (.15, .20, .12, 1))
    e.box(-22.15, -22.0, -26, 4.95, -.2, .15, N_CURB); e.box(-34.1, -22.1, -26, 5.12, -.2, .09, (.15, .20, .12, 1)); e.box(13.5, 13.65, -26, 5.1, -.2, .15, N_CURB)
    for k in range(32):
        x = -33.4 + k * .80
        if k % 7 != 6 and x < -9: _shrub_at(e, x, 5.42, .36, .34 + .08 * (k % 3), k)
    for k in range(12): _shrub_at(e, .7 + k * 1.08, 5.42, .36, .34 + .08 * (k % 3), 50 + k)
    for k in range(9): _shrub_at(e, -23.1 - (k % 2) * .5, -22 + k * 2.9, .62, .75, 80 + k)
    for x in (-25.35, -24.65): e.box(x - .11, x + .11, 1.89, 2.11, -.1, 6.0, (.36, .36, .38, 1), .03)
    e.box(-26.3, -23.7, 1.80, 2.20, 5.6, 7.3, (.80, .78, .72, 1), .05); e.box(-26.15, -23.85, 1.76, 2.24, 5.75, 7.15, KWIK_RED); e.box(-26.12, -23.88, 1.74, 2.26, 5.78, 6.02, (.92, .88, .78, 1)); e.box(-25.9, -24.1, 1.5, 2.5, -.1, .42, (.34, .24, .20, 1), .04)
    lx, ly = -19.6, -3.0; e.box(lx - .30, lx + .30, ly - .30, ly + .30, -.1, .70, (.52, .51, .48, 1), .05); e.turned((lx, ly, .6), (0, 0, 1), [(.09, 0), (.065, 6.2), (0, 6.22)], (.30, .30, .32, 1), 10); e.tube([(lx, ly, 6.72), (lx + .8, ly, 6.86), (lx + 1.25, ly, 6.84)], .045, (.30, .30, .32, 1), 7); e.pad((lx + 1.6, ly, 6.82), (.80, .38, .15), (.30, .30, .32, 1), .4); e.box(lx + 1.30, lx + 1.90, ly - .13, ly + .13, 6.70, 6.76, LAMP_COOL); e.done()
    m = _Shape("SamView_Kwik_Store"); cream = (.80, .75, .64, 1); m.frame((cx, y0, 0), (-1, 0, 0), (0, -1, 0)); _store_shell(m, -6.2, 6.2, 0, 9.4, 3.3, KWIK_RED, [(-4.7, -2.3, .85, 2.25), (-1.42, 1.42, 0, 2.14), (2.3, 4.7, .85, 2.25)], (KWIK_RED, cream), (.60, .60, .58, 1), -1, (.60, .55, .46, 1))
    m.box(-6.0, 6.0, 9.12, 9.22, .02, 3.0, cream); m.box(-6.02, -5.9, .2, 9.2, .02, 3.0, cream); m.box(5.9, 6.02, .2, 9.2, .02, 3.0, cream); m.box(-5.95, 5.95, .19, .23, 2.3, 3.0, cream)
    for i in (-1, 0, 1):
        for j in (2.4, 5.6): m.box(i * 3.2 - .9, i * 3.2 + .9, j - .2, j + .2, 2.94, 3.01, (1.0, .95, .82, 1))
    for k in range(4): x = -2.4 + k * 1.6; m.box(x - .72, x + .72, 8.45, 9.13, .02, 2.45, (.20, .20, .22, 1)); m.box(x - .62, x + .62, 8.40, 8.46, .24, 2.30, (.46, .66, .78, 1)); [m.box(x - .58, x + .58, 8.36, 8.42, .32 + q * .48, .60 + q * .48, _sh(((.84, .56, .24, 1), (.70, .34, .20, 1), (.36, .44, .50, 1), (.86, .74, .46, 1))[(k + q) % 4], 1.0)) for q in range(4)]
    for y in (3.5, 5.5): m.box(-3.4, 2.4, y - .42, y + .42, .02, 1.40, (.56, .48, .36, 1)); [m.box(-3.3 + q * .57, -2.83 + q * .57, y - .46, y + .46, .28 + z * .42, .58 + z * .42, _sh(((.84, .56, .24, 1), (.70, .34, .20, 1), (.62, .28, .18, 1), (.86, .74, .46, 1), (.50, .52, .38, 1))[(q * 2 + z) % 5], 1.0)) for q in range(10) for z in (0, 2)]
    m.box(4.7, 5.35, 2.9, 7.0, .02, 1.05, (.66, .56, .38, 1)); m.box(4.62, 5.42, 2.82, 7.08, 1.05, 1.12, (.18, .14, .12, 1)); m.box(4.8, 5.2, 4.4, 4.8, 1.12, 1.46, (.20, .20, .22, 1), .02); m.box(-1.36, 1.36, -.04, .10, 2.16, 2.26, (.60, .60, .58, 1)); m.box(-1.6, 1.6, -.06, .0, 2.44, 2.86, cream); m.box(-1.3, 1.3, -.075, -.05, 2.56, 2.74, KWIK_RED)
    for u, w, z in ((-4.2, .40, 1.0), (-2.9, .36, 1.05), (2.8, .42, .98), (4.1, .34, 1.35)): m.box(u - w / 2, u + w / 2, .055, .075, z, z + w * 1.1, (.90, .87, .78, 1))
    m.box(-5.9, -4.95, -.95, -.18, .13, 1.55, (.36, .37, .40, 1), .02); m.box(5.0, 6.1, -.85, -.14, .13, 1.25, (.78, .80, .82, 1), .03); m.turned((1.9, -.55, .13), (0, 0, 1), [(.22, 0), (.24, .72), (.25, .78), (.10, .92), (0, .93)], (.28, .22, .18, 1), 12)
    for u in (-6.1, -4.4, -2.9, -1.8, 1.8, 2.9, 4.4, 6.1): m.turned((u, -1.35, 0), (0, 0, 1), [(.085, -.1), (.085, .99), (0, 1.04)], (.74, .62, .16, 1), 8)
    m.box(-3.4, -1.2, 4.6, 6.2, 3.1, 4.7, _sh(S_IRON, .8), .04); m.frame()
    # its west side, which her back window looks along: meters, a pipe, a door with a lamp, the bins in their pen
    X = cx - 6.2; m.box(X - .05, X + .01, -20.9, -19.9, .05, 2.1, (.36, .34, .32, 1)); m.box(X - .09, X, -21.02, -20.88, .05, 2.2, cream); m.box(X - .09, X, -19.92, -19.78, .05, 2.2, cream); m.box(X - .22, X, -20.6, -20.2, 2.35, 2.62, LAMP_WARM); m.box(X - .22, X, -16.4, -15.8, .9, 1.7, _sh(S_IRON, .8), .02); m.tube([(X - .09, -16.1, 1.7), (X - .09, -16.1, 3.4)], .035, _sh(S_IRON, .8), 6); m.tube([(X - .09, -18.2, .1), (X - .09, -18.2, 3.5)], .05, cream, 6); m.box(X - .02, X + .02, -22.6, -13.2, 0, .5, _sh(KWIK_RED, .55)); m.done()
    g = _Shape("SamView_Kwik_Glass"); [g.box(cx - b, cx - a, y0 - .07, y0 - .05, c, d, (.70, .72, .70, .12)) for a, b, c, d in ((-4.7, -2.3, .85, 2.25), (2.3, 4.7, .85, 2.25), (-1.42, 1.42, .05, 2.14))]; g.done(smooth=0)
    c = _Shape("SamView_Kwik_Pumps"); kx, ky = cx, .3; w = (.76, .74, .68, 1)
    c.box(kx - 7, kx + 7, ky - 4, ky + 4, 4.62, 5.20, w); c.box(kx - 6.9, kx + 6.9, ky - 3.9, ky + 3.9, 4.57, 4.63, (.86, .85, .80, 1))
    for a, b, d, f in ((kx - 7.06, kx + 7.06, ky - 4.08, ky - 3.95), (kx - 7.06, kx + 7.06, ky + 3.95, ky + 4.08), (kx - 7.08, kx - 6.95, ky - 4.05, ky + 4.05), (kx + 6.95, kx + 7.08, ky - 4.05, ky + 4.05)): c.box(a, b, d, f, 4.30, 4.92, KWIK_RED); c.box(a - .02, b + .02, d - .02, f + .02, 4.30, 4.38, (.90, .86, .76, 1))
    for k in range(14): c.box(kx - 6.9 + k, kx - 6.885 + k, ky - 3.9, ky + 3.9, 4.555, 4.575, (.60, .59, .55, 1))
    for x in (-3.5, 3.5):
        c.box(kx + x - .60, kx + x + .60, ky - 3.2, ky + 3.2, -.1, .15, (.58, .57, .52, 1), .05)
        for y in (-2.5, 2.5): c.box(kx + x - .18, kx + x + .18, ky + y - .18, ky + y + .18, .1, 4.6, _sh(w, .95), .04); c.box(kx + x - .19, kx + x + .19, ky + y - .19, ky + y + .19, .15, 1.0, KWIK_RED)
        _pump(c, kx + x, ky, .15, (.66, .62, .54, 1), KWIK_RED); c.box(kx + x - .20, kx + x + .20, ky + 1.3, ky + 1.7, .15, .95, (.24, .22, .20, 1), .03); c.turned((kx + x, ky - 1.45, .15), (0, 0, 1), [(.13, 0), (.15, .42), (.12, .42), (0, .30)], (.22, .36, .54, 1), 10)
        for y in (-1.7, 1.7): c.box(kx + (2 if x > 0 else -2) - .40, kx + (2 if x > 0 else -2) + .40, ky + y - .40, ky + y + .40, 4.53, 4.58, (1.0, .97, .86, 1))
    c.done()
    f = _Shape("SamView_Kwik_Back")                                                       # the alley: a board fence with posts and a rail, the bins' pen, cartons, a pole
    for k in range(41): x = -34.1 + k * 1.2; f.box(x, x + 1.17, -26.60, -26.54, -.1, 1.86 + .03 * (k % 3), _sh((.27, .22, .17, 1), .82 + .3 * (k * 7 % 5) / 4)); f.box(x - .05, x + .05, -26.54, -26.44, -.1, 1.92, (.20, .17, .13, 1))
    f.box(-34.1, 15, -26.52, -26.46, .45, .55, (.20, .17, .13, 1)); f.box(-34.1, 15, -26.52, -26.46, 1.45, 1.55, (.20, .17, .13, 1))
    for k in range(20): y = -26.5 + k * 1.55; f.box(13.70, 13.76, y, y + 1.52, -.1, 1.80 if y < -4 else 1.0, _sh((.27, .22, .17, 1), .82 + .3 * (k * 7 % 5) / 4))
    f.box(-15.4, -12.8, -25.4, -23.7, .05, 1.45, (.14, .26, .20, 1), .06); f.box(-15.5, -12.7, -25.5, -23.6, 1.45, 1.55, S_RUB, .02); [f.box(x, x + .12, -25.9, -23.2, 0, 1.7, (.30, .30, .30, 1)) for x in (-16.0, -12.3)]; f.box(-16.0, -12.2, -25.95, -25.8, 0, 1.7, (.30, .30, .30, 1))
    for k, (x, y, q) in enumerate(((-11.2, -24.9, .5), (-10.6, -24.7, .42), (-11.0, -24.8, .36))): f.box(x - q / 2, x + q / 2, y - q / 2, y + q / 2, 0 if k < 2 else .5, q if k < 2 else .86, (.40, .31, .21, 1), .01)
    f.done(smooth=0)


def _town_round():
    """the shops up and down Gallatin and Fifth, the dark houses behind her and past the stores, the trees, the last rooftops, the tower"""
    for nm, a in (("Fifth", (24.6, 52.6, -56.8, 2, 11, 11, 4.9, 5.6, (1,))), ("E", (16.0, 50.0, -6.0, 1, 13, 11, 4.9, 6.8, (3,))), ("NE", (49.0, 75.0, 33.5, -1, 14, 12, 4.8, 6.5, ()))): m = _Shape(f"SamView_Shops_{nm}"); _shops(m, *a[:5], depth=a[5], h=a[6], bay=a[7], lit=a[8]); m.done(smooth=0)
    m = _Shape("SamView_Office_Corner"); x0, x1, y0, y1 = -73.8, -54.8, -14.5, -.5; plas, sill = (.44, .42, .38, 1), (.56, .54, .50, 1)               # the two-storey office across Fifth, its windows dark but two
    m.box(-56.8, -50.2, 23.6, 53, -.2, .03, N_LOT); [m.box(-55.2, -51.0, 26 + k * 2.8, 26.1 + k * 2.8, .0, .045, (.52, .52, .50, 1)) for k in range(9)]; m.box(x0, x1, y0, y1, -.1, 7.2, plas); m.box(x0 - .15, x1 + .15, y0 - .15, y1 + .15, 3.45, 3.65, sill); m.box(x0 - .2, x1 + .2, y0 - .2, y1 + .2, 7.2, 7.6, sill); m.box(x0 + 5, x0 + 8, y0 + 5, y0 + 8, 7.6, 9.0, _sh(S_IRON, .55)); m.box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, -.1, .5, _sh(plas, .7))
    for z in (0, 3.6):
        for i in range(8):
            x = x0 + 1.4 + i * 2.2; on = (i, z) in ((5, 3.6),)
            if z or i != 6: m.box(x, x + 1.4, y1 - .02, y1 + .04, z + 1.0, z + 2.8, LAMP_WARM if on else N_GLASS); m.box(x - .08, x + 1.48, y1 - .02, y1 + .10, z + .86, z + 1.0, sill); m.box(x + .67, x + .73, y1 - .02, y1 + .07, z + 1.0, z + 2.8, sill)
            else: m.box(x - .2, x + 1.7, y1 - .02, y1 + .05, 0, 2.5, N_GLASS); m.box(x - .4, x + 1.9, y1 - .02, y1 + 1.3, 2.6, 2.8, sill); m.box(x + .72, x + .80, y1 - .02, y1 + .09, 0, 2.5, sill)
        for i in range(5): y = y0 + 1.4 + i * 2.6; m.box(x1 - .02, x1 + .04, y, y + 1.6, z + 1.0, z + 2.8, (.80, .84, .82, 1) if (i, z) == (1, 0) else N_GLASS); m.box(x1 - .02, x1 + .10, y - .08, y + 1.68, z + .86, z + 1.0, sill); m.box(x1 - .02, x1 + .07, y + .77, y + .83, z + 1.0, z + 2.8, sill)
    for y in (y0 + .3, y1 - .3): m.box(x1 - .02, x1 + .12, y - .3, y + .3, 0, 7.2, _sh(plas, 1.12))
    m.box(13.8, 52, -6.0, 5.5, -.2, .0, N_LOT); [m.box(17 + k * 2.8, 17.1 + k * 2.8, -4.9, -.2, -.01, .014, (.52, .52, .50, 1)) for k in range(11)]; m.done(smooth=0)
    m = _Shape("SamView_Shops_Lube")                                                       # the tire and lube shop past the car wash (the Gas & Go's set has it): roll-up doors, a red band
    m.box(25, 41, 38.5, 48.5, -.1, 5.2, (.40, .38, .34, 1)); m.box(24.9, 41.1, 38.36, 38.52, 4.1, 5.05, (.40, .12, .10, 1)); m.box(24.8, 41.2, 38.3, 48.7, 5.2, 5.35, (.46, .45, .42, 1)); m.box(24.93, 25.02, 38.5, 48.5, 0, 1.1, (.30, .19, .15, 1)); m.box(24.93, 25.02, 38.5, 48.5, 4.2, 4.9, (.40, .12, .10, 1))
    for y in (40.5, 43.5, 46.5): m.box(24.94, 25.02, y - .8, y + .8, 1.6, 2.9, (.50, .49, .45, 1)); m.box(24.91, 25.02, y - .7, y + .7, 1.7, 2.8, N_GLASS)
    for k in range(3):
        x = 27.5 + k * 5.0; m.box(x - 1.95, x + 1.95, 38.40, 38.52, 0, 3.35, (.52, .50, .46, 1)); [m.box(x - 1.80, x + 1.80, 38.34, 38.42, .06 + r_ * .53, .54 + r_ * .53, (.44, .45, .46, 1)) for r_ in range(6)]; m.box(x - .5, x + .5, 38.32, 38.36, 1.72, 2.02, N_GLASS); m.box(x - .13, x + .13, 38.1, 38.4, 3.62, 3.80, LAMP_WARM if k == 1 else (.30, .28, .24, 1))
    m.box(21.4, 46.5, 23.1, 54.5, -.2, -.004, N_LOT)
    for k in range(4): m.turned((24.2, 45.7 + k * .72, 0), (0, 0, 1), [(.20, 0), (.34, .02), (.34, .84), (.20, .86), (0, .87)], S_RUB, 12)
    m.done(smooth=0)
    h = _Shape("SamView_Homes_Near"); pi = math.pi                                                # backs toward the alley behind the Kwik Stop; across Fifth; behind the Gas & Go
    for k, (x, y, a) in enumerate([(-58 + i * 17.5, -40 + (i % 2) * 1.2, 0) for i in range(7)] + [(-31 + i * 17.5, 69.5 + (i % 2) * 1.5, pi) for i in range(4)]): _home(h, x, y, a, 100 + k)
    for k, (x, y) in enumerate(((-66, 70), (-84, 66), (-88, 34), (58, 68))): _home(h, x, y, pi, 160 + k, near=False)
    h.done(smooth=0)
    f = _Shape("SamView_Homes_Far"); n = 0
    for y, a, x0, x1, st in ((-76, pi, -100, 80, 20), (-112, 0, -100, 90, 24), (108, 0, -100, 90, 20), (142, pi, -100, 100, 25)):
        x = x0
        while x < x1:
            if not X_W0 - 9 < x < X_W1 + 9: _home(f, x, y + (n % 3), a, 200 + n, near=False)
            x += st; n += 1
    f.done(smooth=0)
    t = _Shape("SamView_Tree_Row_Near"); r = _rnd(21); spots = [(-28.6, -9.0, 7.6), (-28.2, -20.0, 8.8), (15.8, -9.0, 7.8), (15.6, -20, 8.6), (-21, -30, 8.5), (-5, -31, 9.4), (9, -30, 8.0), (-50.2, -9, 7.5), (-49.6, 38, 7.2), (-49.8, 57, 8.4), (23.4, 58, 9.6), (-20, 62, 9.8), (-3, 63, 9.0), (-52, -30, 9.0)]
    for k, (x, y, q) in enumerate(spots): _tree_at(t, x, y, q, 300 + k)
    t.done(smooth=0)
    t = _Shape("SamView_Tree_Row_Far")
    for k in range(38):
        a = k * 2.399; d = r.uniform(62, 118); x, y = -14 + math.cos(a) * d, 5 + math.sin(a) * d
        if (abs(y - 14.5) < 30 and abs(x) < 118 or 23 < y < 64 and -36 < x < 24) or X_W0 - 8 < x < X_W1 + 8: continue
        _tree_at(t, x, y, r.uniform(8, 11.5), 400 + k, _sh(N_LEAF, .85), trunk=d < 90, lumps=2, near=False)
    for k in range(84):                                                              # the wooded edge of town, all the way round, in two depths
        a = math.tau * k / 84 + r.uniform(-.02, .02); d = (178, 225)[k % 2] + r.uniform(-10, 10); x, y = -14 + math.cos(a) * d, 5 + math.sin(a) * d; q = r.uniform(10, 14); n = 6
        t.loft([[(x + math.cos(math.tau * j / n) * q * s * r.uniform(.8, 1.2), y + math.sin(math.tau * j / n) * q * s * r.uniform(.8, 1.2), z * q * .92) for j in range(n)] for z, s in ((-.05, .9), (.42, 1.05), (.80, .66), (1.0, .16))], _sh(N_LEAF, (.72, .58)[k % 2] * r.uniform(.9, 1.15)))
    R = [[(-14 + math.cos(math.tau * k / 48) * d, 5 + math.sin(math.tau * k / 48) * d, z * (1 + .22 * math.sin(k * 1.9) + .14 * math.sin(k * 4.7))) for k in range(49)] for d, z in ((262, -1), (260, 6.5), (268, 9.0))]
    t.shell(R, [[(x * 1.03, y * 1.03, z - .3) for x, y, z in q] for q in R], lambda i, j: _sh(N_LEAF, .50 + .05 * (j % 3)), N_LEAF, N_LEAF); t.done(smooth=0)
    w = _Shape("SamView_Tower"); x, y, H = -236.0, 34.0, 18.9; steel = (.46, .48, .50, 1)                 # the Harmony Creek tower at Gallatin's end, sixty-two feet, too far to read
    for k in range(6): a = math.tau * k / 6; w.tube([(x + math.cos(a) * 5.4, y + math.sin(a) * 5.4, 0), (x + math.cos(a) * 3.9, y + math.sin(a) * 3.9, 12.4)], .20, steel, 6); b = math.tau * (k + 1) / 6; w.tube([(x + math.cos(a) * 4.7, y + math.sin(a) * 4.7, 6), (x + math.cos(b) * 4.7, y + math.sin(b) * 4.7, 6)], .10, steel, 5)
    w.turned((x, y, 0), (0, 0, 1), [(.6, 0), (.6, 11.8), (3.0, 12.2), (4.6, 13.4), (4.8, 15.6), (4.6, 16.8), (3.0, 18.2), (0, H)], lambda i, j: steel if i != 3 else (.30, .38, .52, 1), 18); w.pad((x, y, H + .1), (.3, .3, .3), (.95, .16, .10, 1), 1.0); w.done()
    from _props import stage_kit_b as KB
    def cars():
        for k, (x, y, a, c) in enumerate(((3.9, .3, 0.0, (.20, .26, .34, 1)), (-24.4, 36.8, 0.0, (.30, .13, .12, 1)), (-23.6, 45.2, -math.pi / 2, (.26, .27, .29, 1)), (-53.2, 33.0, math.pi / 2, (.20, .22, .26, 1)))): KB.car(f"SamView_Parked_{k}", x, y, 0.0, a, c, L=4.6, lamps=False)
    _gather("SamView_Parked_Cars", cars)


def build_sams_street_night_2026_12():
    """draft 9: what stands round the car at night; see the top of this part"""
    if not _blender(): return
    for f in (_street_ground, _gas_and_go, _kwik_stop, _town_round): f()


def main():
    clear_scene()
    build_ground()
    build_truck_exterior()
    build_cab_shell()
    build_dash()
    build_seats()
    build_turnout_furniture()
    build_scrub()
    build_horizon()
    build_draft4_2026_09()
    build_altima_2026_10()
    build_corolla_2026_10()
    build_civic_2026_12()
    build_miller_truck_2026_12()
    build_judgement_day_2026_10()
    build_sams_corolla_night_2026_12()
    build_sams_street_night_2026_12()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/vehicle_cab.glb"))
    print(f"\n[build_vehicle_cab] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
