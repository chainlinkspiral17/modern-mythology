#!/usr/bin/env python3
"""voice_repair_shared.py — lines that play ANOTHER line's take, put back (2026-12-23).

THE BUG. Many vol 6 scenes number their takes one off the line: a node was
added above them after they were recorded, so line 137 plays 136.mp3, line 141
plays 140.mp3, and so on — which was fine. The Voice Studio's KEEP (before
2026-12-23) saved a line's new take as NNN = the line's index and first moved
every NNN.* aside — under one-off numbering, NNN.mp3 was the NEXT line's take.
So the next line, whose key still says NNN.mp3, now plays this line's new take
(vol6_ch11_kitchen: "Bianca thinks for a long moment." spoke Sam's "Are you —
are you okay, Mom?"). 294 lines in 12 scenes shared a take with another line
when this was written; before the user's first KEEP there were none.

KEEP and RESTORE are fixed (voice_recast.py: a take only ever replaces the
line's OWN file, and a new one never takes a name another line uses). This
repairs what the old KEEP did, on the machine that holds the takes:

  * for every take two lines name, the line whose key changed since --ref is
    the one the file now belongs to (its new take); every other line in the
    group lost its take: its original is found by md5 (the Drive manifest at
    --manifest-ref lists the file as it was) among voice_replaced/ and the
    scene's voice folder, copied in under a name no other line uses, and the
    line's key pointed at it;
  * an archive in voice_replaced/ that the old KEEP filed under the wrong
    line's number (it holds the original take of another line) is renamed to
    the line it belongs to, so RESTORE brings back the right take;
  * a line whose original cannot be found is left with NO take (silence is
    better than another character's line) and listed: the Voice Studio's 1c
    shows it as never voiced.

Nothing is deleted. It runs as a dry run unless --apply.

    python3 godot/tools/voice_repair_shared.py [--vol 6] [--apply]
        [--ref 2ac5f16f] [--manifest-ref 55a659cc]
"""
import argparse
import collections
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import voice_common as VC
import voice_recast as VR

REF = "2ac5f16f"            # the branch before the user's first KEEP (2026-12-22)
MANIFEST_REF = "55a659cc"   # the Drive manifest from that morning, before the KEEPs


def git_show(ref, path):
    r = subprocess.run(["git", "-C", str(VC.REPO.parent), "show", f"{ref}:{path}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def ref_keys(scene_path, ref):
    rel = scene_path.relative_to(VC.REPO.parent).as_posix()
    txt = git_show(ref, rel)
    if not txt:
        return None
    try:
        nodes = json.loads(txt).get("nodes") or []
    except ValueError:
        return None
    return [(n.get("voice") if isinstance(n, dict) else None) for n in nodes]


def free_on_disk(data, index, scene_id, ext):
    """A name no other line names AND no file on disk has (an orphaned old take
    is somebody's history: never written over)."""
    others = {o.split("/")[-1].rsplit(".", 1)[0] for o in VR._others_files(data, index)
              if o.split("/")[-2] == scene_id}
    vd = VC.VOICE_ROOT / scene_id
    for stem in [f"{index:03d}"] + [f"{index:03d}k" + (str(i) if i > 1 else "") for i in range(1, 50)]:
        if stem not in others and not any(vd.glob(stem + ".*")):
            return vd / f"{stem}{ext}"
    raise SystemExit(f"{scene_id} #{index}: no free file name")


def candidates(scene_id):
    """Every local audio file that could hold a scene's lost take."""
    out = []
    for d in (VR.REPLACED / scene_id, VC.VOICE_ROOT / scene_id):
        if d.is_dir():
            out += [f for f in d.iterdir() if f.is_file() and not f.name.endswith(".import")
                    and f.name != ".gdignore"]
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vol", type=int, default=6)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--ref", default=REF)
    ap.add_argument("--manifest-ref", default=MANIFEST_REF)
    a = ap.parse_args(argv)
    mtxt = git_show(a.manifest_ref, "godot/tools/drive_manifest.json")
    if not mtxt:
        raise SystemExit(f"no Drive manifest at {a.manifest_ref} (git fetch the branch first)")
    old_md5 = {k[len("godot/"):]: v.get("md5") for k, v in json.loads(mtxt).get("files", {}).items()
               if k.startswith("godot/assets/audio/voice/")}
    fixed, silenced, renamed, scenes_hit = [], [], [], 0
    for path in VC.find_scenes(vol_filter=a.vol):
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)
        sid = data["id"]
        nodes = data["nodes"]
        groups = collections.defaultdict(list)
        for i, n in enumerate(nodes):
            if isinstance(n, dict) and n.get("voice"):
                groups[n["voice"]].append(i)
        # lines that each say their own PART of one recording share it on purpose
        shared = {k: v for k, v in groups.items()
                  if len(v) > 1 and not all(nodes[i].get("voice_part") for i in v)}
        if not shared:
            continue
        scenes_hit += 1
        before = ref_keys(path, a.ref) or []
        cand = candidates(sid)
        by_md5 = collections.defaultdict(list)
        for f in cand:
            by_md5[md5(f)].append(f)
        changed = False
        for key, idxs in sorted(shared.items()):
            owners = [i for i in idxs if i >= len(before) or before[i] != key]
            victims = [i for i in idxs if i not in owners]
            if not owners:              # nobody's key changed: the scene shared it on purpose
                continue
            want = old_md5.get(key)
            for v in victims:
                src = None
                if want:
                    live = [f for f in by_md5.get(want, []) if f.exists()]
                    src = live[0] if live else None
                if src is None:
                    silenced.append(f"{sid} #{v} · its take {key} now holds #{owners[0]}'s new one; "
                                    f"the original is not on this machine")
                    if a.apply:
                        nodes[v].pop("voice", None)
                        changed = True
                    continue
                dst = free_on_disk(data, v, sid, Path(key).suffix)
                fixed.append(f"{sid} #{v} · {src.relative_to(VC.REPO.parent)} → {dst.relative_to(VC.REPO)}")
                if a.apply:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    nodes[v]["voice"] = dst.relative_to(VC.REPO).as_posix()
                    changed = True
                # the archive the old KEEP filed under the owner's number belongs to v
                if src.parent == VR.REPLACED / sid:
                    m = re.match(r"^(\d{3})(\.\w+\.\d{8}-\d{6}(?:-\d+)?)$", src.name)
                    if m and int(m[1]) != v:
                        new = src.with_name(f"{v:03d}{m[2]}")
                        k = 2
                        while new.exists():
                            new = src.with_name(f"{v:03d}{m[2]}-r{k}")
                            k += 1
                        renamed.append(f"{src.relative_to(VC.REPO.parent)} → {new.name}")
                        if a.apply:
                            src.rename(new)
        if changed:
            import import_voice_dropins as IVD
            removed = any(isinstance(n, dict) and "voice" not in n and o.get("voice")
                          for n, o in zip(nodes, json.loads(text)["nodes"]) if isinstance(o, dict))
            # patch_text sets keys in place; a key taken away needs the file
            # rewritten in its own style
            out = IVD.dump_like(text, data) if removed else IVD.patch_text(text, data)
            json.loads(out)
            path.write_text(out, encoding="utf-8")
    word = "" if a.apply else " (dry run — --apply to do it)"
    print(f"voice_repair_shared · vol {a.vol} · {scenes_hit} scene(s) with shared takes{word}")
    print(f"  {len(fixed)} line(s) get their original take back")
    print(f"  {len(silenced)} line(s) whose original is not on this machine (left with no take)")
    print(f"  {len(renamed)} archive(s) renamed to the line they belong to")
    for row in fixed[:400]:
        print("   fix   ", row)
    for row in silenced:
        print("   NONE  ", row)
    if a.apply and (fixed or silenced):
        VR._mark_changed()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
