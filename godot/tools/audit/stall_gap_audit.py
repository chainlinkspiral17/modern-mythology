#!/usr/bin/env python3
"""stall_gap_audit.py — parked cars stand a door's swing apart (pass 800, 2026-12-20).

The user, on the Centro lot: "Parking spaces too tight." Its stalls were
2.7 m on centre and the cars stood 0.9 m apart, door to door. Every other
geometry gate passed it, because nothing clipped and nothing floated. A
scan over every set found the same row in nine town lots (harmony_terrain's
shared lot helper), the big box lot, the Pit Stop's three (the stripes ran
under the cars), the Cape Perpetua pullout and the vol 4 garage.

This reads every set's recorded boxes (the gates' own recorder,
vantage_obstruction_audit.boxes_for) for car bodies, the `<car>_Body` part
_props.vehicles.make_car writes, or any `_Body` of a car's size (3.6-6.5 m
long, 1.4-2.4 m wide, low). It flags two cars that are parallel, side by
side (their centres within 2 m along their length) and less than GAP_MIN
apart: a stall of 3.0 m (ten feet, CLAUDE.md "build BIG") leaves 1.2 m
beside a 1.8 m car.

    python3 godot/tools/audit/stall_gap_audit.py [locale …]

Gate at zero. A pair that stands close ON PURPOSE (a car nosed in beside a
tow truck's deck, a lot the prose crowds) goes in DELIBERATE with its line.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prop_overlap_audit as P
import vantage_obstruction_audit as VO

BUILDERS = os.path.normpath(os.path.join(HERE, "..", "blender", "locales"))
GAP_MIN = 1.10           # metres between two parked cars, side to side
SIDE_BY_SIDE = 2.0       # their centres this close along their length
# (locale, body name, body name) → why
DELIBERATE = {}


def cars(boxes):
    out = []
    for b in boxes:
        name, c, h = b[0], b[1], b[2]
        if not name.endswith("_Body"):
            continue
        length, width = 2.0 * max(h[0], h[1]), 2.0 * min(h[0], h[1])
        if 3.6 <= length <= 6.5 and 1.4 <= width <= 2.4 and c[2] < 2.5:
            out.append((name, c, h))
    return out


def tight_pairs(boxes):
    cs = cars(boxes)
    found = []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            (na, ca, ha), (nb, cb, hb) = cs[i], cs[j]
            along_y = ha[1] > ha[0]
            if along_y != (hb[1] > hb[0]):
                continue        # not parallel
            if abs(ca[2] - cb[2]) > 0.6:
                continue        # another level (a deck, a ramp)
            if along_y:
                gap, lon = abs(ca[0] - cb[0]) - ha[0] - hb[0], abs(ca[1] - cb[1])
            else:
                gap, lon = abs(ca[1] - cb[1]) - ha[1] - hb[1], abs(ca[0] - cb[0])
            if lon < SIDE_BY_SIDE and -0.3 < gap < GAP_MIN:
                found.append((na, nb, gap))
    return found


def main():
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    P.A.install_stubs()
    total, sets = 0, 0
    for path in sorted(glob.glob(os.path.join(BUILDERS, "build_*.py"))):
        locale = os.path.basename(path)[6:-3]
        if only and locale not in only:
            continue
        boxes = VO.boxes_for(locale)
        if not boxes:
            continue
        sets += 1
        for na, nb, gap in tight_pairs(boxes):
            if (locale, na, nb) in DELIBERATE or (locale, nb, na) in DELIBERATE:
                continue
            total += 1
            print("TIGHT  %-26s %-34s %-34s %.2f m apart" % (locale, na, nb, gap))
    print("stall_gap_audit · %d set(s) · %d pair(s) of parked cars under %.2f m apart" % (sets, total, GAP_MIN))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
