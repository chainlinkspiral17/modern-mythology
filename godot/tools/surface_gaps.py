#!/usr/bin/env python3
"""surface_gaps.py — the surface kit's biggest bare parts, by area (pass 799).

Reads every built locale GLB (godot/assets/3d/locales/*.glb), classifies each
part exactly as SurfaceKit does (through surface_kit_names_audit.classify),
and lists the parts no class picks, largest face area first, summed per part
kind (digits folded). Parts that are SUPPOSED to be bare are skipped by name
(sky, water, glass, vehicles, signage, people, far bands, decals). A report,
not a gate: the kit's next draft starts from the top of this list.

    python3 godot/tools/surface_gaps.py            # top 60 across all sets
    python3 godot/tools/surface_gaps.py 30 diner   # top 30 in one set

Room remaps (`rooms`) and the board-floor rule (a _Slab with a _Stock
sibling) are not applied here; the coverage view (MM_SURFACE_DEBUG=1) is the
ground truth for one frame.
"""
import collections
import glob
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "audit"))
import surface_kit_names_audit as A  # noqa: E402

SKIP = re.compile(
    r"Far|Sky|Horizon|Cloud|Water|Sea_|Surf|Glass|Car|Truck|Pickup|Sedan|Wagon|Van|Bus|"
    r"Altima|Civic|Toyota|Peugeot|Buick|Mural|Book|Wear|Glow|Light|Lamp|Sign|Window|Win|"
    r"Neon|Tide|Moon|Fog|Haze|Mist|Stock|Stripe|Puddle|Rain|Seam|Screen|Gleam|Sun|Star|"
    r"Shadow|Stain|NPC|Figure|Person|Wire|Cable|Line|Canal|Bayou|Backdrop|Poster|Flyer|"
    r"Label|Text|Photo|Art|Picture|Frame|Mirror|Dash|Hull|Boat|Sail|Wake|Smoke|Steam|"
    r"Flame|Fire|Ember|Void|Hero|Forest_Band|Swell|Ripple|Sheen|Surge|Veh|Fx_", re.I)


def _glb_json(path):
    b = open(path, "rb").read()
    ln = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + ln])


def gaps(kit, only=None):
    rows = []
    for f in sorted(glob.glob(os.path.join(HERE, "..", "assets", "3d", "locales", "*.glb"))):
        room = os.path.basename(f)[:-4]
        if only and room != only:
            continue
        j = _glb_json(f)
        acc = j["accessors"]
        area = collections.Counter()
        count = collections.Counter()
        for n in j["nodes"]:
            if "mesh" not in n:
                continue
            nm = n.get("name", "").split("__")[0]
            if SKIP.search(nm) or A.classify(kit, nm):
                continue
            a = acc[j["meshes"][n["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
            sc = n.get("scale", [1, 1, 1])
            d = sorted((abs((a["max"][i] - a["min"][i]) * sc[i]) for i in range(3)), reverse=True)
            k = re.sub(r"_?[+-]?\d+", "#", nm)
            area[k] += d[0] * d[1]
            count[k] += 1
        rows += [(v, room, k, count[k]) for k, v in area.items()]
    return sorted(rows, reverse=True)


def main():
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    only = sys.argv[2] if len(sys.argv) > 2 else None
    kit = json.load(open(A.KIT))
    rows = gaps(kit, only)
    print(f"surface_gaps · {len(rows)} bare part kind(s) · largest {min(top, len(rows))}:")
    for v, room, k, c in rows[:top]:
        print(f"{v:9.0f} m2 {c:4d}x  {room:26s} {k}")


if __name__ == "__main__":
    main()
