#!/usr/bin/env python3
"""Marker-aim audit — does each shot marker actually SEE its object?

Born 2026-08-19, the day a hand-authored wave of insert markers
shipped with INVERTED YAW: the miller_kitchen phone marker faced
+Z while the phone hung at −Z — the "phone insert" framed the
opposite wall. VnDirector applies `cam.global_transform =
marker.global_transform` and a Godot camera looks down its −Z, so
a marker's pose is a camera pose, and aim errors are invisible
until someone renders the shot on the Deck.

For every locale tscn with vn_shot markers, this audit:
  1. records the builder's geometry (same recorder as the overlap
     audit) and converts blender → godot (gx, gy, gz = bx, bz, −by);
  2. parses each marker's position + rotation (YXZ euler, Godot's
     order) and computes its forward = R @ (0, 0, −1);
  3. for shot_insert_<id> / shot_closeup_<id>, finds geometry whose
     name matches the id (shot_marker_audit's SYNONYMS) and checks
     the NEAREST match sits inside the camera's forward cone;
  4. for markers with no nameable object (establish variants,
     abstract ids), checks that ANY geometry is in the cone — the
     preset-vantage rule at marker scale.

A marker whose named object exists but sits OUTSIDE the cone is a
MISAIM and fails the suite. Nonzero exit on any misaim.

Usage:
    python3 godot/tools/audit/marker_aim_audit.py            # all
    python3 godot/tools/audit/marker_aim_audit.py <locale>…  # some
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prop_overlap_audit as P  # record_builder + audit stubs
from shot_marker_audit import SYNONYMS, EXCLUDE

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LOCALES_TSCN = os.path.join(ROOT, "scenes", "locales")


def _person_cues():
    """(2026-10-29) A CLOSEUP of a person frames the person, not the things
    named for them: closeup_lena matched Lena_Phone_Screen once floor-wear
    decals stopped counting. First names from the character index, plus
    the vol 7 cast the index does not carry."""
    names = {"lena", "lily", "kai", "margit", "andy", "erica", "natalie", "jimmy", "douglas", "maya", "hal"}
    try:
        import json
        with open(os.path.join(ROOT, "resources", "characters", "_index.json")) as f:
            for c in json.load(f).get("characters", []):
                cid = c.get("id", "") if isinstance(c, dict) else str(c)
                if cid:
                    names.add(cid.split("_")[0].lower())
    except (OSError, ValueError):
        pass
    return names


PERSON_CUES = _person_cues()
BUILDERS = os.path.join(ROOT, "tools", "blender", "locales")

CONE_DEG = 38.0        # half-angle · insert lenses are tight but a
                       # named object should be near frame center
NEAR_MAX = 40.0        # an insert subject more than 40m out is a miss
ANY_CONE_DEG = 55.0    # abstract markers: anything in a wide cone
# (2026-10-28) an INSERT frames its thing: within this of the axis. The 38°
# cone passed 223 inserts whose object sat on the edge of a 35° lens or, once
# the director lifted the frame above the reading box, under the words.
# marker_reaim.py --tight fixes them (TIGHT_DEG 6; this gate leaves 2° slack).
INSERT_TIGHT_DEG = 8.0
# Insert cues whose subject genuinely does not exist in that locale's
# geometry (the story object lives in a sibling scene). Reported as
# WARN, not a failure — build the prop or re-home the cue to clear it.
KNOWN_UNRESOLVED = {
    ("cabin_road", "shot_insert_crow"): "the crow is a cabin_interior hero prop; cabin_road's cue reads the sky",
    ("desert_route", "shot_insert_roll__utah_highway_day"): "vol3 ch7: the children's rolls of quarters ride inside the Voyager, which has no interior; the cue frames the van from close behind (2026-10-30: text_focus_pass had sent it to the motel's bedroll, 400 m off)",
    ("smolvud_jetty", "shot_insert_drone"): "vol7 ch2: the drones are docked and the sky over Smolvud is empty — the cue reads the sky",
    ("caldwell_radio_room_night", "shot_insert_hands"): "ch2: her grandmother's hand on hers, on the bed in the dark — the cue reads the bed",
    ("vehicle_cab", "shot_insert_five__vehicle_cab_altima"): "ch16 Dawn: \"for the first time in five weeks\" — an abstract cue; the marker reads the Altima's dash",
    ("vehicle_cab", "shot_insert_five__vehicle_cab_altima_night"): "ch16 Dawn: \"for the first time in five weeks\" — an abstract cue; the marker reads the Altima's dash",
    # (pass 450) it "aimed" at the Peugeot only while view_tags could not read the builder's group
    # table and took the car for part of every view; the car is on the truck here
    ("kwik_stop", "shot_insert_lot__kwik_stop_towed"): "vol6 ch15: after the tow the frame holds the Peugeot's EMPTY corner of the lot — the cue reads the absence",
    ("kwik_stop", "shot_insert_lot__kwik_stop_after"): "vol6 ch15 n275: the same empty corner, once they have watched it go (pass 668)",
}

MARKER_RE = re.compile(
    r'\[node name="(shot_[\w]+)"[^\]]*groups=\["vn_shot"\][^\]]*\]'
    r'(.*?)(?=\n\[|\Z)', re.S)
TR_RE = re.compile(r'transform = Transform3D\(([^)]+)\)')
ROT_RE = re.compile(r'rotation = Vector3\(([^)]+)\)')
POS_RE = re.compile(r'position = Vector3\(([^)]+)\)')
FOV_RE = re.compile(r'metadata/fov = ([\d.]+)')
CAMEL_RE = re.compile(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])')


def yxz_forward(rx, ry, rz):
    """Godot YXZ euler → the camera's forward (-Z) in world space."""
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    # R = Ry @ Rx @ Rz ; forward = R @ (0, 0, -1)
    # Column-major expansion of R applied to (0,0,-1):
    fx = -(sy * cx)
    fy = sx
    fz = -(cy * cx)
    return (fx, fy, fz)


def parse_markers(tscn_path):
    src = open(tscn_path).read()
    out = []
    for m in MARKER_RE.finditer(src):
        name, body = m.group(1), m.group(2)
        # Both marker forms count (2026-09-07): `transform = Transform3D`
        # and `position = Vector3` (+ optional `rotation`). 198 of the
        # repo's 589 vn_shot markers were position-form and INVISIBLE
        # to this audit and to marker_reaim — the diner's clock insert
        # faced 180° from the clock for weeks with a green audit.
        tm = TR_RE.search(body)
        pm = POS_RE.search(body)
        if tm:
            vals = [float(v) for v in tm.group(1).split(",")]
            pos = tuple(vals[9:12])
        elif pm:
            pos = tuple(float(v) for v in pm.group(1).split(","))
        else:
            continue
        rot = (0.0, 0.0, 0.0)
        rm = ROT_RE.search(body)
        if rm:
            rot = tuple(float(v) for v in rm.group(1).split(","))
        out.append((name, pos, rot))
    return out


def parse_marker_fovs(tscn_path):
    fovs = {}
    src = open(tscn_path).read()
    for m in MARKER_RE.finditer(src):
        fm = FOV_RE.search(m.group(2))
        fovs[m.group(1)] = float(fm.group(1)) if fm else 42.0
    return fovs


_STUBS_READY = False


def geometry_godot(locale):
    # record_builder alone leaves the composite _props modules
    # un-stubbed — install_stubs() is what executes the whitelist
    # for real. Skipping it silently records ~nothing but the
    # builder's own make_box calls (this audit's first run saw 71
    # of cabin_road's objects and zero drones).
    global _STUBS_READY
    if not _STUBS_READY:
        P.A.install_stubs()
        _STUBS_READY = True
    path = os.path.join(BUILDERS, "build_%s.py" % locale)
    if not os.path.exists(path):
        # A second scene over the same glb (tideline_survey_second →
        # tideline_survey.glb, 2026-09-03): resolve the builder through
        # the tscn's glb reference instead of the scene's basename, or
        # the scene's markers are invisible to aim + reaim.
        tscn = os.path.join(ROOT, "scenes", "locales", "%s.tscn" % locale)
        if os.path.exists(tscn):
            gm = re.search(r'path="res://assets/3d/locales/(\w+)\.glb"', open(tscn).read())
            if gm:
                path = os.path.join(BUILDERS, "build_%s.py" % gm.group(1))
    if not os.path.exists(path):
        return None
    boxes, err = P.record_builder(path)
    if boxes is None:
        return None
    out = []
    # BOXES rows are (name, CENTER, half_sizes) — not (lo, hi).
    # Averaging center with half_sizes halved every coordinate and
    # this audit's first verdicts were computed against a world at
    # 50% scale. Blender center → godot: (x, z, −y).
    for name, center, _half in boxes:
        out.append((name, (center[0], center[2], -center[1])))
    return out


# (pass 428) legs and feet too, as the note below always said: Lena's kitchen
# table's four feet on the floor dragged its subject 0.6 m down (pass 426)
SUPPORT_WORDS = {"pole", "poles", "post", "posts", "pylon", "bracket", "brackets", "pedestal", "footing",
                 "leg", "legs", "foot", "feet"}


def matches_for(cue_id, geo):
    stems = [s for s in SYNONYMS.get(cue_id, []) + [cue_id, cue_id.rstrip("s")]
             if len(s) >= 3]
    # Single words match name PARTS exactly ("crow" must not match
    # "Crown"); multi-word stems (pot_roast) match the flattened name.
    words = {s for s in stems if "_" not in s}
    # (pass 450) a stem that ENDS in "_" names a name PART: "win_" is Win_LR,
    # Win_W_FrameB, Facade_LitWin. Flattened to "win" and matched as a
    # substring it was also WinChair, Twine_Knot, WB_Drawing — the Kwik
    # Stop's two window inserts and the bakery's were re-aimed 38 degrees
    # down onto chair backs by it, and passed.
    words |= {s[:-1] for s in stems if s.endswith("_") and "_" not in s[:-1]}
    flats = {s.replace("_", "") for s in stems if "_" in s and not s.endswith("_")}
    hits = []
    excl = [e for e in EXCLUDE.get(cue_id, [])]
    for name, pos in geo:
        # (2026-10-29) floor-wear decals (make_traffic_wear) are named for
        # the path they mark — Wear_Sofa_Bed_Seg1 is a scuff on the floor,
        # not the sofa; the text pass aimed an insert at one.
        if name.startswith("Wear_") or "_Wear_" in name:
            continue
        # (pass 435) a view tag (`__<view or group>`) names where the part is,
        # not what it is: `Ford_Truck_Taillight__cabin_porch_day_roy` matched the
        # `roy` close-up and every part tagged `__cab_crow_t` matched "crow"
        base = name.split("__")[0]
        if excl:
            low_parts = CAMEL_RE.sub("_", base).lower().split("_")
            if any(p == e for p in low_parts for e in excl):
                continue
        # CamelCase parts split too: "WallClock_Face" → wall, clock,
        # face — "clock" must find the clock (2026-09-07).
        parts = CAMEL_RE.sub("_", base).lower().split("_")
        flat = base.lower().replace("_", "")
        if any(p == w or p == w + "s" for p in parts for w in words) or \
                any(f in flat for f in flats):
            hits.append((name, pos))
    # (2026-11-08) a thing's SUPPORT is not the thing: the Missing Link's
    # sign insert aimed at Sign_Pole — nearest the lens, "sign" in its name
    # — eight degrees up, the sign itself out of the top of the frame, and
    # passed. When a cue's matches include the thing itself, its poles,
    # posts, legs, bases and brackets are not the subject.
    def _support(nm):
        low = CAMEL_RE.sub("_", nm).lower().split("_")
        return any(p in SUPPORT_WORDS for p in low) and not any(p in words for p in low if p in SUPPORT_WORDS)
    body = [h for h in hits if not _support(h[0])]
    return body if body else hits


def cluster_radius(dist):
    """How wide a 'subject' is at a given lens distance: a shelf of
    bowls 0.6 m away is one bowl; a truck 8 m away is the truck."""
    return max(0.15, min(1.6, 0.6 * dist))


def subject_target(hits, pos):
    """The ONE target every marker tool aims at, tests and judges
    (2026-09-07): the matching part nearest the lens, widened to the
    cluster of same-cue parts within cluster_radius(distance) of it.
    Returns (anchor_name, centroid)."""
    nearest = min(hits, key=lambda h: sum((a - b) ** 2 for a, b in zip(h[1], pos)))
    d = sum((a - b) ** 2 for a, b in zip(nearest[1], pos)) ** 0.5
    r = cluster_radius(d)
    near = [h[1] for h in hits if sum((a - b) ** 2 for a, b in zip(h[1], nearest[1])) ** 0.5 < r]
    return nearest[0], tuple(sum(p[i] for p in near) / len(near) for i in range(3))


def best_subject(hits, pos, fwd):
    """The audit's SUBJECT: subject_target() (the part nearest the lens,
    widened to its cluster) unless a different same-cue cluster within
    NEAR_MAX sits closer to the axis (two windows in a room: the one the
    camera faces is the subject). Returns (name, centroid, angle, dist).
    Shared with marker_reaim --tight (2026-10-29) — re-aiming at the part
    nearest the lens turned graustark's wall insert to the next wall."""
    best_name, cen = subject_target(hits, pos)
    ang, dist = angle_to(pos, fwd, cen)
    for h in hits:
        a1, d1 = angle_to(pos, fwd, h[1])
        if d1 > NEAR_MAX or a1 >= ang:
            continue
        r = cluster_radius(d1)
        near = [g[1] for g in hits if sum((a - b) ** 2 for a, b in zip(g[1], h[1])) ** 0.5 < r]
        c2 = tuple(sum(p[i] for p in near) / len(near) for i in range(3))
        a2, d2 = angle_to(pos, fwd, c2)
        if a2 < ang:
            ang, dist, best_name, cen = a2, d2, h[0], c2
    return best_name, cen, ang, dist


def in_view(name, view):
    """(pass 373) Is the part `name` in the view `view`? A part tagged
    `__<preset>[__<preset>…]` (or with a view group, pass 374) exists only
    in those views, and a view's `strip` prefixes leave it (Background3D).
    A marker's subject is a part of ITS view: the office's `closeup petra`
    was judged against a mug that stands in the alley only in the two crowd
    views of vol 7 ch20."""
    import view_tags
    return view_tags.in_view(name, view)


def in_plain_view(name, marker, marker_names):
    """A PLAIN marker serves every view of its scene that has no
    `<marker>__<view>` of its own, so a part tagged for such a view can be
    its subject (the stockroom's `smear` exists in the one view that cues
    it); a part whose every view overrides the marker cannot."""
    import view_tags
    owners = view_tags.owners(name)
    return owners is None or any((marker + "__" + o) not in marker_names for o in owners)


def angle_to(pos, fwd, target):
    dx = target[0] - pos[0]
    dy = target[1] - pos[1]
    dz = target[2] - pos[2]
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    if d < 1e-6:
        return 0.0, 0.0
    dot = (dx * fwd[0] + dy * fwd[1] + dz * fwd[2]) / d
    dot = max(-1.0, min(1.0, dot))
    return math.degrees(math.acos(dot)), d


def main():
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    misaims = []
    checked = 0
    for fn in sorted(os.listdir(LOCALES_TSCN)):
        if not fn.endswith(".tscn"):
            continue
        locale = fn[:-5]
        if only and locale not in only:
            continue
        markers = parse_markers(os.path.join(LOCALES_TSCN, fn))
        if not markers:
            continue
        geo = geometry_godot(locale)
        if not geo:
            continue
        marker_names = {mk[0] for mk in markers}
        for name, pos, rot in markers:
            fwd = yxz_forward(*rot)
            m = re.match(r"shot_(insert|closeup)_(\w+)$", name)
            checked += 1
            if m:
                # `shot_closeup_person__salty_tome_alley` is the alley's
                # person frame; the subject is still "person"
                cue_id = m.group(2).split("__")[0]
                hits = matches_for(cue_id, geo)
                # (pass 373) only the parts of this marker's view
                if "__" in m.group(2):
                    view = m.group(2).split("__", 1)[1]
                    hits = [h for h in hits if in_view(h[0], view)]
                else:
                    hits = [h for h in hits if in_plain_view(h[0], name, marker_names)]
                if m.group(1) == "closeup" and cue_id in PERSON_CUES:
                    # her things are not her (Lena_Phone_Screen)
                    hits = []
                if m.group(1) == "closeup":
                    # (pass 376) a face frame's subject stands in front of it: a
                    # part of that name across town is someone else (the frog's
                    # closeup "aimed" at the frog shop's owner, 438 m away, once
                    # the stubs recorded Graustark's street people)
                    hits = [h for h in hits
                            if sum((a - b) ** 2 for a, b in zip(h[1], pos)) ** 0.5 <= 30.0]
                if "__" in m.group(2):
                    # A per-preset marker frames its preset's AREA. The
                    # ruins' `child` frame is a face at the ruins; the
                    # only geometry called child in graustark is a
                    # crawdad-hole figure 272 m away in the cemetery,
                    # which is not its subject. Geometry beyond the area
                    # is not a candidate; none left means the subject is
                    # a character, as for any unmatched cue.
                    hits = [h for h in hits
                            if sum((a - b) ** 2 for a, b in zip(h[1], pos)) ** 0.5 <= 30.0]
                if hits:
                    # The SUBJECT is the shared subject_target() — the part
                    # nearest the lens widened to its cluster — unless a
                    # different same-cue cluster within NEAR_MAX sits
                    # closer to the axis (two windows in a room: the one
                    # the camera faces is the subject).
                    best_name, _cen, ang, dist = best_subject(hits, pos, fwd)
                    best = (best_name, None)
                    if ang > CONE_DEG or dist > NEAR_MAX:
                        misaims.append((locale, name, best[0], ang, dist))
                    elif m.group(1) == "insert" and ang > INSERT_TIGHT_DEG:
                        misaims.append((locale, name, best[0] + " (off-centre: marker_reaim.py --tight)", ang, dist))
                    continue
                if m.group(1) == "insert" and (locale, name) in KNOWN_UNRESOLVED:
                    print("WARN    %-26s %-28s %s" % (locale, name, KNOWN_UNRESOLVED[(locale, name)]))
                    continue
                if m.group(1) == "insert":
                    # An INSERT names an object. If no geometry answers
                    # to the name, the fallback below ("anything in a
                    # wide cone") would pass a camera pointed at a blank
                    # wall — the clock insert did exactly that. Report
                    # it; fix the SYNONYMS table or the builder's names.
                    misaims.append((locale, name, "(no geometry named %s)" % cue_id, 998.0, 0.0))
                    continue
            # No nameable object — anything in a wide cone counts.
            in_cone = 0
            for _gn, gp in geo:
                ang, dist = angle_to(pos, fwd, gp)
                if ang <= ANY_CONE_DEG and dist <= 150.0:
                    in_cone += 1
            if in_cone < 3:
                misaims.append((locale, name, "(anything)", 999.0, 0.0))

    print("marker_aim_audit · %d marker(s) checked" % checked)
    if misaims:
        for locale, name, target, ang, dist in misaims:
            if ang >= 999.0:
                print("MISAIM  %-26s %-28s sees nothing at all" % (locale, name))
            elif ang >= 998.0:
                print("MISAIM  %-26s %-28s %s" % (locale, name, target))
            else:
                print("MISAIM  %-26s %-28s → %s is %.0f° off axis (%.1fm)" %
                      (locale, name, target, ang, dist))
        print("%d misaimed marker(s)" % len(misaims))
        sys.exit(1)
    print("0 misaims: every marker sees its subject")


if __name__ == "__main__":
    main()
