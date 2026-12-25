#!/usr/bin/env python3
"""add_pd_beds.py — register the public-domain / Creative Commons BEDS as catalog tracks.

(2026-12-18) The user: "More music in the folder." Pass 756 filled the catalog tracks that had no audio; 102
scenes were still SILENT (no catalog track names them at all, so the MusicDirector's chapter queue has nothing to
play). A BED is a placement in resources/music/pd_cc_placements.json that carries `catalog_new`
({vol, title, desc, chapters, chars?}): one file from the Drive's PD/CC folder for a group of silent scenes, or
(2026-12-25, SCUMM and Por Puesto) a character's theme: `chars` names them and `chapters` stays empty. This script
writes (or updates) its catalog entry in resources/music_catalog.json — the JSON is the source of truth and is
only ever written by tools — and music_pd_pull.py brings the file to its `src` like any other placement.

    python3 godot/tools/audio/add_pd_beds.py            # add / update the bed tracks in the catalog
    python3 godot/tools/audio/add_pd_beds.py --check    # report what would change, write nothing (exit 1 if any)

Idempotent. An entry it wrote carries "pd_bed": true; it never touches any other entry, except to append the scenes a
placement on an existing track lists in `add_chapters` (the vol4 desk's menus onto the copy-shop track). A scene already named by
another catalog track is dropped from a bed's chapters with a warning, unless the bed says `"share": true` (a SECOND
track for a long scene: the chapter queue then alternates them). Entries are
always-unlocked by hearing them (unlock: heard), like the volume beds. Composer is the file's artist; the credit and
licence stay in the placements file (music_release_check.py strips flagged ones before an export).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CATALOG = os.path.join(GODOT, "resources", "music_catalog.json")
PLACEMENTS = os.path.join(GODOT, "resources", "music", "pd_cc_placements.json")


def load_exact(path):
    raw = open(path, encoding="utf-8").read()
    data = json.loads(raw)
    if json.dumps(data, indent=1, ensure_ascii=False) + "\n" != raw:
        sys.exit("%s does not round-trip at indent=1 — refusing to rewrite it" % os.path.relpath(path, GODOT))
    return data


def entry_for(p):
    new = p["catalog_new"]
    return {
        "id": p["catalog_id"],
        "vol": int(new["vol"]),
        "title": new["title"],
        "src": p["src"],
        "composer": p.get("artist") or "—",
        "desc": new["desc"],
        "unlock": {"type": "heard"},
        "chars": list(new.get("chars") or []),
        "chapters": list(new["chapters"]),
        "pd_bed": True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cat = load_exact(CATALOG)
    plc = json.load(open(PLACEMENTS, encoding="utf-8"))
    beds = [p for p in plc.get("placements", []) if isinstance(p.get("catalog_new"), dict)]
    by_id = {t["id"]: i for i, t in enumerate(cat)}
    named = {}
    for t in cat:
        if t.get("pd_bed"):
            continue
        for ch in t.get("chapters") or []:
            named.setdefault(ch, t["id"])
    added = updated = same = 0
    warn = []
    for p in beds:
        want = entry_for(p)
        keep = []
        share = bool(p["catalog_new"].get("share", False))
        for ch in want["chapters"]:
            if ch in named and not share:
                warn.append("%s: %s is already scored by %s — left out" % (want["id"], ch, named[ch]))
            else:
                keep.append(ch)
        want["chapters"] = keep
        if want["id"] in by_id:
            i = by_id[want["id"]]
            if not cat[i].get("pd_bed"):
                warn.append("%s: a catalog track of that id exists and is not a bed — skipped" % want["id"])
                continue
            if cat[i] == want:
                same += 1
                continue
            cat[i] = want
            updated += 1
        else:
            cat.append(want)
            by_id[want["id"]] = len(cat) - 1
            added += 1
    # (2026-12-18) a placement on an EXISTING track may name more scenes for it
    # ("add_chapters"): appended to that track's chapters, never removed
    extra = 0
    for p in plc.get("placements", []):
        add = p.get("add_chapters") or []
        if not add or p.get("catalog_new"):
            continue
        i = by_id.get(p.get("catalog_id"))
        if i is None:
            warn.append("%s: add_chapters names a track not in the catalog" % p.get("catalog_id"))
            continue
        chs = cat[i].setdefault("chapters", [])
        for ch in add:
            if ch not in chs:
                chs.append(ch)
                extra += 1
    if extra:
        updated += 1
        print("chapters: %d scene(s) added to existing tracks" % extra)
    for w in warn:
        print("  ! " + w)
    print("beds: %d added, %d updated, %d unchanged" % (added, updated, same))
    if a.check:
        return 1 if (added or updated) else 0
    if added or updated:
        with open(CATALOG, "w", encoding="utf-8") as f:
            f.write(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
        print("wrote %s — then on the Deck: python3 godot/tools/music_pd_pull.py" % os.path.relpath(CATALOG, GODOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
