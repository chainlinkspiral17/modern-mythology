#!/usr/bin/env python3
"""hero_art_priority.py — which placeholder pictures to generate first (pass 805).

The user generates the pictures; Claude lists them (CLAUDE.md, 2026-10-27).
786 roster pictures are still placeholders, and the render-reads keep
meeting the same ones: the cabin's windows reading "PLACEHOLDER", the
Starfish Nebula mural, the sanderling, the comics in Cosmic Comics' bins.
Only pictures NOT on the Drive count (tools/drive_manifest.json): a cloud
checkout shows a placeholder for every picture, made or not. This ranks
the ones not yet made by how much of the story looks at them:

    lines  = the VN lines (narrate / say / think) played in any view the
             picture is laid in (its roster `apply` entries: the locale's
             views, minus `not_presets`, or only `presets` when named)
    weight = lines x sqrt(min(area, 4 m2)): a window or a mural counts for
             more than a matchbook, and a forest band no more than a wall

and writes the list to lore/_HERO_ART_PRIORITY.md with each picture's slug,
size, line count and the opening of its prompt. Read-only: it reads the
roster, the placeholder list, Background3D's views and the scenes; it never
generates anything.

    python3 godot/tools/hero_art_priority.py [--top N]
"""
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(GODOT, ".."))
OUT = os.path.join(ROOT, "lore", "_HERO_ART_PRIORITY.md")


def view_glbs():
    src = open(os.path.join(GODOT, "scripts", "vn", "Background3D.gd"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'\n\t"(\w+)": \{(.*?)\n\t\},', src, re.S):
        g = re.search(r'"requires_glb":\s*"res://assets/3d/locales/(\w+)\.glb"', m.group(2))
        if g:
            out[m.group(1)] = g.group(1)
    return out


def lines_per_view():
    lines = collections.Counter()
    for f in glob.glob(os.path.join(GODOT, "resources", "scenes", "**", "*.json"), recursive=True):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        nodes = d.get("nodes") if isinstance(d, dict) else d
        if not isinstance(nodes, list):
            continue
        cur = None
        for x in nodes:
            if not isinstance(x, dict):
                continue
            if x.get("t") == "bg":
                src = str(x.get("src", ""))
                cur = src[3:] if src.startswith("3d:") else None
            m = re.match(r"\[view:([^\]\s]+)", x.get("text") or "")
            if m:
                cur = m.group(1)
            if x.get("t") in ("narrate", "say", "think") and cur:
                lines[cur] += 1
    return lines


def roster_entries():
    roster = json.load(open(os.path.join(HERE, "meshy_roster.json"), encoding="utf-8"))
    out = []

    def walk(o):
        if isinstance(o, dict):
            if "slug" in o and "apply" in o:
                out.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(roster)
    return out


def rank():
    glbs = view_glbs()
    lines = lines_per_view()
    placeholders = set(json.load(open(os.path.join(GODOT, "assets", "art", "hero", ".placeholders.json"))))
    # (correction, same pass) a cloud checkout has NO generated pictures:
    # art_placeholders.py stands one in for every picture not on this disk,
    # generated or not. What the user has made is on the Drive: a picture in
    # tools/drive_manifest.json exists, and is not on this list.
    man = json.load(open(os.path.join(HERE, "drive_manifest.json"), encoding="utf-8")).get("files", {})
    on_drive = set(k.rsplit("/", 1)[-1] for k in man if k.startswith("godot/assets/art/hero/"))
    placeholders = placeholders - on_drive
    # (2026-12-21) a chart drawn from data (tools/art_drawn.py) is made
    drawn_dir = os.path.join(GODOT, "assets", "art", "drawn")
    if os.path.isdir(drawn_dir):
        placeholders -= set(os.path.splitext(f)[0] + ".png" for f in os.listdir(drawn_dir))
    # (2026-12-20) a picture made and PICKED (its front.png is on the Drive)
    # but not yet installed into art/hero/ is one button from done, not a
    # generation: the list says "install" for it
    global PICKED, MISSING
    MISSING = set(placeholders)
    PICKED = set(k.split("/")[-2] for k in man
                 if k.startswith("godot/assets/concept/meshy/") and k.endswith("/front.png"))
    rows = []
    for e in roster_entries():
        slug = e["slug"]
        if slug + ".png" not in placeholders:
            continue
        area, views = 0.0, set()
        for a in e.get("apply", []):
            loc = a.get("locale")
            notp = set(a.get("not_presets") or [])
            onlyp = set(a.get("presets") or [])
            size = a.get("size") or [0, 0]
            area = max(area, float(size[0]) * float(size[1] if len(size) > 1 else 0))
            for view, glb in glbs.items():
                if glb != loc or view in notp or (onlyp and view not in onlyp):
                    continue
                if lines[view]:
                    views.add(view)
        # each view counts once, however many places in it the picture is laid
        # (one comic cover stands in forty bins)
        total = sum(lines[v] for v in views)
        if total:
            weight = total * min(area, 4.0) ** 0.5
            rows.append((weight, total, area, slug, sorted(views), (e.get("prompt") or "").strip()))
    rows.sort(key=lambda r: -r[0])
    return rows, len(placeholders)


PICKED = set()
MISSING = set()


def main():
    top = 40
    if "--top" in sys.argv:
        top = int(sys.argv[sys.argv.index("--top") + 1])
    rows, n_ph = rank()
    out = ["# Hero art: which placeholders to generate first",
           "",
           "Written by `godot/tools/hero_art_priority.py`; do not hand-edit. The user",
           "generates every picture in Hero Studio; this is the list, ranked by how",
           "much of the story looks at each one (VN lines played in the views it is",
           "laid in, weighted by the square root of its size, capped at 4 m2).",
           "",
           "%d roster pictures are not generated yet (not on the Drive, by" % n_ph,
           "tools/drive_manifest.json); %d of them are laid in views the VN plays." % len(rows),
           "The cloud renders show a PLACEHOLDER card for every picture, made or not:",
           "only this list is the work left. \"next\": GENERATE, or INSTALL when a",
           "picture is already made and picked (its front.png is on the Drive) and only",
           "Hero Studio's install button is left. The top %d:" % min(top, len(rows)),
           "",
           "| # | slug | next | size m2 | lines | what it is |",
           "|---|------|------|---------|-------|------------|"]
    for i, (w, total, area, slug, views, prompt) in enumerate(rows[:top], 1):
        what = re.sub(r"\s+", " ", prompt)[:110].replace("|", "/")
        nxt = "INSTALL" if slug in PICKED else "generate"
        out.append("| %d | `%s` | %s | %.2f | %d | %s… |" % (i, slug, nxt, area, total, what))
    played = set(r[3] for r in rows)
    waiting = sorted(sl[:-4] for sl in MISSING if sl[:-4] in PICKED)
    if waiting:
        out += ["", "Made and picked, not installed yet (%d; press install in Hero Studio):" % len(waiting), ""]
        out += ["- `%s`%s" % (sl, "" if sl in played else " (not in a played view yet)") for sl in waiting]
    out.append("")
    open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("hero_art_priority · %d placeholder(s) · %d laid in played views · top %d written to %s"
          % (n_ph, len(rows), min(top, len(rows)), os.path.relpath(OUT, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
