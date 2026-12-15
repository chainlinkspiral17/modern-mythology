#!/usr/bin/env python3
"""clock_light_scan.py — the hour a scene states against the sky it renders under (pass 593, 2026-12-07).

El Rancho is in two chapters, "at four-oh-six AM" and "at ten forty-two PM",
and rendered at noon in both: the set's suns had no `metadata/daylight` for
the chapters' `mood:night` to dim, and a mood never changes a sky. Three
render batches showed it before it was read as a finding.

For every scene segment (a chapter's lines in one view) whose lines STATE A
NIGHT HOUR (nine PM to five AM, or "midnight"), this lists the view when it
would still render as day:
  - its sky (the preset's `env` sky_top, else the scene's own) is bright, or
  - it keeps a DirectionalLight3D that no night mood can dim (no
    `metadata/daylight`, not stripped by the preset).
It is a REPORT, not a gate: a line can remember another hour ("at one in
the morning, before he had lain down"), and a windowless room has no sky to
be wrong. Read the lines before relighting.

`--mood` is the surer reading: the segments the CHAPTER ITSELF plays under a
night mood (`[mood:night]` and its kin — DAYLIGHT_BY_MOOD 0 in MoodCycler)
in a view that would still render as day. There the author has already said
it is night; only the set has not heard.

    python3 godot/tools/audit/clock_light_scan.py --mood     # night mood, day view (read these first)
    python3 godot/tools/audit/clock_light_scan.py            # the candidates
    python3 godot/tools/audit/clock_light_scan.py --all      # every segment that states a night hour
    python3 godot/tools/audit/clock_light_scan.py --min 2    # at least 2 night-hour lines
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B3D = os.path.join(GODOT, "scripts", "vn", "Background3D.gd")

HOURS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
         "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
_H = "|".join(HOURS)
# "four-oh-six AM", "ten forty-two PM", "one fifty-six AM", "nine PM", "10:42 PM", "two in the morning"
SPELLED = re.compile(r"\b(%s)(?:[- ](?:oh[- ])?[a-z]+(?:[- ][a-z]+)?)?\s+(AM|PM|a\.m\.|p\.m\.)(?![a-z])" % _H, re.I)
DIGITS = re.compile(r"\b(\d{1,2})(?::\d\d)?\s*(AM|PM|a\.m\.|p\.m\.)(?![a-z])", re.I)
MORNING = re.compile(r"\b(%s)(?:[- ][a-z]+)? in the morning\b" % _H, re.I)
AT_NIGHT = re.compile(r"\b(%s)(?:[- ][a-z]+)? at night\b" % _H, re.I)
MIDNIGHT = re.compile(r"\bmidnight\b", re.I)
NIGHT_NAME = re.compile(r"night|late|dusk|evening|dark|midnight|after|vigil|blackout")
NIGHT_MOODS = {"night", "midnight", "3_47_am", "candlelight_low", "liminal_night", "sodium_streetlamp",
               "convenience_night", "tv_glow_blue"}     # MoodCycler.DAYLIGHT_BY_MOOD == 0
BRIGHT_SKY = 0.25       # luminance of the sky's top above which it reads as day
SUN_ENERGY = 0.60       # summed energy of the undimmable directionals above which the room is sunlit


def night_hours(text):
    """The night hours a line states, as 24 h integers."""
    out = []
    for m in list(SPELLED.finditer(text)) + list(DIGITS.finditer(text)):
        w = m.group(1).lower()
        h = HOURS.get(w) if w in HOURS else int(w)
        if not 1 <= h <= 12:
            continue
        pm = m.group(2).lower().startswith("p")
        out.append(h % 12 + (12 if pm else 0))
    for m in MORNING.finditer(text):
        out.append(HOURS[m.group(1).lower()] % 12)
    for m in AT_NIGHT.finditer(text):
        out.append(HOURS[m.group(1).lower()] % 12 + 12)
    if MIDNIGHT.search(text):
        out.append(0)
    return [h for h in out if h >= 21 or h < 5]


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def view_tables():
    src = open(B3D, encoding="utf-8").read()
    groups = {}
    head = src[:src.index("CAMERA_PRESETS")] if "CAMERA_PRESETS" in src else src
    for m in re.finditer(r'\t"(\w+)": \[([^\]]*)\],', head):
        groups[m.group(1)] = re.findall(r'"(\w+)"', m.group(2))
    presets = {}
    for m in re.finditer(r'\n\t"(\w+)": \{\n(.*?)\n\t\},', src, re.S):
        body = m.group(2)
        sc = re.search(r'"scene": "res://scenes/locales/(\w+)\.tscn"', body)
        if not sc:
            continue
        sky = re.search(r'"sky_top": Color\(([^)]+)\)', body)
        strip = re.search(r'"strip":\s*\[([^\]]*)\]', body)
        presets[m.group(1)] = {
            "scene": sc.group(1),
            "sky": [float(x) for x in sky.group(1).split(",")][:3] if sky else None,
            "strip": re.findall(r'"([^"]+)"', strip.group(1)) if strip else [],
        }
    return groups, presets


_SCENES = {}


def scene(tscn):
    if tscn in _SCENES:
        return _SCENES[tscn]
    path = os.path.join(GODOT, "scenes", "locales", tscn + ".tscn")
    info = {"sky": None, "suns": []}
    if os.path.exists(path):
        s = open(path, encoding="utf-8").read()
        sky = re.search(r"sky_top_color = Color\(([^)]+)\)", s)
        if sky:
            info["sky"] = [float(x) for x in sky.group(1).split(",")][:3]
        for m in re.finditer(r'\[node name="([^"]+)" type="DirectionalLight3D"[^\]]*\](.*?)(?=\n\[|\Z)', s, re.S):
            en = re.search(r"light_energy = ([\d.]+)", m.group(2))
            info["suns"].append((m.group(1), float(en.group(1)) if en else 1.0,
                                 "metadata/daylight" in m.group(2) or "metadata/nightlight" in m.group(2)))
    _SCENES[tscn] = info
    return info


def keeps(name, view, groups, strip):
    if any(name.startswith(p) for p in strip):
        return False
    tags = name.split("__")[1:]
    return not tags or any(t == view or view in groups.get(t, []) for t in tags)


def main():
    show_all = "--all" in sys.argv
    by_mood = "--mood" in sys.argv
    need = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else (3 if by_mood else 1)
    groups, presets = view_tables()
    rows = []
    for f in sorted(glob.glob(os.path.join(GODOT, "resources", "scenes", "vol*", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        nodes = d["nodes"] if isinstance(d, dict) else d
        cur, seg, mood = None, {}, ""
        for i, n in enumerate(nodes):
            if not isinstance(n, dict):
                continue
            if n.get("t") == "bg":
                src = str(n.get("src") or "")
                cur = src[3:] if src.startswith("3d:") else None
            text = n.get("text") or ""
            mv = re.search(r"\[view:(\w+)", text)
            if mv:
                cur = mv.group(1)
            mm = re.findall(r"\[mood:(\w+)\]", text)
            if mm:
                mood = mm[-1]
            if not cur or not text:
                continue
            s = seg.setdefault(cur, {"night": [], "n": 0})
            s["n"] += 1
            if by_mood:
                if mood in NIGHT_MOODS:
                    s["night"].append((i, mood))
                continue
            hrs = night_hours(re.sub(r"\[[^\]]*\]", "", text))
            if hrs:
                s["night"].append((i, hrs[0]))
        for view, s in seg.items():
            if view not in presets or len(s["night"]) < need:
                continue
            p = presets[view]
            sc = scene(p["scene"])
            sky = p["sky"] or sc["sky"]
            suns = [(nm, en) for nm, en, tagged in sc["suns"] if not tagged and keeps(nm, view, groups, p["strip"])]
            sun_e = sum(en for _, en in suns)
            day_sky = sky is not None and lum(sky) > BRIGHT_SKY
            rows.append((len(s["night"]), os.path.basename(f)[:-5], view, s, sky, day_sky, sun_e, suns))
    rows.sort(key=lambda r: (-r[0], r[1]))
    shown = 0
    for cnt, chapter, view, s, sky, day_sky, sun_e, suns in rows:
        flagged = (day_sky or sun_e >= SUN_ENERGY) and not NIGHT_NAME.search(view)
        if not show_all and not flagged:
            continue
        shown += 1
        print("%-26s %-34s night-hour lines %2d of %3d  sky %s  undimmable suns %.2f (%s)  lines %s"
              % (chapter[:26], view[:34], cnt, s["n"],
                 ("%.2f%s" % (lum(sky), " DAY" if day_sky else "")) if sky else "none",
                 sun_e, ",".join(nm for nm, _ in suns)[:40] or "-",
                 (("%s from %d" % (s["night"][0][1], s["night"][0][0])) if by_mood
                  else ",".join("%d@%02dh" % (i, h) for i, h in s["night"][:5]))))
    print("\nclock_light_scan · %d segment(s) %s · %d in a view that would render as day (a report: read the lines)"
          % (len(rows), "play under a night mood" if by_mood else "state a night hour", shown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
