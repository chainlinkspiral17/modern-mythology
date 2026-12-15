#!/usr/bin/env python3
"""weather_light_scan.py — a rig's weather is a claim (pass 577, 2026-12-06).

Lena's apartment was lit as a sunny morning — a golden key, an orange glow
at the kitchen window — through a week the text calls "gray with the
rain-light, the same gray it had been every morning of the last week".
Nothing gated it: the rig was sound, the markers aimed, the frames clean.

For every scene segment (a chapter's lines in one view) that NAMES RAIN
more often than sun, this lists the view's daylight key — the strongest
DirectionalLight3D the view keeps — when that key is warm (red well over
blue). It is a REPORT, not a gate: a storm at night under a sodium lamp is
warm and right, and one passing mention of last week's rain does not make
a scene wet. Read the lines before relighting.

    python3 godot/tools/audit/weather_light_scan.py            # the candidates
    python3 godot/tools/audit/weather_light_scan.py --all      # every rain-named segment
    python3 godot/tools/audit/weather_light_scan.py --min 2    # at least 2 rain lines
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B3D = os.path.join(GODOT, "scripts", "vn", "Background3D.gd")

RAIN = re.compile(r"\b(rain|raining|rained|rain-light|drizzle|downpour|overcast|storm)\b", re.I)
SUN = re.compile(r"\b(sun|sunlight|sunny|sunlit|sunshine)\b", re.I)
WARM = 0.20     # (red - blue) x energy of the key above which it reads as sun


def view_tables():
    src = open(B3D, encoding="utf-8").read()
    groups = {}
    head = src[:src.index("CAMERA_PRESETS")] if "CAMERA_PRESETS" in src else src
    for m in re.finditer(r'\t"(\w+)": \[([^\]]*)\],', head):
        groups[m.group(1)] = re.findall(r'"(\w+)"', m.group(2))
    presets = {}
    for m in re.finditer(r'\n\t"(\w+)": \{\n(.*?)\n\t\},', src, re.S):
        sc = re.search(r'"scene": "res://scenes/locales/(\w+)\.tscn"', m.group(2))
        if sc:
            presets[m.group(1)] = sc.group(1)
    return groups, presets


def directionals(tscn):
    path = os.path.join(GODOT, "scenes", "locales", tscn + ".tscn")
    if not os.path.exists(path):
        return []
    s = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\[node name="([^"]+)" type="DirectionalLight3D"[^\]]*\](.*?)(?=\n\[|\Z)', s, re.S):
        col = re.search(r"light_color = Color\(([^)]+)\)", m.group(2))
        en = re.search(r"light_energy = ([\d.]+)", m.group(2))
        c = [float(x) for x in col.group(1).split(",")][:3] if col else [1.0, 1.0, 1.0]
        out.append((m.group(1), c, float(en.group(1)) if en else 1.0))
    return out


def keeps(name, view, groups):
    tags = name.split("__")[1:]
    return not tags or any(t == view or view in groups.get(t, []) for t in tags)


def main():
    show_all = "--all" in sys.argv
    need = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 1
    groups, presets = view_tables()
    rows = []
    for f in sorted(glob.glob(os.path.join(GODOT, "resources", "scenes", "vol*", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        nodes = d["nodes"] if isinstance(d, dict) else d
        cur, seg = None, {}
        for i, n in enumerate(nodes):
            if not isinstance(n, dict):
                continue
            if n.get("t") == "bg":
                src = str(n.get("src") or "")
                cur = src[3:] if src.startswith("3d:") else None
            text = n.get("text") or ""
            mv = re.search(r"\[view:(\w+)\]", text)
            if mv:
                cur = mv.group(1)
            if not cur or not text:
                continue
            plain = re.sub(r"\[[^\]]*\]", "", text)
            s = seg.setdefault(cur, {"rain": [], "sun": [], "n": 0, "moods": set()})
            s["n"] += 1
            s["moods"].update(re.findall(r"\[mood:(\w+)\]", text))
            if RAIN.search(plain):
                s["rain"].append(i)
            if SUN.search(plain):
                s["sun"].append(i)
        for view, s in seg.items():
            if view not in presets or len(s["rain"]) < need:
                continue
            lights = [l for l in directionals(presets[view]) if keeps(l[0], view, groups)]
            if not lights:
                continue
            key = max(lights, key=lambda l: l[2])
            warm = (key[1][0] - key[1][2]) * key[2]
            rows.append((warm, os.path.basename(f)[:-5], view, s, key))
    rows.sort(key=lambda r: -r[0])
    shown = 0
    for warm, chapter, view, s, key in rows:
        if not show_all and (warm <= WARM or len(s["rain"]) <= len(s["sun"])):
            continue
        shown += 1
        print("%-28s %-34s rain %2d · sun %2d · of %3d  key %-26s (%.2f, %.2f, %.2f) x %.2f  %s  lines %s"
              % (chapter[:28], view[:34], len(s["rain"]), len(s["sun"]), s["n"], key[0][:26],
                 key[1][0], key[1][1], key[1][2], key[2], ",".join(sorted(s["moods"])) or "-",
                 ",".join(str(i) for i in s["rain"][:6])))
    print("\nweather_light_scan · %d segment(s) name rain · %d under a warm daylight key (a report: read the lines)"
          % (len(rows), shown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
