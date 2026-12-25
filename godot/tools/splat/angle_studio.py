"""angle_studio.py — ANGLES, the section of Hero Studio that paints a place
from many angles and builds one splat of it (hero_uploader/angles.html).

DRAFT 1 (2026-12-23). Andy: "The key's in my tool." / "Make it a section of the
Hero Tool" / "We will need consistency and little variation between
generations." / "I don't want an unpainted set."

The page asks, this runs angle_tool.py for it, one job at a time, in the
background. Nothing is bought without `ok_cost` in the request, which the page
sends only after its own "this buys N pictures" question. Stdlib only; the
tool itself needs numpy, opencv and scipy, which SET UP puts in a folder of
their own (~/.cache/hero_studio_py) and nowhere else.
"""
import json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; PLANS = HERE / "plans"
WORK = GODOT / "assets" / "concept" / "scenes" / "angles"          # on the Drive with SAVE, never in git
SPLATS = GODOT / "assets" / "3d" / "splats"; ENV = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "hero_studio_py"
NAME = re.compile(r"^[a-z0-9_]+$"); NEEDS = ["numpy", "opencv-python-headless", "scipy"]
_job = {"running": False, "what": "", "place": "", "log": [], "ok": None, "started": 0}; _lock = threading.Lock(); _proc = [None]; _stop = [False]; _py = [None]


def python():
    """a python that has what the tool needs, or None"""
    if _py[0]: return _py[0]
    for p in (sys.executable, str(ENV / "bin" / "python"), str(ENV / "Scripts" / "python.exe")):
        if os.path.exists(p) and subprocess.run([p, "-c", "import numpy, cv2, scipy"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: _py[0] = p; return p
    return None


def godot():
    b = os.environ.get("GODOT_BIN", "")
    if b and shutil.which(b): return b
    for c in ("godot4", "godot", "godot4.6", "godot-4"):
        if shutil.which(c): return c
    if shutil.which("flatpak") and subprocess.run(["flatpak", "info", "org.godotengine.Godot"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: return "flatpak run org.godotengine.Godot"
    return ""


def _url(p):
    p = Path(p)
    if not p.exists(): return None
    at = "/assets/" + p.relative_to(GODOT / "assets").as_posix() if (GODOT / "assets") in p.parents else "/" + p.relative_to(GODOT / "tools").as_posix()
    return "%s?%d" % (at, p.stat().st_mtime)


def _art(plan):
    """the finished background, or its concept picture while the background isn't cut yet (angle_tool.py art_of picks the same one)"""
    a = GODOT / plan.get("art", "")
    return _url(a if a.is_file() else GODOT / "assets/concept/meshy" / a.stem / "front.png") if plan.get("art") else None


def places(cost_each):
    out = []
    for f in sorted(PLANS.glob("*.json")):
        plan = json.loads(f.read_text(encoding="utf-8")); w = WORK / f.stem; a = []
        for k, v in enumerate(plan["angles"]):
            note = w / "painted" / ("v%03d.json" % k); a.append({"k": k, "name": v["name"], "blocking": _url(w / ("v%03d.png" % k)), "ask": _url(w / "ask" / ("v%03d.png" % k)), "painted": _url(w / "painted" / ("v%03d.png" % k)), "check": json.loads(note.read_text()) if note.exists() else None})
        old = sum(1 for x in a if x["painted"] and (w / "ask" / ("v%03d.back.png" % x["k"])).exists() and (x["check"] or {}).get("take") != 2)      # finished by the old step, which laid stretched paint over them: they can be done again for nothing
        splat = SPLATS / (f.stem + ".walk.bin"); looks = [_url(x) for x in sorted(w.glob("look*.jpg"))]
        out.append({"id": f.stem, "title": plan["title"], "order": plan.get("order", 99), "art": _art(plan), "test": plan.get("test", 4), "more": plan.get("more", ""), "angles": a, "redo": old, "splat_mb": round(splat.stat().st_size / 1e6, 1) if splat.exists() else None, "looks": looks})
    out.sort(key=lambda p: p["order"]); return {"places": out, "python": bool(python()), "godot": godot(), "cost_each": cost_each, "job": job()}


def job():
    with _lock: return dict(_job, log=_job["log"][-60:], seconds=round(time.time() - _job["started"]) if _job["running"] else 0)


def _say(line):
    print("angles: " + line, flush=True)
    with _lock: _job["log"].append(line)


def _run(cmd):
    env = dict(os.environ, PYTHONUNBUFFERED="1"); _proc[0] = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env=env, cwd=str(GODOT.parent)); last = []
    for line in _proc[0].stdout:
        line = line.rstrip()
        if line: last.append(line); _say(line[:400])
    code = _proc[0].wait(); _proc[0] = None
    if _stop[0]: raise RuntimeError("stopped")
    if code: raise RuntimeError(last[-1][:400] if last else "stopped with code %d" % code)


def _stale(plan, w):
    """the cameras or the stand-in set have changed since these angles were photographed"""
    if not (w / "views.json").exists(): return True
    code = "import sys, json; sys.path.insert(0, sys.argv[1]); import angle_tool as t; print(t.set_id(json.load(open(sys.argv[2]))))"
    now = subprocess.run([python(), "-c", code, str(HERE), str(plan)], stdout=subprocess.PIPE, text=True).stdout.strip(); f = w / "set.json"
    return bool(now) and (not f.exists() or json.loads(f.read_text()).get("set") != now)


def throw_away(place, ks):
    """(2026-12-25) paintings that are wrong stop lending their paint: each goes, with the half-painted picture it was
    asked from and the painter's own picture, into painted/thrown/<when>/. Nothing is deleted: it was bought."""
    w = WORK / place; dest = w / "painted" / "thrown" / time.strftime("%Y%m%d-%H%M%S"); n = 0
    for k in ks:
        for f in [w / "painted" / ("v%03d.%s" % (k, e)) for e in ("png", "json", "fits.png")] + [w / "ask" / ("v%03d.%s" % (k, e)) for e in ("png", "open.png", "txt", "back.png")]:
            if f.exists():
                dest.mkdir(parents=True, exist_ok=True); os.replace(f, dest / (f.parent.name + "_" + f.name)); n += 1 if f.parent.name == "painted" and f.suffix == ".png" and not f.name.endswith(".fits.png") else 0
    return n


def _work(what, place, req):
    try:
        if what == "setup":
            _say("Setting up a folder for the picture maths: %s" % ENV); _run([sys.executable, "-m", "venv", str(ENV)]); _run([str(ENV / "bin" / "python"), "-m", "pip", "install", "--only-binary", ":all:", *NEEDS]); _py[0] = None
            if not python(): raise RuntimeError("the packages went in but do not load; send Claude the lines above")
        else:
            py = python()
            if not py: raise RuntimeError("press SET UP first")
            plan = PLANS / (place + ".json"); w = WORK / place; w.mkdir(parents=True, exist_ok=True); g = godot()
            tool = lambda do, *more: _run([py, str(HERE / "angle_tool.py"), do, "--out", str(w), "--plan", str(plan), "--name", place, *(["--godot", g] if g else []), *more])
            if what in ("shoot", "paint", "redo", "build") and (what == "shoot" or _stale(plan, w)):
                if not g: raise RuntimeError("Godot was not found; set GODOT_BIN to its path and start the Studio again")
                _say("Placing the camera at every angle. A Godot window opens for a moment."); tool("shoot")
            if what == "redo": _say("Making the paintings again from the painter's own pictures. This buys nothing."); tool("redo")
            if what == "paint":
                f = w / "order.json"; turn = json.loads(f.read_text()) if f.exists() else []; req["angles"].sort(key=lambda k: turn.index(k) if k in turn else 99)      # closest things first: far angles take their paint from near ones
                if 0 not in req["angles"] and not (w / "painted" / "v000.png").exists(): raise RuntimeError("the set of this place has changed since angle 1 was painted: paint angle 1 again first")
                for k in req["angles"]:                                  # a painting that is being done again must not lend its paint to the others meanwhile
                    for e in ("png", "json"):
                        f = w / "painted" / ("v%03d.%s" % (k, e))
                        if f.exists(): (w / "painted" / "before").mkdir(exist_ok=True); os.replace(f, w / "painted" / "before" / f.name)
                for i, k in enumerate(req["angles"]):
                    if _stop[0]: raise RuntimeError("stopped")
                    _say("Painting %d of %d: %s%s" % (i + 1, len(req["angles"]), json.loads(plan.read_text())["angles"][k]["name"], ", fresh: nothing carried over" if req.get("fresh") or k == 0 else "")); tool("paint", "--to", str(k), "--model", req["model"], "--quality", req["quality"], "--yes", *(["--fresh"] if req.get("fresh") else []))
                    note = json.loads((w / "painted" / ("v%03d.json" % k)).read_text())
                    if not note["good"]:
                        _say("Angle %d has a second %s in it." % (k + 1, " and a second ".join(note["twice"])) if note.get("twice") else "In angle %d, %d%% of the picture shows something other than the set has there. Paint from those parts would land on the wrong things." % (k + 1, round(100 * note.get("elsewhere", 0))))
                        raise RuntimeError("angle %d strays from the set, so I stopped before buying more. Look at it: if it is right to your eye it counts, just leave it unticked and paint the others. Paint it again only if things stand in the wrong places." % (k + 1))
                if 0 in req["angles"]:
                    rest = [x for x in range(len(json.loads(plan.read_text())["angles"])) if x not in req["angles"] and (w / "painted" / ("v%03d.png" % x)).exists()]
                    if rest: _say("Angle 1 sets the look, and %d other angle%s still carr%s the old angle 1's paint. If the new look is the one, tick %s, THROW AWAY, and paint %s again." % (len(rest), "s" if len(rest) > 1 else "", "y" if len(rest) > 1 else "ies", "them" if len(rest) > 1 else "it", "them" if len(rest) > 1 else "it"))
            if what == "build": _say("Building the splat"); tool("build"); [x.unlink() for x in w.glob("look*.jpg")]; _say("Looking at it in the game's renderer"); tool("look", "--frames", "24")
        with _lock: _job.update(running=False, ok=True)
        _say("Done.")
    except Exception as ex:  # noqa: BLE001
        with _lock: _job.update(running=False, ok=False)
        _say("Stopped: %s" % ex)


def start(req, models, qualities):
    what, place = str(req.get("what", "")), str(req.get("place", ""))
    if what == "stop":
        _stop[0] = True; p = _proc[0]
        if p: p.terminate()
        return {"job": job()}
    if what not in ("setup", "shoot", "paint", "redo", "build", "throw"): raise ValueError("unknown step")
    if what != "setup" and not (NAME.match(place) and (PLANS / (place + ".json")).exists()): raise ValueError("unknown place")
    if what == "paint":
        n = len(json.loads((PLANS / (place + ".json")).read_text())["angles"]); ks = sorted({int(k) for k in req.get("angles", [])})
        if not ks or ks[0] < 0 or ks[-1] >= n: raise ValueError("pick at least one angle")
        if ks[0] != 0 and not (WORK / place / "painted" / "v000.png").exists(): raise ValueError("paint the first angle first: it sets the look for all the others")
        if req.get("ok_cost") is not True: raise ValueError("the cost was not confirmed")
        if req.get("model") not in models or req.get("quality") not in qualities: raise ValueError("unknown model or quality")
        req = {"angles": ks, "model": req["model"], "quality": req["quality"], "fresh": req.get("fresh") is True}
    if what == "throw":
        n = len(json.loads((PLANS / (place + ".json")).read_text())["angles"]); ks = sorted({int(k) for k in req.get("angles", [])})
        if not ks or ks[0] < 0 or ks[-1] >= n: raise ValueError("tick the angles to throw away")
        with _lock:
            if _job["running"]: raise ValueError("one step at a time: %s is still running" % _job["what"])
        got = throw_away(place, ks); return {"job": job(), "thrown": got}
    with _lock:
        if _job["running"]: raise ValueError("one step at a time: %s is still running" % _job["what"])
        _stop[0] = False; _job.update(running=True, what=what, place=place, log=[], ok=None, started=time.time())
    threading.Thread(target=_work, args=(what, place, req), daemon=True).start(); return {"job": job()}


def take_picture(place, k, data):
    """a painting made elsewhere comes in by hand (drop it on the angle)"""
    if not (NAME.match(place) and (PLANS / (place + ".json")).exists()): raise ValueError("unknown place")
    if not data[:4] in (b"\x89PNG", b"RIFF") and data[:2] != b"\xff\xd8": raise ValueError("that is not a PNG, JPEG or WebP picture")
    py = python(); w = WORK / place
    if not py or not (w / "views.json").exists(): raise ValueError("press SHOW THE ANGLES first")
    (w / "ask").mkdir(exist_ok=True); f = w / "ask" / ("v%03d.back.png" % int(k)); f.write_bytes(data)
    r = subprocess.run([py, str(HERE / "angle_tool.py"), "take", "--out", str(w), "--plan", str(PLANS / (place + ".json")), "--to", str(int(k)), "--picture", str(f)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: raise RuntimeError(r.stdout.strip().splitlines()[-1])
    return {"ok": True, "says": r.stdout.strip().splitlines()[-1]}
