"""One-shot: the locale tscn for houston_tower_plaza (draft 1, pass 797, 2026-12-19).

Same contract as make_honolulu_highrise_tscn_2026_10_28.py. A humid
Houston Saturday at ten in the morning: the sun high in the east-south-
east over the plaza and across the tower's south front, a pale sky fill,
the haze; inside, the lobby's downlights, the wash on the elevator bank,
the canopy's downlights over the entry and the desk's own light. Then the
shot markers are appended. Run with plain python3 from the repo root.
"""
import os, sys, math
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
from _props.make_locale_tscn import write_locale_tscn

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "..", "..", "..", "scenes", "locales"))
I = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {}, {}, {})"


def c(r, g, b):
    return "Color({}, {}, {}, 1)".format(r, g, b)


def toward(tx, ty, tz, ox, oy, oz):
    """A directional light's transform whose -Z travels AWAY from the
    Godot-space direction (tx, ty, tz) that points at the sun. Basis
    written row-major, as the .tscn reads it."""
    n = math.sqrt(tx * tx + ty * ty + tz * tz)
    z = (tx / n, ty / n, tz / n)
    up = (0.0, 1.0, 0.0)
    x = (up[1] * z[2] - up[2] * z[1], up[2] * z[0] - up[0] * z[2], up[0] * z[1] - up[1] * z[0])
    xn = math.sqrt(sum(v * v for v in x))
    x = tuple(v / xn for v in x)
    y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0])
    rows = ((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2]))
    vals = [round(v, 4) for r in rows for v in r] + [ox, oy, oz]
    return "Transform3D(" + ", ".join(str(v) for v in vals) + ")"


def g(bx, by, bz):
    """blender (x, y, z) -> godot (x, z, -y)"""
    return (bx, bz, -by)


lights = [
    # ten AM, the sun east-south-east and ~50 degrees up (godot: +x east, +z south)
    ("Sun", "DirectionalLight3D", toward(0.55, 0.77, 0.33, 0, 40, 10), c(1.0, 0.95, 0.86), 1.25),
    # the humid sky over the plaza, from the north-west, cool
    ("SkyFill", "DirectionalLight3D", toward(-0.45, 0.70, -0.55, 0, 30, -10), c(0.76, 0.84, 0.94), 0.38),
]
# the lobby's downlights (a 3 x 2 grid of the 5 x 3 fixtures on the ceiling)
for i, bx in enumerate((-10.0, 0.0, 10.0)):
    for j, by in enumerate((2.0, 13.0)):
        lights.append(("Lobby_Downlight_%d_%d" % (i, j), "OmniLight3D", I.format(*g(bx, by, 7.4)), c(1.0, 0.93, 0.80), 0.55, {"omni_range": 9.0}))
lights.append(("Elevator_Bank_Wash", "OmniLight3D", I.format(*g(0.0, 16.6, 3.8)), c(1.0, 0.90, 0.74), 0.55, {"omni_range": 9.0}))
lights.append(("Desk_Light", "OmniLight3D", I.format(*g(0.0, 10.2, 2.1)), c(1.0, 0.92, 0.78), 0.35, {"omni_range": 4.0}))
lights.append(("Canopy_Downlight", "OmniLight3D", I.format(*g(0.0, -2.6, 3.9)), c(1.0, 0.94, 0.82), 0.30, {"omni_range": 5.5}))

CFG = {
    # VOL 5 ch 11 Justice: the high-rise three blocks back (build_houston_tower_plaza.py)
    "out_path": os.path.join(ROOT, "houston_tower_plaza.tscn"),
    "uid": "uid://houston_tower_plaza_v1",
    "root_node": "HoustonTowerPlaza",
    "glb": "res://assets/3d/locales/houston_tower_plaza.glb",
    "env": {"bg": (0.66, 0.76, 0.86, 1), "amb": (0.86, 0.86, 0.84, 1),
            "amb_e": 0.70, "fog": (0.84, 0.86, 0.86, 1), "fog_e": 0.35,
            "fog_d": 0.0028, "sat": 0.96, "glow_i": 0.6, "glow_b": 0.12},
    "shader": {"warm": (0.98, 0.93, 0.82, 1), "bg": (0.08, 0.08, 0.08, 1),
               "neon_edge": (0.80, 0.76, 0.66, 1), "neon_lo": (0.28, 0.26, 0.24, 1),
               "neon_hi": (0.08, 0.08, 0.08, 1), "lim_tint": (0.72, 0.70, 0.62, 1)},
    "lights": lights,
    "mood_strata": ["raw", "memory_warm", "noir", "lithograph", "silent_film_18"],
}


def aim(cam, tgt):
    """(pitch, yaw) for a camera at godot `cam` looking at godot `tgt`."""
    dx, dy, dz = tgt[0] - cam[0], tgt[1] - cam[1], tgt[2] - cam[2]
    return (math.atan2(dy, math.hypot(dx, dz)), math.atan2(-dx, -dz))


# (name, godot position, godot target, fov, why)
MARKERS = [
    ("shot_establish", g(-6.0, -16.0, 1.7), g(3.0, -2.0, 3.6), 58.0,
     "the plaza from its south-west: the glass front, the entry and its east pier with the no smoking sign, the "
     "urn, the tower going up (vol5 ch20 n180, Anna out \"into the Houston morning\")"),
    # the lobby preset's own wide (a plain shot_establish_b would join the
    # plaza's establishing rotation: VnDirector._rotation_marker)
    ("shot_establish__houston_tower_lobby", g(-5.0, 12.0, 1.65), g(2.0, -12.0, 1.4), 62.0,
     "\"In the lobby of the high-rise three blocks back, an older man in a charcoal suit ... watched a young Houston "
     "designer cross the plaza\" (vol5 ch11 n142): from beside the desk, out through the glass front to the plaza"),
    ("shot_insert_urn", g(4.7, -7.5, 1.45), g(5.6, -6.4, 0.86), 40.0,
     "\"He stubbed the cigarette out.\" (n146): the urn out on the plaza, its sand and its butts"),
    ("shot_insert_elevator", g(0.2, 15.2, 1.7), g(1.5, 17.95, 2.75), 44.0,
     "\"Mr. D. Dean rode up to nine-fifteen.\" (n147): a door of the bank and its lit indicator"),
]


def main():
    path = write_locale_tscn(CFG)
    blk = []
    for nm, pos, tgt, fov, why in MARKERS:
        pitch, yaw = aim(pos, tgt)
        blk += ["", "; " + why,
                '[node name="%s" type="Marker3D" parent="." groups=["vn_shot"]]' % nm,
                "position = Vector3(%.3f, %.3f, %.3f)" % pos,
                "rotation = Vector3(%.4f, %.4f, 0.0)" % (pitch, yaw),
                "metadata/fov = %.1f" % fov]
    with open(path, "a") as f:
        f.write("\n".join(blk) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
