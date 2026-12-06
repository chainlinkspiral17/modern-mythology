#!/usr/bin/env python3
"""single_scene_station_scan.py — a hero station built for one scene is in
every scene that shares the room (pass 580-581, 2026-12-06).

Maya's lifted floorboard, with its envelope and photograph, lay open in all
ten scenes that play in her room; only one chapter lifts it. Sam's written
list, Diego's letter, the Hendersons' contact prints were the same fault.
Nothing gated it: each prop was sound and its one cue aimed.

This lists the candidates: an insert frame (`shot_insert_<x>`) that exactly
ONE chapter cues, in a set at least MIN_SCENES chapters use, whose subject
parts are also there in the views the OTHER chapters play in — untagged,
and not removed by those views' `strip` lists. It is a REPORT, not a gate: a clock, a
window or a fridge is cued once and is furniture. Read the scene; if the
thing exists only in that scene's story, twin the view (view_twin.py) and
tag the parts and the frame to the twin.

    python3 godot/tools/audit/single_scene_station_scan.py [--min 4] [locale…]
"""
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B3D = os.path.join(GODOT, "scripts", "vn", "Background3D.gd")
CUE = re.compile(r"\[shot:insert (\w+)~?\]")


def tables():
    src = open(B3D, encoding="utf-8").read()
    head = src[:src.index("CAMERA_PRESETS")] if "CAMERA_PRESETS" in src else src
    groups = {m.group(1): re.findall(r'"(\w+)"', m.group(2)) for m in re.finditer(r'\t"(\w+)": \[([^\]]*)\],', head)}
    presets, strips = {}, {}
    for m in re.finditer(r'\n\t"(\w+)": \{\n(.*?)\n\t\},', src, re.S):
        sc = re.search(r'"scene": "res://scenes/locales/(\w+)\.tscn"', m.group(2))
        if sc:
            presets[m.group(1)] = sc.group(1)
            st = re.search(r'"strip": \[([^\]]*)\]', m.group(2))
            strips[m.group(1)] = re.findall(r'"([^"]+)"', st.group(1)) if st else []
    return groups, presets, strips


def in_view(name, view, groups, strips):
    if any(name.startswith(p) for p in strips.get(view, [])):
        return False
    tags = name.split("__")[1:]
    return not tags or any(t == view or view in groups.get(t, []) for t in tags)


def main():
    need = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 4
    only = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    groups, presets, strips = tables()
    cues = collections.defaultdict(lambda: collections.defaultdict(set))    # tscn → word → {chapter}
    views_of = collections.defaultdict(lambda: collections.defaultdict(set))  # tscn → chapter → {view}
    for f in sorted(glob.glob(os.path.join(GODOT, "resources", "scenes", "vol*", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        ch, cur = os.path.basename(f)[:-5], None
        for n in (d["nodes"] if isinstance(d, dict) else d):
            if not isinstance(n, dict):
                continue
            if n.get("t") == "bg":
                s = str(n.get("src") or "")
                cur = s[3:] if s.startswith("3d:") else None
            text = n.get("text") or ""
            mv = re.search(r"\[view:(\w+)", text)
            if mv:
                cur = mv.group(1)
            if cur in presets:
                views_of[presets[cur]][ch].add(cur)
                for w in CUE.findall(text):
                    cues[presets[cur]][w].add(ch)
    import prop_overlap_audit as P
    import vantage_obstruction_audit as VO
    P.A.install_stubs()
    rows = []
    for tscn, words in sorted(cues.items()):
        if (only and tscn not in only) or len(views_of[tscn]) < need:
            continue
        tpath = os.path.join(GODOT, "scenes", "locales", tscn + ".tscn")
        if not os.path.exists(tpath):
            continue
        src = open(tpath, encoding="utf-8").read()
        gm = re.search(r'path="res://assets/3d/locales/(\w+)\.glb"', src)
        try:
            names = sorted({b[0] for b in VO.boxes_for(gm.group(1) if gm else tscn)})
        except Exception:
            continue
        for w, chs in sorted(words.items()):
            if len(chs) != 1:
                continue
            ch = next(iter(chs))
            # the views OTHER chapters play in — the cueing chapter's own
            # view counts when another chapter shares it (Maya's room: one
            # view, ten scenes)
            others = sorted(set().union(*[vs for c, vs in views_of[tscn].items() if c != ch] or [set()]))
            if not others:
                continue
            rx = re.compile(r"(^|_)%s(_|$)" % re.escape(w), re.I)
            parts = [n for n in names if rx.search(n.split("__")[0])]
            loose = [n for n in parts if any(in_view(n, v, groups, strips) for v in others)]
            if loose:
                rows.append((len(views_of[tscn]), tscn, w, ch, len(loose), loose[:4]))
    rows.sort(key=lambda r: (-r[0], r[1], r[2]))
    for k, tscn, w, ch, nl, ex in rows:
        print("%3d scenes  %-26s insert %-16s only %-26s %2d part(s) in other views: %s" % (k, tscn[:26], w[:16], ch[:26], nl, ", ".join(ex)))
    print("\nsingle_scene_station_scan · %d candidate(s) (a report: read the scene)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
