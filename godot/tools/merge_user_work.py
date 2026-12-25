#!/usr/bin/env python3
"""merge_user_work.py — bring the working branch in OVER the user's own work
(2026-12-23).

The user's pull stopped on "Your local changes ... would be overwritten": the
Voice Studio had written new takes into scene files (each line's "voice" key)
and voice IDs into the voice map, while the branch had rewritten the words of
many of the same lines. A plain merge of the two leaves conflict markers inside
the scene JSON. This does the merge the way the files mean it:

  * the user's work is committed first (the command that runs this does
    `git add -A && git commit`), so nothing of theirs can be lost;
  * `git merge` the fetched branch; for every scene file that conflicts, the
    branch's file is the base and the user's "voice" keys go back on top
    (import_voice_dropins.patch_text: that key only, the rest byte for byte);
    any other key only the user changed is kept too;
  * the voice map: every character from both sides; a voice ID the user set
    wins; voice_ids_backup.json and voice_map.js are rebuilt from the result
    (voice_ids.save_ids);
  * voice_rewrites.json: both sides' entries (an entry the user's KEEP removed
    stays removed) — and every line the user voiced whose WORDS the branch has
    since changed is added, so the Voice Studio (1c) lists it as REWRITTEN;
  * voice_said.json (what each take says): both sides' takes;
  * anything else that conflicts stops the merge (git merge --abort) and says
    what, so a person can look.

    python3 merge_user_work.py [<ref>]        (default FETCH_HEAD)
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path


def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{r.stdout}{r.stderr}")
    return r


def show(stage, path):
    r = git("show", f":{stage}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


def blob(ref, path):
    r = git("show", f"{ref}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


def merge_scene(path, base_s, ours_s, theirs_s):
    """The branch's file with the user's changed keys put back."""
    sys.path.insert(0, str(Path("godot/tools").resolve()))
    import import_voice_dropins as IVD
    base, ours, theirs = (json.loads(x) for x in (base_s, ours_s, theirs_s))
    bn, on, tn = base["nodes"], ours["nodes"], theirs["nodes"]
    if not (len(bn) == len(on) == len(tn)):
        raise ValueError(f"{path}: node counts differ ({len(bn)}/{len(on)}/{len(tn)})")
    merged = json.loads(theirs_s)
    other = False
    for i, (b, o, t) in enumerate(zip(bn, on, tn)):
        if not all(isinstance(x, dict) for x in (b, o, t)):
            continue
        for k in set(o) | set(b):
            if o.get(k) == b.get(k):
                continue
            if k == "voice":
                merged["nodes"][i]["voice"] = o.get(k)
            elif t.get(k) == b.get(k):
                merged["nodes"][i][k] = o.get(k)
                other = True
            # both changed another key: the branch's version stands
    if other:
        return IVD.dump_like(theirs_s, merged)
    return IVD.patch_text(theirs_s, merged)


def deep_merge(b, o, t):
    """Three-way dict merge: the side that changed a value wins; both
    changed it → the user's (ours) wins."""
    if isinstance(o, dict) and isinstance(t, dict):
        b = b if isinstance(b, dict) else {}
        out = {}
        for k in list(t) + [k for k in o if k not in t]:
            if k in o and k in t:
                out[k] = deep_merge(b.get(k), o[k], t[k])
            elif k in o:
                if k in b and b[k] == o[k]:
                    continue           # the branch removed it
                out[k] = o[k]
            else:
                if k in b and b[k] == t[k]:
                    continue           # the user removed it
                out[k] = t[k]
        return out
    if o == b:
        return t
    return o


def main(argv):
    ref = argv[0] if argv else "FETCH_HEAD"
    if git("status", "--porcelain").stdout.strip():
        raise SystemExit("commit your work first: git add -A && git commit -m 'work on the Steam Machine'")
    base_ref = git("merge-base", "HEAD", ref).stdout.strip()
    head_before = git("rev-parse", "HEAD").stdout.strip()
    r = git("merge", "--no-edit", ref, check=False)
    conflicted = [p for p in git("diff", "--name-only", "--diff-filter=U").stdout.split() if p]
    if r.returncode != 0 and not conflicted:
        raise SystemExit(f"git merge failed:\n{r.stdout}{r.stderr}")
    done, stop = [], []
    for p in conflicted:
        if p.startswith("godot/resources/scenes/") and p.endswith(".json"):
            b, o, t = show(1, p), show(2, p), show(3, p)
            if None in (b, o, t):
                stop.append(p)
                continue
            try:
                Path(p).write_text(merge_scene(p, b, o, t), encoding="utf-8")
            except ValueError as e:
                print(" ", e)
                stop.append(p)
                continue
            done.append(p)
        elif p in ("godot/tools/voice_map.json", "godot/tools/voice_rewrites.json", "godot/tools/voice_said.json"):
            b, o, t = (json.loads(show(s, p) or "{}") for s in (1, 2, 3))
            m = deep_merge(b, o, t)
            if p.endswith("voice_map.json"):
                Path(p).write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            elif p.endswith("voice_said.json"):
                sys.path.insert(0, str(Path("godot/tools").resolve()))
                import voice_said
                Path(p).write_text(voice_said.dump(m.get("scenes", {})), encoding="utf-8")
            else:
                Path(p).write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            done.append(p)
        elif p in ("godot/tools/voice_ids_backup.json", "godot/tools/voice_map.js"):
            Path(p).write_text(show(3, p), encoding="utf-8")     # rebuilt below from the merged map
            done.append(p)
        else:
            stop.append(p)
    if stop:
        git("merge", "--abort", check=False)
        raise SystemExit("stopped — these conflict in a way this tool does not settle, so nothing was "
                         "merged (your commit is safe):\n  " + "\n  ".join(stop))
    # the voice map's two copies, rebuilt from the merged map
    sys.path.insert(0, str(Path("godot/tools").resolve()))
    if any(p.startswith("godot/tools/voice_") and p not in ("godot/tools/voice_rewrites.json",
                                                         "godot/tools/voice_said.json") for p in done):
        import voice_ids
        voice_ids.save_ids({}, source="merge: the user's voice IDs with the branch's")
    # lines the user voiced whose words the branch has changed since
    log_p = Path("godot/tools/voice_rewrites.json")
    try:
        log = json.loads(log_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        log = {"lines": {}}
    flagged = 0
    mine = [p for p in git("diff", "--name-only", base_ref, head_before).stdout.split()
            if p.startswith("godot/resources/scenes/") and p.endswith(".json")]
    for p in mine:
        b_s, o_s = blob(base_ref, p), blob(head_before, p)
        if not b_s or not o_s or not Path(p).is_file():
            continue
        bn, on = json.loads(b_s)["nodes"], json.loads(o_s)["nodes"]
        cur = json.loads(Path(p).read_text(encoding="utf-8"))
        sid, cn = cur.get("id") or Path(p).stem, cur["nodes"]
        for i, (b, o) in enumerate(zip(bn, on)):
            if not (isinstance(b, dict) and isinstance(o, dict)) or i >= len(cn):
                continue
            if o.get("voice") and o.get("voice") != b.get("voice") and cn[i].get("text") != o.get("text"):
                log.setdefault("lines", {})[f"{sid}#{i}"] = {
                    "old": o.get("text", ""), "take": o["voice"], "at": date.today().isoformat(),
                    "new": cn[i].get("text", "")}
                flagged += 1
    if flagged:
        log_p.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for p in [*done, "godot/tools/voice_ids_backup.json", "godot/tools/voice_map.js", str(log_p)]:
        if Path(p).exists():
            git("add", p)
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode == 0:
        git("commit", "--no-edit")                       # the merge, its conflicts settled
    elif git("diff", "--cached", "--name-only").stdout.strip():
        git("commit", "-m", "mark the lines voiced on the Steam Machine whose words changed since")
    print(f"merged: {len(conflicted)} conflicting file(s) settled"
          + (f" ({', '.join(Path(p).name for p in done)})" if done else "")
          + f" · {flagged} line(s) you voiced have new words since, marked REWRITTEN for the Voice Studio (1c)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
