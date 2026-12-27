#!/usr/bin/env python3
"""chapter_files.py — what a staged chapter needs and git doesn't hold (draft 1, 2026-12-26).

Andy: "I don't want to put assets in the repo except for tests." / "the google
drive should have everything." So a chapter's moving figures, its painted
rooms and its sounds lie on the Drive, and this copies them to the machine
that plays the game: it only reads the Drive, and it never writes over a file
that isn't one of its own.

  python3 godot/tools/splat/chapter_files.py            # fetches what is missing or older
  python3 godot/tools/splat/chapter_files.py --check    # only says how things stand
  python3 godot/tools/splat/chapter_files.py --from DIR # from a folder, not from the Drive
  python3 godot/tools/splat/chapter_files.py --list SCENE FILE …   (here only) writes the list

play.sh runs it before the game. Without the files the chapter plays the way
it did before (StageView.gd plan looks first).

ONE LIST PER CHAPTER, tools/splat/files/SCENE.json: "title", and "files" with
each file's place under godot/, its size and its md5. On the Drive they lie at
chapter-files/SCENE/ under those same names. What Claude puts there may not be
bigger than about 7 MB, so a bigger file lies there in pieces ("parts": 3 is
NAME.part1 to NAME.part3) and is joined here; only the whole one is kept.
A file that changed goes up under a new name ("v": 2 is NAME.v2.part1 …): the
Drive keeps two files of one name side by side, and either could come back.

THE PEOPLE have a list of their own, people.json (2026-12-27): they walk
through several chapters, and a figure in two lists would be fetched back and
forth. What stands there is left out of every chapter's list. A figure that
comes new also gets its pictures laid beside it anew (meshy_pipeline.py
sync_model_maps), or Godot would paint it with the old ones.
"""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; LISTS = HERE / "files"; PIECE = 6900000; PEOPLE = "people"
sys.path[:0] = [str(HERE.parent)]


def say(*a): print("·", *a, flush=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def right(p, want): return p.is_file() and p.stat().st_size == want["size"] and md5(p) == want["md5"]


def pieces(n, w):
    """a file's names on the Drive; a newer version lies beside the old one as NAME.v2, since the Drive would keep two of the same name"""
    n = "%s.v%d" % (n, w["v"]) if w.get("v", 1) > 1 else n
    return ["%s.part%d" % (n, i + 1) for i in range(w["parts"])] if w.get("parts") else [n]


def listed(l):
    """a list without what the people's own list holds"""
    r = json.loads(l.read_text()); p = LISTS / (PEOPLE + ".json")
    if l.stem != PEOPLE and p.exists(): own = json.loads(p.read_text())["files"]; r["files"] = {n: w for n, w in r["files"].items() if n not in own}
    return r


def join(box, names, want):
    for n in names:
        q = [box / p for p in pieces(n, want[n])]
        if q == [box / n] or not all(p.is_file() for p in q): continue
        with open(box / n, "wb") as f:
            for p in q: f.write(p.read_bytes())
        for p in q: p.unlink()


def fetch(scene, names, box, folder, want):
    """copies the named files into box; "" or what went wrong"""
    if folder:
        for n in [p for n in names for p in [n] + pieces(n, want[n])]:
            if (Path(folder) / n).is_file(): (box / n).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(folder) / n, box / n)
        join(box, names, want); return ""
    import meshy_pipeline as mp
    rc = mp._rclone(); roots = []; why = ""
    if rc:
        # the read-only view first: it sees the whole Drive; the project's own connection may see only what it saved itself
        try: have = subprocess.run([rc, "listremotes"], capture_output=True, text=True, timeout=20).stdout.split()
        except (OSError, subprocess.SubprocessError): have = []
        if ":" in mp.DRIVE_REMOTE and not mp.DRIVE_REMOTE.startswith("/") and "gdrive_ro:" in have: roots.append("gdrive_ro:" + mp.DRIVE_REMOTE.split(":", 1)[1])
        if mp.drive_configured(): roots.append(mp.DRIVE_REMOTE)
    if not roots: return "this machine has no Drive connection (bash godot/tools/drive_setup.sh makes one)"
    for root in roots:
        left = [n for n in names if not right(box / n, want[n])]
        if not left: break
        (box / "names.txt").write_text("\n".join(p for n in left for p in pieces(n, want[n])) + "\n")
        cmd = [rc, "copy", "%s/chapter-files/%s" % (root, scene), str(box), "--files-from", str(box / "names.txt"), "--transfers", "4"]      # drive-read
        try: got = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        except subprocess.TimeoutExpired: why = "the Drive took too long"; continue
        why = "" if got.returncode == 0 else "the Drive said: " + (got.stderr or got.stdout).strip()[-200:]
        join(box, left, want)
    if not why and len(roots) == 1 and not roots[0].startswith("gdrive_ro:") and [n for n in names if not (box / n).is_file()]: why = "this machine's Drive connection can't see them (bash godot/tools/drive_setup.sh --read adds one that can)"
    return why


def main():
    a = argparse.ArgumentParser(); a.add_argument("--check", action="store_true"); a.add_argument("--from", dest="folder", default=""); a.add_argument("--list", nargs="+", default=[]); a = a.parse_args()
    if a.list:
        scene, *files = a.list; old = LISTS / (scene + ".json"); title = json.loads(old.read_text())["title"] if old.exists() else scene
        d = {f: {"size": (GODOT / f).stat().st_size, "md5": md5(GODOT / f)} for f in sorted(files)}
        for v in d.values():
            if v["size"] > PIECE: v["parts"] = -(-v["size"] // PIECE)
        was = json.loads(old.read_text())["files"] if old.exists() else {}
        for f, v in d.items():
            n = was.get(f, {}).get("v", 1) + (f in was and was[f]["md5"] != v["md5"])
            if n > 1: v["v"] = n
        old.parent.mkdir(exist_ok=True); old.write_text(json.dumps({"title": title, "files": d}, indent=1) + "\n"); say("%d files, %.0f MB" % (len(d), sum(v["size"] for v in d.values()) / 1e6)); return 0
    bad = 0
    for l in sorted(LISTS.glob("*.json")):
        r = listed(l); lack = [n for n, w in r["files"].items() if not right(GODOT / n, w)]
        if not lack: say("%s: everything is here" % r["title"]); continue
        mb = sum(r["files"][n]["size"] for n in lack) / 1e6
        if a.check: say("%s: %d files (%.0f MB) are missing or older" % (r["title"], len(lack), mb)); bad = 1; continue
        say("%s: fetching %d files (%.0f MB) from %s …" % (r["title"], len(lack), mb, a.folder or "the Drive"))
        box = GODOT / ".godot" / "chapter_files" / l.stem; shutil.rmtree(box, ignore_errors=True); box.mkdir(parents=True)
        why = fetch(l.stem, lack, box, a.folder, r["files"]); came = [n for n in lack if right(box / n, r["files"][n])]
        for n in came: (GODOT / n).parent.mkdir(parents=True, exist_ok=True); shutil.move(str(box / n), str(GODOT / n))
        shutil.rmtree(box, ignore_errors=True)
        if any(n.endswith(".glb") for n in came):
            import meshy_pipeline as mp
            for n in came:
                if n.endswith(".glb"): mp.sync_model_maps(GODOT / n, log=lambda *_: None)
        if [n for n in came if Path(n).suffix in (".glb", ".wav", ".ogg", ".webp", ".png", ".jpg")]: (GODOT / ".godot" / "models_changed").write_text("chapter files\n")      # play.sh has Godot read them in first
        if len(came) < len(lack): bad = 1; say("%s: %d of them didn't come%s. The chapter plays the way it did before." % (r["title"], len(lack) - len(came), ", " + why if why else ""))
        else: say("%s: all here" % r["title"])
    return bad


if __name__ == "__main__": sys.exit(main())
