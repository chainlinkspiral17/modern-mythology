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
chapter-files/SCENE/ under those same names.
"""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; LISTS = HERE / "files"
sys.path[:0] = [str(HERE.parent)]


def say(*a): print("·", *a, flush=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def right(p, want): return p.is_file() and p.stat().st_size == want["size"] and md5(p) == want["md5"]


def fetch(scene, names, box, folder):
    """copies the named files into box; "" or what went wrong"""
    if folder:
        for n in names:
            if (Path(folder) / n).is_file(): (box / n).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(folder) / n, box / n)
        return ""
    import meshy_pipeline as mp
    rc = mp._rclone()
    if not rc or not mp.drive_configured(): return "this machine has no Drive connection (bash godot/tools/drive_setup.sh makes one)"
    (box / "names.txt").write_text("\n".join(names))
    cmd = [rc, "copy", "%s/chapter-files/%s" % (mp.DRIVE_REMOTE, scene), str(box), "--files-from", str(box / "names.txt"), "--transfers", "4"]      # drive-read
    try: got = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired: return "the Drive took too long"
    return "" if got.returncode == 0 else "the Drive said: " + (got.stderr or got.stdout).strip()[-200:]


def main():
    a = argparse.ArgumentParser(); a.add_argument("--check", action="store_true"); a.add_argument("--from", dest="folder", default=""); a.add_argument("--list", nargs="+", default=[]); a = a.parse_args()
    if a.list:
        scene, *files = a.list; old = LISTS / (scene + ".json"); title = json.loads(old.read_text())["title"] if old.exists() else scene
        d = {f: {"size": (GODOT / f).stat().st_size, "md5": md5(GODOT / f)} for f in sorted(files)}
        old.parent.mkdir(exist_ok=True); old.write_text(json.dumps({"title": title, "files": d}, indent=1) + "\n"); say("%d files, %.0f MB" % (len(d), sum(v["size"] for v in d.values()) / 1e6)); return 0
    bad = 0
    for l in sorted(LISTS.glob("*.json")):
        r = json.loads(l.read_text()); lack = [n for n, w in r["files"].items() if not right(GODOT / n, w)]
        if not lack: say("%s: everything is here" % r["title"]); continue
        mb = sum(r["files"][n]["size"] for n in lack) / 1e6
        if a.check: say("%s: %d files (%.0f MB) are missing or older" % (r["title"], len(lack), mb)); bad = 1; continue
        say("%s: fetching %d files (%.0f MB) from %s …" % (r["title"], len(lack), mb, a.folder or "the Drive"))
        box = GODOT / ".godot" / "chapter_files" / l.stem; shutil.rmtree(box, ignore_errors=True); box.mkdir(parents=True)
        why = fetch(l.stem, lack, box, a.folder); came = [n for n in lack if right(box / n, r["files"][n])]
        for n in came: (GODOT / n).parent.mkdir(parents=True, exist_ok=True); shutil.move(str(box / n), str(GODOT / n))
        shutil.rmtree(box, ignore_errors=True)
        if [n for n in came if Path(n).suffix in (".glb", ".wav", ".ogg", ".webp", ".png", ".jpg")]: (GODOT / ".godot" / "models_changed").write_text("chapter files\n")      # play.sh has Godot read them in first
        if len(came) < len(lack): bad = 1; say("%s: %d of them didn't come%s. The chapter plays the way it did before." % (r["title"], len(lack) - len(came), ", " + why if why else ""))
        else: say("%s: all here" % r["title"])
    return bad


if __name__ == "__main__": sys.exit(main())
