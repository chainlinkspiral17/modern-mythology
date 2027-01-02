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
import importlib.util, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import running            # ends a step whole, with all it started
import paid               # pictures that came back and were never finished: they are never bought twice
sys.path.append(str(Path(__file__).resolve().parent.parent)); import space      # what was cleared to free space, and is on the Drive only
import patch as mend      # small faults mended by recipe (patch.py); needs no picture maths until it runs

HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; PLANS = HERE / "plans"
WORK = GODOT / "assets" / "concept" / "scenes" / "angles"          # on the Drive with SAVE, never in git
SPLATS = GODOT / "assets" / "3d" / "splats"; ENV = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "hero_studio_py"
NAME = re.compile(r"^[a-z0-9_]+$"); NEEDS = ["numpy", "opencv-python-headless", "scipy"]
_job = {"running": False, "what": "", "place": "", "log": [], "ok": None, "started": 0, "now": None, "todo": [], "landed": 0}; _lock = threading.Lock(); _proc = [None]; _stop = [False]; _py = [None]; _titles = None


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


def _keep(f, folder):
    """moves a file into a folder and never writes over one that is there (angle_tool.py keep)"""
    folder.mkdir(parents=True, exist_ok=True); a, _, e = f.name.partition("."); n = 1; to = folder / f.name
    while space.taken(to): n += 1; to = folder / ("%s-%d.%s" % (a, n, e))
    os.replace(f, to); return to


def spots(angle):
    """where the pictures of an angle may have been taken from: where it stands now, and where it stood before its set was fitted to them ("was"). The same as in angle_tool.py, which needs the picture maths"""
    return [angle["at"]] + ([angle["was"]] if "was" in angle else [])


def _older(plan, w):
    """the pictures here were painted from other camera spots than the plan has now: its set was built again since (angles added at the end change nothing for them). None, or the views they belong to"""
    f = w / "views.json"
    if not f.exists() or not any((w / "painted").glob("v[0-9][0-9][0-9].png")): return None
    views = json.loads(f.read_text()); at = [v["at"] for v in plan["angles"]]
    done = [int(q.name[1:4]) for q in (w / "painted").glob("v[0-9][0-9][0-9].png")]; at_ = {v["k"]: v["pos"] + v["rot"] for v in views}
    if "painted_on" in plan and all(k in at_ and k < len(at) and any(all(abs(p - q) < .002 for p, q in zip(at_[k], c)) for c in spots(plan["angles"][k])) for k in done): return None      # a set built again round these very paintings: they come along by themselves (angle_tool.py built_round)
    same = len(views) <= len(at) and all(abs(p - q) < .002 for v, a in zip(views, at) for p, q in zip(v["pos"] + v["rot"], a))
    return None if same and not (w / "next" / "moved.json").exists() else views


def _due(place, w):
    """the painted angles a recipe can still mend: not patched yet, or patched and the painting not finished from that copy"""
    if not (w / "views.json").exists(): return []
    note = lambda k: w / "painted" / ("v%03d.json" % k)
    return [k for k, made in mend.state(place, w / "ask").items() if (w / "painted" / ("v%03d.png" % k)).exists() and not (made and note(k).exists() and json.loads(note(k).read_text()).get("patched"))]


def _place(f):
    """what the page shows of one place"""
    plan = json.loads(f.read_text(encoding="utf-8")); w = WORK / f.stem; a = []; q = w / "walls.json"; seen = json.loads(q.read_text(encoding="utf-8")) if q.exists() else {}
    older = _older(plan, w); names = plan["angles"]
    if older: q = w / "names.json"; old_names = json.loads(q.read_text(encoding="utf-8")) if q.exists() else []; names = [{"name": old_names[i] if i < len(old_names) else "angle %d of the earlier set" % (i + 1)} for i in range(len(older))]
    for k, v in enumerate(names):
        note = w / "painted" / ("v%03d.json" % k); a.append({"k": k, "name": v["name"], "blocking": _url(w / ("v%03d.png" % k)), "ask": _url(w / "ask" / ("v%03d.png" % k)), "painted": _url(w / "painted" / ("v%03d.png" % k)), "check": json.loads(note.read_text()) if note.exists() else None, **seen.get(str(k), {})})
    blind = lambda c: plan.get("reach", 50) > 100 and not c.get("good") and "as_far" not in c      # an exterior called a stray before the check could judge views from far off
    old = sum(1 for x in a if x["painted"] and (w / "ask" / ("v%03d.back.png" % x["k"])).exists() and (blind(x["check"] or {}) or (x["check"] or {}).get("take", 1) < (6 if plan.get("inside") or plan.get("reach", 50) <= 100 else 8 if not (x["check"] or {}).get("good") and not (HERE / "packs" / (f.stem + ".json")).exists() else 3 if (x["check"] or {}).get("twice") else 2)))      # finished or checked by an older step (angle_tool.py TAKE): they can be done again for nothing. 7: an outdoor one that strays may only have been drawn too high, and is put back now (not where the game's own pack is made from the finish as it is)
    splat = SPLATS / (f.stem + ".walk.bin"); looks = [_url(x) for x in sorted(w.glob("look*.jpg"))]
    due = _due(f.stem, w); idle = not older and not (_job["running"] and _job["place"] == f.stem); late = sorted(k for k in paid.owed(w) if k < len(a)) if idle else []; again = [k for k in paid.again(w) if k < len(a) and k not in late] if idle else []
    for x in a: x["patched"] = bool((x["check"] or {}).get("patched"))
    return {"id": f.stem, "title": plan["title"], "order": plan.get("order", 99), "art": _art(plan), "test": plan.get("test", 4), "more": plan.get("more", ""), "angles": a, "redo": old, "late": late, "again": again, "patches": len(due), "older": bool(older), "earlier": [{"name": s.name, "n": len(list((s / "painted").glob("v[0-9][0-9][0-9].png"))) + len(space.gone(s / "painted", "v[0-9][0-9][0-9].png"))} for s in sorted([*(w / "sets").glob("*"), *(w / "older").glob("*")], key=lambda s: s.stat().st_mtime) if not (s / "all_in_use").exists()], "aside": len(list((w / "painted" / "older_set").glob("v*.png"))) + len(space.gone(w / "painted" / "older_set", "v*.png")) if (w / "painted" / "older_set").exists() else 0, "splat_mb": round(splat.stat().st_size / 1e6, 1) if splat.exists() else None, "looks": looks}


def _unread(f, e):
    """a place that can't be read just now (a file cut off by a save, a fault of ours): it stays on the list and says so, and every other place works. One such place had taken the whole page down (2026-12-24, "angles not loading")"""
    try: plan = json.loads(f.read_text(encoding="utf-8"))
    except Exception: plan = {}
    a = [{"k": k, "name": str(v.get("name", "")), "blocking": None, "ask": None, "painted": _url(WORK / f.stem / "painted" / ("v%03d.png" % k)), "check": None} for k, v in enumerate(plan.get("angles", []))]
    return {"id": f.stem, "title": plan.get("title", f.stem), "order": plan.get("order", 99), "art": None, "test": 4, "more": "", "angles": a, "redo": 0, "late": [], "again": [], "patches": 0, "older": False, "earlier": [], "aside": 0, "splat_mb": None, "looks": [], "unread": "%s: %s" % (type(e).__name__, str(e)[:200])}


def _title_tool():
    """patches/titles/titles.py: Volume 6's title pictures without the palms (Andy: "Swap them")"""
    global _titles
    if _titles is None:
        s = importlib.util.spec_from_file_location("title_patches", HERE / "patches/titles/titles.py"); _titles = importlib.util.module_from_spec(s); s.loader.exec_module(_titles)
    return _titles


def titles():
    """how the title pictures stand on this machine, for the panel under the places: None when none of them is here, or when it can't be told"""
    try:
        t = _title_tool(); a = GODOT / "assets"; s = t.state(a); made = [n for n, m in s["pictures"].items() if m]
        pics = [{"name": n, "url": _url(a / t.GAME / Path(t.OF[n][0]).name) if s["on"] and m else _url(a / t.OF[n][0])} for n, m in s["pictures"].items()]
        return {"of": len(pics), "made": len(made), "on": s["on"], "pictures": pics} if pics else None
    except Exception as e:  # noqa: BLE001 — the angles come first: the page opens without this panel
        print("angles: the title pictures could not be looked at: %s: %s" % (type(e).__name__, e), flush=True); return None


def places(cost_each):
    out = []
    for f in sorted(PLANS.glob("*.json")):
        try: out.append(_place(f))
        except Exception as e: out.append(_unread(f, e))
    out.sort(key=lambda p: p["order"]); return {"places": out, "python": bool(python()), "godot": godot(), "cost_each": cost_each, "titles": titles(), "job": job()}


def job():
    with _lock: return dict(_job, log=_job["log"][-60:], lines=len(_job["log"]), seconds=round(time.time() - _job["started"]) if _job["running"] else 0)


def _say(line):
    print("angles: " + line, flush=True)
    with _lock:
        _job["log"].append(line)
        if line.startswith("The picture is back") and _job["now"]: _job["now"] = dict(_job["now"], step="checking")


def _at(k=None, todo=(), landed=False):
    """which angle is at work, which wait, and one more that is finished: the page looks at these, not at the length of the log (which it gets the last 60 lines of)"""
    with _lock: _job.update(now=None if k is None else {"k": k, "step": "painting"}, todo=list(todo), landed=_job["landed"] + bool(landed))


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


def _buy(tool, w, k, req):
    """one picture. When the tool falls over after it came back, the picture is paid for and saved, and the message says so"""
    f = w / "ask" / ("v%03d.back.png" % k); was = f.stat().st_mtime_ns if f.exists() else 0
    try: tool("paint", "--to", str(k), "--model", req["model"], "--quality", req["quality"], "--yes")
    except RuntimeError as e:
        if _stop[0] or not f.exists() or f.stat().st_mtime_ns == was: raise
        raise RuntimeError("the picture of angle %d came back and is saved, but I could not finish it (%s). You don't have to buy it again: send Claude this line, and once it is mended \"Finish\" does it for nothing" % (k + 1, e))


def _judge(w, k):
    """says how a new painting turned out, and stops before more is bought when it strays"""
    note = json.loads((w / "painted" / ("v%03d.json" % k)).read_text())
    if note["good"]: _say("Angle %d is done and matches." % (k + 1))
    elif note.get("unsure"): _say("Angle %d is done. This one can't be told by its outlines (too dark or too soft), so look at it yourself. It counts, and I go on." % (k + 1))
    else:
        _say("Angle %d has a second %s in it." % (k + 1, " and a second ".join(note["twice"])) if note.get("twice") else "In angle %d something solid hangs in the open sky, where the set has nothing." % (k + 1) if note.get("hanging") else "In angle %d, %d%% of the picture shows something other than the set has there. Paint from those parts would land on the wrong things." % (k + 1, round(100 * note.get("elsewhere", 0))))
        raise RuntimeError("angle %d strays from the set, so I stopped before buying more. Look at it: if it is right to your eye it counts, just leave it unticked and paint the others. Paint it again only if things stand in the wrong places." % (k + 1))


def _work(what, place, req):
    try:
        if what == "setup":
            _say("Setting up a folder for the picture maths: %s" % ENV); _run([sys.executable, "-m", "venv", str(ENV)]); _run([str(ENV / "bin" / "python"), "-m", "pip", "install", "--only-binary", ":all:", *NEEDS]); _py[0] = None
            if not python(): raise RuntimeError("the packages went in but do not load; send Claude the lines above")
        else:
            py = python()
            if not py: raise RuntimeError("press SET UP first")
            if what == "titles": _say("Patching the title pictures. This buys nothing, and your originals stay as they are."); _run([py, str(HERE / "patches/titles/titles.py"), "--game"])
        if what not in ("setup", "titles"):
            plan = PLANS / (place + ".json"); w = WORK / place; w.mkdir(parents=True, exist_ok=True); g = godot()
            tool = lambda do, *more: _run([py, str(HERE / "angle_tool.py"), do, "--out", str(w), "--plan", str(plan), "--name", place, *(["--godot", g] if g else []), *more])
            if what in ("shoot", "paint", "redo", "build") and (what == "shoot" or _stale(plan, w)):
                if not g: raise RuntimeError("Godot was not found; set GODOT_BIN to its path and start the Studio again")
                waits = w / "next" / "moved.json"
                if what == "shoot" or not waits.exists(): _say("Placing the camera at every angle. A Godot window opens for a moment."); tool("shoot")
                if waits.exists() and what == "paint": raise RuntimeError("the set of this place was built again after you painted it, and a new angle would not fit your paintings. They are all kept. Press \"Start on the newer set\" when you want to paint it anew; until then this place stays as it is")
            if what == "adopt":
                if (w / "next" / "moved.json").exists() and not _stale(plan, w / "next"): tool("adopt")
                elif not g: raise RuntimeError("Godot was not found; set GODOT_BIN to its path and start the Studio again")
                else: _say("Placing the camera at every angle. A Godot window opens for a moment."); tool("shoot", "--adopt")
            if what == "back":                                          # its pictures may have been cleared to free space
                for d in ("sets", "older"):
                    if (w / d / req["set"]).is_dir():
                        if space.gone(w / d / req["set"] / "painted") or space.gone(w / d / req["set"] / "ask"): _say("Bringing these paintings back from your Drive first")
                        space.bring_under(w / d / req["set"])
            if what == "back": _run([py, str(HERE / "angle_tool.py"), "back", "--out", str(w), "--name", req["set"]])
            if what == "patch":                                          # nothing is bought and nothing photographed: the paintings stay on the set they were painted on
                ks = _due(place, w)
                if not ks: raise RuntimeError("no picture here is waiting for a patch")
                _say("Patching %d picture%s. This buys nothing, and your originals stay as they are." % (len(ks), "s" if len(ks) > 1 else "")); _run([py, str(HERE / "patch.py"), place, "--angle", ",".join(str(k + 1) for k in ks)])
                left = mend.waiting(place, w / "ask"); ok = [k for k in ks if k not in left]
                if ok: _say("Finishing the patched pictures"); tool("redo", "--only", ",".join(map(str, ok)))
                if len(ok) < len(ks): raise RuntimeError("%d of %d could not be patched (see above). Their originals stay in use" % (len(ks) - len(ok), len(ks)))
            late = sorted(k for k in {*paid.owed(w), *paid.again(w)} if k < len(json.loads(plan.read_text())["angles"])) if what in ("redo", "paint") and not _older(json.loads(plan.read_text()), w) else []      # paid for and saved, and never finished, or finished badly by a step that is mended now
            owe = paid.owed(w) if late else {}
            for i, k in enumerate(late):                                 # nothing is bought: they are finished first, because the others go by their paint
                _at(k, late[i + 1:]); _say("Finishing angle %d, which you already paid for. This buys nothing." % (k + 1)); tool("redo", "--only", str(k)); _at(None, late[i + 1:], True)
                if what == "paint": _judge(w, k)
            if what == "redo" and (not late or _place(plan)["redo"]): _say("Making the paintings again from the painter's own pictures. This buys nothing."); tool("redo")
            if what == "paint": req["angles"] = [k for k in req["angles"] if k not in owe]
            if what == "paint" and req["angles"]:
                f = w / "order.json"; turn = json.loads(f.read_text()) if f.exists() else []; req["angles"].sort(key=lambda k: turn.index(k) if k in turn else 99)      # closest things first: far angles take their paint from near ones
                if 0 not in req["angles"] and not (w / "painted" / "v000.png").exists(): raise RuntimeError("the set of this place has changed since angle 1 was painted: paint angle 1 again first")
                put = {}
                for k in req["angles"]:                                  # a painting that is being done again must not lend its paint to the others meanwhile
                    for e in ("png", "json", "fits.png"):
                        f = w / "painted" / ("v%03d.%s" % (k, e))
                        if f.exists(): put[f] = _keep(f, w / "painted" / "before")
                def give_back():                                         # what was not painted again after all is in use again
                    again = {f.name[:4] for f in put if f.suffixes == [".png"] and f.exists()}
                    for f, t in put.items():
                        if f.name[:4] not in again and t.exists() and not f.exists(): os.replace(t, f)
                req["give_back"] = give_back
                for i, k in enumerate(req["angles"]):
                    if _stop[0]: raise RuntimeError("stopped")
                    _at(k, req["angles"][i + 1:])
                    _say("Painting %d of %d: %s" % (i + 1, len(req["angles"]), json.loads(plan.read_text())["angles"][k]["name"])); _buy(tool, w, k, req)
                    _at(None, req["angles"][i + 1:], True); _judge(w, k)
            if what == "build": _say("Building the splat"); tool("build"); [x.unlink() for x in w.glob("look*.jpg")]; _say("Looking at it in the game's renderer"); tool("look", "--frames", "24")
        with _lock: _job.update(running=False, ok=True)
        _say("Done.")
    except Exception as ex:  # noqa: BLE001
        try: req.get("give_back", lambda: None)()
        except OSError: pass
        with _lock: _job.update(running=False, ok=False)
        _say("Stopped: %s" % ex)


def start(req, models, qualities):
    what, place = str(req.get("what", "")), str(req.get("place", ""))
    if what == "stop":
        _stop[0] = True; p = _proc[0]
        if p: running.end(p)
        return {"job": job()}
    if what not in ("setup", "shoot", "paint", "redo", "build", "adopt", "back", "patch", "titles", "titles_old", "titles_new"): raise ValueError("unknown step")
    if what in ("titles_old", "titles_new"):                              # a note is all that changes: every picture stays where it is
        with _lock:
            if _job["running"]: raise ValueError("one step at a time: %s is still running" % _job["what"])
        t = _title_tool(); t.write(dict(t.notes(GODOT / "assets"), on=what == "titles_new"), GODOT / "assets"); return {"job": job(), "titles": titles()}
    if what not in ("setup", "titles") and not (NAME.match(place) and (PLANS / (place + ".json")).exists()): raise ValueError("unknown place")
    if what == "paint":
        n = len(json.loads((PLANS / (place + ".json")).read_text())["angles"]); ks = sorted({int(k) for k in req.get("angles", [])})
        if not ks or ks[0] < 0 or ks[-1] >= n: raise ValueError("pick at least one angle")
        if ks[0] != 0 and not (WORK / place / "painted" / "v000.png").exists() and 0 not in paid.owed(WORK / place): raise ValueError("paint the first angle first: it sets the look for all the others")
        if req.get("ok_cost") is not True: raise ValueError("the cost was not confirmed")
        if req.get("model") not in models or req.get("quality") not in qualities: raise ValueError("unknown model or quality")
        req = {"angles": ks, "model": req["model"], "quality": req["quality"]}
    if what == "back" and not (re.fullmatch(r"[a-z0-9-]+", str(req.get("set", ""))) and any((WORK / place / d / req["set"]).is_dir() for d in ("sets", "older"))): raise ValueError("there is no earlier set like that")
    with _lock:
        if _job["running"]: raise ValueError("one step at a time: %s is still running" % _job["what"])
        _stop[0] = False; _job.update(running=True, what=what, place=place, log=[], ok=None, started=time.time(), now=None, todo=[], landed=0)
    threading.Thread(target=_work, args=(what, place, req), daemon=True).start(); return {"job": job()}


def take_picture(place, k, data):
    """a painting made elsewhere comes in by hand (drop it on the angle)"""
    if not (NAME.match(place) and (PLANS / (place + ".json")).exists()): raise ValueError("unknown place")
    if not data[:4] in (b"\x89PNG", b"RIFF") and data[:2] != b"\xff\xd8": raise ValueError("that is not a PNG, JPEG or WebP picture")
    py = python(); w = WORK / place
    if not py or not (w / "views.json").exists(): raise ValueError("press SHOW THE ANGLES first")
    (w / "ask").mkdir(exist_ok=True); f = w / "ask" / ("v%03d.back.png" % int(k))
    for g in (f, *(f.with_name("v%03d.patch.%s" % (int(k), e)) for e in ("png", "json"))):
        if g.exists(): _keep(g, w / "ask" / "before")
    f.write_bytes(data)
    r = subprocess.run([py, str(HERE / "angle_tool.py"), "take", "--out", str(w), "--plan", str(PLANS / (place + ".json")), "--to", str(int(k)), "--picture", str(f)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: raise RuntimeError(r.stdout.strip().splitlines()[-1])
    return {"ok": True, "says": r.stdout.strip().splitlines()[-1]}
