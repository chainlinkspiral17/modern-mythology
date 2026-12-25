#!/usr/bin/env python3
"""add_volume_tracks.py — the placeholder tracks of a new volume, into the catalog.

(2026-12-25) Andy: "we are going to need placeholder spots and temp tracks for the new tracks that are going to be
in vol 8/9." resources/music/placeholder_tracks.json lists the tracks the two new books need, read off the
manuscripts (beds, places with their own sound, themes, the songs the text names). This script writes (or updates)
each one's entry in resources/music_catalog.json — the catalog is the source of truth and is only ever written by
tools — with `"placeholder": true` and a src where no audio is yet. AudioMgr.can_play() is false for it, so the
MusicDirector falls through to whatever played before (a missing track never silences a scene), the AUDIO DIRECTOR
lists it with its brief (music_direction.py brief) and the score bible's cue (resources/music/score/vol8.json,
vol9.json), and the take Andy APPROVES lands beside its src as <base>.temp.ogg. A real recording later goes to the
src itself (.wav), with nothing else to change.

    python3 godot/tools/audio/add_volume_tracks.py            # add / update the placeholder tracks
    python3 godot/tools/audio/add_volume_tracks.py --check    # report what would change, write nothing (exit 1 if any)

Idempotent. It owns only entries carrying "placeholder": true, and never touches any other. An entry whose id is
already a non-placeholder track is skipped with a warning (someone made it real). Order: the file's order, appended
after the catalog's last track of the same volume (the director's refill takes a scene's tracks in catalog order, so
a volume's first bed is its fallback). Titles, desc, chars and chapters (= the spec's scenes) come from the spec;
`sound` and `words` stay in the spec (the score bible and the liner notes read them there).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CATALOG = os.path.join(GODOT, "resources", "music_catalog.json")
SPEC = os.path.join(GODOT, "resources", "music", "placeholder_tracks.json")
KEEP = ("id", "vol", "title", "src", "composer", "desc", "unlock", "chars", "chapters", "placeholder")


def load_exact(path):
    raw = open(path, encoding="utf-8").read()
    data = json.loads(raw)
    if json.dumps(data, indent=1, ensure_ascii=False) + "\n" != raw:
        sys.exit("%s does not round-trip at indent=1 — refusing to rewrite it" % os.path.relpath(path, GODOT))
    return data


def entry_for(t):
    return {
        "id": t["id"],
        "vol": int(t["vol"]),
        "title": t["title"],
        "src": "assets/audio/bgm/%s.wav" % t["id"],
        "composer": "—",
        "desc": t["desc"],
        "unlock": {"type": "heard"},
        "chars": list(t.get("chars") or []),
        "chapters": list(t["scenes"]),
        "placeholder": True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cat = load_exact(CATALOG)
    spec = json.load(open(SPEC, encoding="utf-8"))["tracks"]
    added = updated = same = 0
    warn = []
    for t in spec:
        want = entry_for(t)
        at = next((i for i, c in enumerate(cat) if c["id"] == want["id"]), None)
        if at is not None:
            if not cat[at].get("placeholder"):
                warn.append("%s: the catalog already has a real track of that id — skipped" % want["id"])
                continue
            if cat[at] == want:
                same += 1
                continue
            cat[at] = want
            updated += 1
            continue
        last = max((i for i, c in enumerate(cat) if c.get("vol") == want["vol"]), default=None)
        if last is None:          # the volume's first track: after the highest lower volume's last (vols 0..N, then 99)
            last = max((i for i, c in enumerate(cat) if isinstance(c.get("vol"), int) and c["vol"] < want["vol"]), default=len(cat) - 1)
        cat.insert(last + 1, want)
        added += 1
    for w in warn:
        print("  ! " + w)
    print("placeholder tracks: %d added, %d updated, %d unchanged" % (added, updated, same))
    if a.check:
        return 1 if (added or updated) else 0
    if added or updated:
        with open(CATALOG, "w", encoding="utf-8") as f:
            f.write(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
        print("wrote %s — then: python3 godot/tools/music_direction.py suggest && python3 godot/tools/music_direction.py brief" % os.path.relpath(CATALOG, GODOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
