#!/usr/bin/env python3
"""vehicle_paint_audit.py — a named vehicle is ONE vehicle in every set (pass 602, 2026-12-07).

Finn's Toyota was built five times in five sets by five passes: grey-green
twice, red twice, beige once. Tem's brown wagon was a green sedan at the
bakery. Sam's Corolla, both Civics and BT's Altima each had two paints. A cut
from the porch to the cab changed the truck's colour, and no gate saw it:
every copy was right for its own frame.

OWNED lists each named vehicle once — its paint, its body, and every
`make_car` (builder, part name) that is a copy of it. This gate reads the
builders and fails when a copy's paint or body differs, or when a
`make_car` whose name matches a WATCH word (Toyota, Corolla, Civic, Altima,
Wagon ...) is not in the table: a new copy must be declared, with the
paint the others have. The colours are Claude's unless the text gives one
(BT's Altima: "a 2017, beige"); change one here and its builders together.

    python3 godot/tools/audit/vehicle_paint_audit.py
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOC = os.path.normpath(os.path.join(HERE, "..", "blender", "locales"))

# owner: (paint, body, {(builder, part), ...})
OWNED = {
    "Finn's Toyota (vol7: \"an older Toyota that had belonged to Finn's grandfather\")": (
        (0.44, 0.48, 0.42), "pickup",
        {("cabin_interior", "Toyota_Truck"), ("board_lords_interior", "Toyota_Truck"),
         ("hans_bakery_back_kitchen", "Pickup_Toyota"), ("cape_perpetua_overlook", "Pickup_Truck"),
         ("lena_apartment", "Hemlock_Truck")}),
    "Tem's wagon (vol7: \"the small Toyota wagon that had been her grandfather's\")": (
        (0.48, 0.36, 0.26), "wagon",
        {("cabin_interior", "Station_Wagon"), ("hans_bakery_back_kitchen", "Station_Wagon"), ("cedar_tower", "Tem_Wagon"),
         ("highway_101", "Tem_Wagon")}),
    "Sam's Corolla (vol6)": (
        (0.60, 0.64, 0.68), "sedan",
        {("meadowlark_circle", "Corolla"), ("meadowlark_circle", "Home_Corolla"), ("nexcorp_gas_go", "Corolla")}),
    "Ben's truck (vol6 ch5-ch7: \"The Green Pickup\")": (
        (0.22, 0.34, 0.24), "pickup",
        {("henderson_porch_front", "BenTruck"), ("henderson_garage", "Ben_Truck"), ("meadowlark_circle", "Ben_Truck"),
         ("meadowlark_circle", "Home_Ben_Truck"),
         ("kowalski_backyard", "Driveway_Ben_Truck__kb_ch7")}),
    "Ben's Civic (vol6 ch13 on)": (
        (0.42, 0.46, 0.52), "sedan",
        {("kowalski_backyard", "Driveway_Civic"), ("school_field_evening", "Civic")}),
    "Jesse's Civic (vol6)": (
        (0.34, 0.36, 0.40), "hatch",
        {("nate_garage", "Civic"), ("new_auburn_road", "Civic")}),
    "BT's Altima (vol6 ch16: \"a 2017, beige\")": (
        (0.72, 0.64, 0.52), "sedan",
        {("el_rancho_taqueria", "BT_Altima"), ("centro_grocery_aisle", "Beige_Altima")}),
    "Judgement Day (vol5)": (
        (0.40, 0.18, 0.16), "sedan",
        {("wagner_home", "JD"), ("club_street", "Judgement_Day"), ("pharmacy", "Purg_Judgement_Day"),
         ("houston_bayou", "{tag}_Judgement_Day")}),
}
# the same paints where a builder holds them as constants (the cab views)
CONSTS = {
    ("cabin_road", "FINN_RED"): (0.44, 0.48, 0.42),
    ("vehicle_cab", "COROLLA"): (0.60, 0.64, 0.68),
    ("vehicle_cab", "TRUCK_GREEN"): (0.22, 0.34, 0.24),
    ("vehicle_cab", "CIVIC"): (0.42, 0.46, 0.52),
    ("vehicle_cab", "BEIGE"): (0.72, 0.64, 0.52),
    ("houston_bayou", "MAROON"): (0.40, 0.18, 0.16),
}
WATCH = re.compile(r"toyota|corolla|civic|altima|judgement|(?<![a-z])jd(?![a-z])|tem_wagon|ben_?truck|finn", re.I)
# another person's car that a WATCH word also names
NOT_OWNED = {("roberts_kitchen", "StationWagon")}
CALL = re.compile(r'make_car\(\s*f?"([^"]+)"\s*,(.*)')
TUP = re.compile(r"\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*[0-9.]+\s*\)")


def body_of(rest):
    for kw in ("pickup", "wagon", "hatch"):
        if re.search(kw + r"\s*=\s*True", rest):
            return kw
    return "sedan"


def main():
    where = {}
    for owner, (_, _, copies) in OWNED.items():
        for c in copies:
            where[c] = owner
    seen, bad = set(), []
    names = {}
    for path in sorted(glob.glob(os.path.join(LOC, "build_*.py"))):
        b = os.path.basename(path)[6:-3]
        src = open(path, encoding="utf-8").read()
        for (bb, const), want in CONSTS.items():
            if bb != b:
                continue
            m = re.search(r"^%s\s*=\s*\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)" % const, src, re.M)
            if not m:
                bad.append("%s: the constant %s is gone (vehicle_paint_audit.CONSTS names it)" % (b, const))
            elif any(abs(float(m.group(i + 1)) - want[i]) > 0.006 for i in range(3)):
                bad.append("%s: %s = (%s, %s, %s), the table has %s" % (b, const, m.group(1), m.group(2), m.group(3), want))
        for line in src.split("\n"):
            m = CALL.search(line)
            if not m:
                continue
            name, rest = m.group(1), m.group(2)
            key = (b, name)
            names[key] = line.strip()
            t = TUP.search(rest)
            if key in where:
                seen.add(key)
                paint, body, _ = OWNED[where[key]]
                if t is None:
                    continue        # painted from a variable: its constant is checked above, or it is read by hand
                got = tuple(float(t.group(i + 1)) for i in range(3))
                if any(abs(got[i] - paint[i]) > 0.006 for i in range(3)):
                    bad.append("%s · %s is %s — %s is %s" % (b, name, got, where[key], paint))
                if body_of(rest) != body:
                    bad.append("%s · %s is a %s — %s is a %s" % (b, name, body_of(rest), where[key], body))
            elif WATCH.search(name) and key not in NOT_OWNED:
                bad.append("%s · %s is not in the table: whose is it? (add it to OWNED with that owner's paint, or to NOT_OWNED)" % (b, name))
    for key, owner in sorted(where.items()):
        if key not in seen:
            bad.append("%s · %s (%s) is declared and no builder makes it" % (key[0], key[1], owner))
    for line in bad:
        print("PAINT   " + line)
    print("vehicle_paint_audit · %d named vehicle(s) · %d cop%s read · %d finding(s)"
          % (len(OWNED), len(seen), "y" if len(seen) == 1 else "ies", len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
