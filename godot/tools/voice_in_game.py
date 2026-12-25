#!/usr/bin/env python3
"""voice_in_game.py — did the new takes make it into the game? (2026-12-23)

The user: "much of the audio for vol 6 updated, up to ch 19. double check it
made it into the game." A take is IN THE GAME when the line's "voice" key in
the scene file names it and the file is on disk where the game reads it
(assets/audio/voice/<scene>/NNN.<ext>). The Voice Studio saves a new take
beside the game first (godot/tools/voice_takes/, "waiting"), and only KEEP
moves it in and writes the key. This reads the files on THIS machine and says,
chapter by chapter:

  in game    — the key names a file that is there (with how many changed since --since)
  waiting    — a new take saved but not KEPT: not in the game yet
  old words  — still flagged REWRITTEN (voice_rewrites.json, voice_said.py): the take in the
               game says words the line no longer has
  no take    — the line has never been voiced
  BROKEN     — a key names a file that is not there (the line plays silent),
               two lines name the same take (one plays the other's words —
               godot/tools/voice_repair_shared.py puts it back),
               or a file with an older Godot import beside it (the game would
               play the old import until Godot re-imports: open the editor, or
               bash godot/tools/play.sh)

and, at the end, whether an exported build is older than the newest take
(an export carries the takes it was built with — rebuild to ship new ones).

    python3 godot/tools/voice_in_game.py --vol 6 [--chapters 0-19] [--since 2026-12-22] [--list] [--list-old]
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import voice_common as VC
import voice_recast as VR

BUILDS = VC.REPO.parent / "builds"


def chapter_range(s):
    if not s:
        return None
    a, _, b = s.partition("-")
    return int(a), int(b or a)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vol", type=int, required=True)
    ap.add_argument("--chapters", default="", help="e.g. 0-19")
    ap.add_argument("--since", default="", help="count takes changed since this day (YYYY-MM-DD); default: the last 3 days")
    ap.add_argument("--list", action="store_true", help="name every line that is waiting or broken")
    ap.add_argument("--list-old", action="store_true", help="also name every line that still says old words")
    a = ap.parse_args(argv)
    rng = chapter_range(a.chapters)
    since = (datetime.strptime(a.since, "%Y-%m-%d").timestamp() if a.since
             else time.time() - 3 * 86400)
    vmap = VR._vmap()
    changed, aliases = VR._Changed(vmap), VC.alias_table(vmap)
    rows, problems = {}, []
    newest = 0.0
    for path in VC.find_scenes(vol_filter=a.vol, index_order=True):
        data = VC.load_scene(path)
        ch = data.get("chapter")
        try:
            chn = int(ch)
        except (TypeError, ValueError):
            chn = None
        if rng and (chn is None or not rng[0] <= chn <= rng[1]):
            continue
        sid = data["id"]
        r = rows.setdefault(chn, {"lines": 0, "in": 0, "new": 0, "waiting": 0, "old": 0, "none": 0, "broken": 0})
        users = {}
        for j, m in enumerate(data["nodes"]):
            if isinstance(m, dict) and m.get("voice"):
                users.setdefault(m["voice"], []).append(j)
        for i, n in enumerate(data["nodes"]):
            if n.get("t") not in ("say", "think", "narrate") or not VC.speakable_text(n.get("text", "")):
                continue
            r["lines"] += 1
            key = n.get("voice") or ""
            # lines that each say their own PART of one recording ("voice_part",
            # AudioMgr.play_voice) share it on purpose
            if key and len(users.get(key, [])) > 1 \
                    and not all(data["nodes"][j].get("voice_part") for j in users[key]):
                # (2026-12-23) two lines naming one take: one of them plays the
                # other's words (the old KEEP; voice_repair_shared.py puts it back)
                r["broken"] += 1
                problems.append(("shared take", sid, i, f"{key} is also line #"
                                 + ", #".join(str(j) for j in users[key] if j != i) + "'s take"))
            f = VC.REPO / key if key else None
            if VR._pending(sid, i):
                r["waiting"] += 1
                problems.append(("waiting", sid, i, "a new take is saved but not KEPT"))
            if key and f.is_file():
                r["in"] += 1
                mt = f.stat().st_mtime
                newest = max(newest, mt)
                if mt >= since:
                    r["new"] += 1
                imp = f.with_name(f.name + ".import")
                if imp.is_file() and imp.stat().st_mtime < mt - 1:
                    r["broken"] += 1
                    problems.append(("stale import", sid, i, f"{key} is newer than its Godot import"))
            elif key:
                r["broken"] += 1
                problems.append(("missing file", sid, i, f"the scene names {key}, which is not on disk"))
            else:
                r["none"] += 1
            ck = VC.resolve_char(vmap, "" if n["t"] == "narrate" else (n.get("char") or ""), n["t"], sid, aliases,
                                 VC.scene_vol_number(data, path))[0]
            why = changed(sid, i, n, ck, key)
            if why:
                r["old"] += 1
                problems.append(("old words", sid, i, "the take in the game says the old words" if why == "words"
                                 else "the take in the game is another character's voice"))
    if not rows:
        print("no scenes matched")
        return 1
    print(f"vol {a.vol}" + (f" · chapters {rng[0]}–{rng[1]}" if rng else "")
          + f" · takes changed since {datetime.fromtimestamp(since):%Y-%m-%d %H:%M}")
    print(f"{'ch':>4} {'lines':>6} {'in game':>8} {'changed':>8} {'waiting':>8} {'old words':>10} {'no take':>8} {'BROKEN':>7}")
    tot = {k: 0 for k in ("lines", "in", "new", "waiting", "old", "none", "broken")}
    for ch in sorted(rows, key=lambda c: (c is None, c if c is not None else 0)):
        r = rows[ch]
        for k in tot:
            tot[k] += r[k]
        print(f"{'?' if ch is None else ch:>4} {r['lines']:>6} {r['in']:>8} {r['new']:>8} {r['waiting']:>8} "
              f"{r['old']:>10} {r['none']:>8} {r['broken']:>7}")
    print(f"{'all':>4} {tot['lines']:>6} {tot['in']:>8} {tot['new']:>8} {tot['waiting']:>8} {tot['old']:>10} "
          f"{tot['none']:>8} {tot['broken']:>7}")
    print()
    if tot["broken"]:
        print(f"BROKEN: {tot['broken']} line(s) — see --list. A missing file plays silent; a shared take plays "
              f"another line's words (python3 godot/tools/voice_repair_shared.py --apply); a stale import plays "
              f"the old take until Godot re-imports (bash godot/tools/play.sh, or open the editor).")
    if tot["waiting"]:
        print(f"NOT IN THE GAME YET: {tot['waiting']} new take(s) waiting — open the Voice Studio and KEEP them "
              f"(Keep all new takes).")
    if tot["old"]:
        print(f"OLD WORDS: {tot['old']} line(s) still play a take of words the line no longer has.")
    if not (tot["broken"] or tot["waiting"]):
        print(f"OK: every take the Voice Studio kept is in the game ({tot['in']} line(s), "
              f"{tot['new']} changed in this window).")
    exe = sorted(BUILDS.glob("*/ModernMythology.x86_64")) if BUILDS.is_dir() else []
    for e in exe:
        pck = e.with_suffix(".pck")
        bt = max(e.stat().st_mtime, pck.stat().st_mtime if pck.is_file() else 0)
        if newest > bt:
            print(f"BUILD: {e.relative_to(VC.REPO.parent)} was exported {datetime.fromtimestamp(bt):%Y-%m-%d %H:%M}, "
                  f"before the newest take ({datetime.fromtimestamp(newest):%Y-%m-%d %H:%M}) — it plays the old takes "
                  f"until it is rebuilt (bash godot/tools/build_steam_machine.sh).")
        else:
            print(f"BUILD: {e.relative_to(VC.REPO.parent)} is newer than every take — it carries them.")
    shown = [p for p in problems if (a.list and p[0] != "old words") or (a.list_old and p[0] == "old words")]
    if shown:
        print()
        for kind, sid, i, why in shown:
            print(f"  {kind:<13} {sid} #{i} · {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
