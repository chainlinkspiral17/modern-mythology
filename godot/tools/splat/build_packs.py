#!/usr/bin/env python3
"""build_packs.py — the painted places, packed on the machine that plays them (draft 1, 2026-12-24).

Andy: "I don't want to put assets in the repo except for tests." / "the google
drive should have everything." A place built from Andy's painted angles needs
two or three big files that hold those paintings. They are never in git. This
makes them here, from the paintings this machine already has, or fetches the
paintings from the Drive first (reading only, never writing to it).

  python3 godot/tools/splat/build_packs.py              # whatever is missing or older than its paintings
  python3 godot/tools/splat/build_packs.py --check      # only says how things stand
  python3 godot/tools/splat/build_packs.py --again      # also what failed last time
  python3 godot/tools/splat/build_packs.py v5_riverfront

play.sh runs it before the game. If a place can't be made the game starts
anyway and leaves that shot out (SplatStage.gd, PaintedSet.gd look first).

ONE FILE PER PLACE, tools/splat/packs/NAME.json:
  title   what the player sees of it, in plain words
  angles  the folder of ANGLES it is made from, when that has another name
  makes   the files, from godot/assets/3d/splats/
  reads   the paintings and pictures it needs, from the place's ANGLES folder
          (godot/assets/concept/scenes/angles/NAME); a * is any name, but at
          least one must be there
  code    the scripts and plans it depends on, from godot/; STAGE.json#WING is
          only where that wing's cameras stand
  steps   the commands, one list of words each, run in godot/; or {"unless":
          "views.json", "do": [...]}, left out when that file is in the ANGLES
          folder already (the Drive holds pictures only). In a word:
          {python} the python with the picture maths (Hero Studio's SET UP),
          {godot} Godot's own command (alone, or inside a word like --godot={godot}), {place}, {angles}, {splats}, {work} a
          folder for scraps, kept between runs
A place is made again when a painting or a line of its code has changed.
Which is told by what is in them, not by their dates: a git pull gives every
file a new date.
"""
import argparse, fnmatch, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; ROOT = GODOT.parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import angle_studio
PACKS = HERE / "packs"; SPLATS = GODOT / "assets/3d/splats"; ANGLES = angle_studio.WORK
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "modern-mythology"; KNOWN = CACHE / "file_sums.json"


def say(*a): print("·", *a, flush=True)


class Sums:
    """what is in a file, remembered while its size and date stay the same"""
    def __init__(s):
        try: s.had = json.loads(KNOWN.read_text())
        except (OSError, ValueError): s.had = {}
        s.new = False

    def of(s, p):
        st = p.stat(); k = str(p); v = s.had.get(k)
        if not v or v[:2] != [st.st_size, st.st_mtime_ns]:
            h = hashlib.md5()
            with open(p, "rb") as f:
                for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
            v = s.had[k] = [st.st_size, st.st_mtime_ns, h.hexdigest()]; s.new = True
        return v[2]

    def keep(s):
        if s.new: CACHE.mkdir(parents=True, exist_ok=True); KNOWN.write_text(json.dumps(s.had))


def reads(r):
    """the files it needs, and the names nothing answers to"""
    here = ANGLES / r["angles"]; got, lack = [], []
    for w in r["reads"]:
        f = sorted(p for p in here.glob(w) if p.is_file()); got += f
        if not f: lack.append(w)
    want = on_drive(r)                                  # the Drive's own list knows how many there should be
    lack += [w for w in want if not (here / w).exists()]
    return got, lack


_list = [None]
def on_drive(r):
    if _list[0] is None:
        try: _list[0] = json.loads((HERE.parent / "drive_manifest.json").read_text()).get("files", {})
        except (OSError, ValueError): _list[0] = {}
    at = "godot/assets/concept/scenes/angles/%s/" % r["angles"]
    names = [k[len(at):] for k in _list[0] if k.startswith(at)]
    return [n for n in names if any(n.count("/") == w.count("/") and fnmatch.fnmatch(n, w) for w in r["reads"])]


def fetch(r, lack):
    """the missing ones from the Drive: copies down, touches nothing there, never writes over a file that is here"""
    import meshy_pipeline as mp
    rc = mp._rclone()
    if not rc or not mp.drive_configured(): return "this machine has no Drive connection (bash godot/tools/drive_setup.sh makes one)"
    say("%s: fetching %d of its paintings from the Drive …" % (r["title"], len(lack)))
    to = ANGLES / r["angles"]; to.mkdir(parents=True, exist_ok=True)
    cmd = [rc, "copy", "%s/godot/assets/concept/scenes/angles/%s" % (mp.DRIVE_REMOTE, r["angles"]), str(to), "--ignore-existing", "--transfers", "4"]      # drive-read
    for w in r["reads"]: cmd += ["--include", "/" + w]
    try: got = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired: return "the Drive took too long"
    return "" if got.returncode == 0 else "the Drive said: " + (got.stderr or got.stdout).strip()[-200:]


def cameras(f, wing):
    """where the cameras of a stage's wing stand: the rest of its direction may change without anything being made again"""
    try: beats = json.loads((GODOT / f).read_text())["beats"]
    except (OSError, ValueError, KeyError): return ""
    return json.dumps([[s.get(k) for k in ("from", "to", "look", "look_to", "fov")] for k_ in sorted(beats) for s in beats[k_] if isinstance(s, dict) and s.get("wing") == wing])


def stamp(r, files, sums):
    h = hashlib.sha1(json.dumps([r["steps"], r["makes"]]).encode())
    for c in r.get("code", []):
        if "#" in c: h.update(cameras(*c.split("#")).encode())
    for p in files + [GODOT / c for c in r.get("code", []) if "#" not in c]:
        h.update(p.name.encode()); h.update(sums.of(p).encode() if p.is_file() else b"-")
    return h.hexdigest()


def note(r): return SPLATS / (r["place"] + ".built.json")


def last(r):
    try: return json.loads(note(r).read_text())
    except (OSError, ValueError): return {}


def godot():
    """Godot's command as words, and as one line for a script that cuts it at the spaces: a path with a space in it gets a short name"""
    m = os.environ.get("MM_GODOT", ""); one = m or angle_studio.godot()
    if not one: return [], ""
    w = m.splitlines() if m else [one] if shutil.which(one) else one.split()
    if len(w) == 1 and " " in w[0]:
        short = CACHE / "godot"; CACHE.mkdir(parents=True, exist_ok=True)
        if short.is_symlink(): short.unlink()
        if not short.exists(): short.symlink_to(shutil.which(w[0]) or w[0])
        return w, str(short)
    return w, " ".join(w)


def make(r, now):
    """runs the steps. The files that were there come back if it goes wrong"""
    py = angle_studio.python(); gd, line = godot()
    if not py: return "the picture maths isn't set up here (Hero Studio, ANGLES, SET UP does it once)"
    if not gd and "{godot}" in json.dumps(r["steps"]): return "Godot wasn't found"
    work = CACHE / "packs" / r["place"]; work.mkdir(parents=True, exist_ok=True); SPLATS.mkdir(parents=True, exist_ok=True)
    was = {}
    for m in r["makes"]:
        if (SPLATS / m).exists(): was[m] = work / (m + ".was"); shutil.move(str(SPLATS / m), str(was[m]))
    say = {"python": py, "place": r["place"], "angles": str(ANGLES / r["angles"]), "splats": str(SPLATS), "work": str(work), "godot": line}
    log = work / "log.txt"; why = ""
    with open(log, "w") as f:
        for s in r["steps"]:
            if isinstance(s, dict):
                if (ANGLES / r["angles"] / s["unless"]).exists(): continue
                s = s["do"]
            cmd = []
            for w in s:
                if w == "{godot}": cmd += gd
                else:
                    for k, v in say.items(): w = w.replace("{%s}" % k, v)
                    cmd.append(w)
            f.write("\n$ " + " ".join(cmd) + "\n"); f.flush()
            try: code = subprocess.run(cmd, cwd=GODOT, stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, MM_NO_POST="1")).returncode
            except OSError as e: code = 1; f.write(str(e) + "\n")
            except KeyboardInterrupt: why = "stopped"; break
            if code: why = "a step failed; its log is %s" % log; break
    if not why:
        none = [m for m in r["makes"] if not (SPLATS / m).is_file()]
        if none: why = "%s didn't come out; the log is %s" % (", ".join(none), log)
    if why:
        for m in r["makes"]:
            if (SPLATS / m).exists(): (SPLATS / m).unlink()          # half a file, made just now by the step that failed
            if m in was: shutil.move(str(was[m]), str(SPLATS / m))
    else:
        for p in was.values(): p.unlink()
    if why != "stopped": note(r).write_text(json.dumps({"of": now, "ok": not why, "why": why, "at": time.strftime("%Y-%m-%d %H:%M")}))
    return why


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0]); p.add_argument("places", nargs="*"); p.add_argument("--check", action="store_true"); p.add_argument("--again", action="store_true"); a = p.parse_args()
    sums = Sums()
    for f in sorted(PACKS.glob("*.json")):
        r = json.loads(f.read_text()); r["place"] = f.stem; r.setdefault("angles", f.stem)
        if a.places and f.stem not in a.places: continue
        files, lack = reads(r)
        if lack and not a.check:
            why = fetch(r, lack); files, lack = reads(r)
            if lack: say("%s: %s. %d of its paintings aren't on this machine%s." % (r["title"], "kept as it was made last" if all((SPLATS / m).is_file() for m in r["makes"]) else "left out of the game for now", len(lack), ", and " + why if why else "")); continue
        now = stamp(r, files, sums); had = last(r); there = all((SPLATS / m).is_file() for m in r["makes"])
        if there and had.get("ok") and had.get("of") == now:
            if a.check: say("%s: ready" % r["title"])
            continue
        if a.check: say("%s: %s" % (r["title"], "%d paintings missing" % len(lack) if lack else "couldn't be made: " + had["why"] if had.get("of") == now and not had.get("ok") else "its paintings have changed" if there else "not made yet")); continue
        if had.get("of") == now and not had.get("ok") and not (a.again or a.places):
            say("%s: left out, as last time (%s). To try again: python3 godot/tools/splat/build_packs.py --again" % (r["title"], had.get("why", ""))); continue
        say("%s: making it from your paintings, once. This can take some minutes; Ctrl-C skips it and starts the game …" % r["title"])
        t = time.time(); why = make(r, now)
        say("%s: %s" % (r["title"], "left out for now (%s)" % why if why else "ready, %d seconds" % (time.time() - t)))
        if why == "stopped": break
    sums.keep(); return 0


if __name__ == "__main__": sys.exit(main())
