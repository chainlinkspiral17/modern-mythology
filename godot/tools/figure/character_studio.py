"""character_studio.py — CHARACTERS, the section of Hero Studio that makes a
model fit for a scene: a skeleton from Meshy, our bones and joints on top, and
the checks a figure has to pass before anybody stands it in a splat
(hero_uploader/characters.html).

DRAFT 1 (2026-12-24). Andy: "If we need characters with better rigging in
meshy going forward, include it in the hero tool." What Meshy does and does not
do, from its own docs that day: a rig is 5 credits, finger bones cost nothing
extra, it wants an A- or T-pose and at most 380,000 triangles; it has no bones
or shapes for a face. So the mouth stays ours (wrap_hero.py).

Nothing is bought without `ok_cost`, which the page sends only after its own
question. The key stays in meshy_pipeline.py's hands. Stdlib only here.
"""
import json, os, re, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; GODOT = HERE.parent.parent; sys.path.insert(0, str(HERE.parent / "splat"))
import angle_studio as an                                              # one job at a time for both sections, and the same python

HEROES = GODOT / "assets" / "3d" / "characters" / "heroes"; WORK = GODOT / "assets" / "concept" / "characters" / "checks"; RIGS = GODOT / "assets" / "3d" / "meshy" / "rigged"; SAID = GODOT / "resources" / "stages" / "figures.json"
NAME = re.compile(r"^[a-z0-9_]+$"); RIG_CREDITS = 5; V2 = "https://api.meshy.ai/openapi/v2/rigging"


def _said():
    return json.loads(SAID.read_text(encoding="utf-8")) if SAID.exists() else {}


def figures(roster):
    names = {Path(e["file"]).stem: e for e in roster["entries"] if e["kind"] == "hero"}; ok = _said(); cast = {}
    for f in (GODOT / "resources" / "stages" / "sets").glob("*.json"):
        for c in json.loads(f.read_text(encoding="utf-8")).get("cast", {}).values(): cast.setdefault(c["model"], []).append(f.stem)
    out = []
    for g in sorted(HEROES.glob("*.glb")):
        m = g.stem; live = m.endswith("_live"); base = m[:-5] if live else m
        if not live and (HEROES / (m + "_live.glb")).exists(): continue
        c = WORK / m / "check.json"; e = names.get(base) or names.get(re.sub(r"_(rig|apron|temple|frank)$", "", base)); chk = json.loads(c.read_text()) if c.exists() else None
        if chk: chk["old"] = abs(chk["made"] - g.stat().st_mtime) > 2
        out.append({"id": m, "name": e["name"] if e else base.replace("_", " "), "vol": (e or {}).get("vol", []), "live": live, "mb": round(g.stat().st_size / 1e6, 1), "check": chk, "sheet": an._url(WORK / m / "sheet.jpg"), "ok": ok.get(m, {}).get("ok"), "in": sorted(cast.get(m, []))})
    out.sort(key=lambda x: (not x["live"], not x["in"], min(x["vol"] or [99]), x["name"])); return {"figures": out, "python": bool(an.python()), "godot": an.godot(), "credits": RIG_CREDITS, "job": an.job()}


def _check(m):
    g = an.godot()
    if not g: raise RuntimeError("Godot was not found; set GODOT_BIN to its path and start the Studio again")
    an._say("Putting it through the checks. A Godot window opens for a moment."); an._run([an.python(), str(HERE / "check_character.py"), m, "--out", str(WORK / m), "--godot", g])


def _import():
    an._say("Godot is taking the new model in"); subprocess.run([*an.godot().split(), "--path", str(GODOT), "--headless", "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)


def _work(what, m, mp, key):
    try:
        if not an.python(): raise RuntimeError("press SET UP first")
        if what == "rig":
            src = HEROES / (m + ".glb"); head = {"Authorization": "Bearer " + key}; an._say("Sending %s to Meshy (%.0f MB)" % (m, src.stat().st_size / 1e6))
            r = mp.http_json("POST", V2, {"model_url": mp.data_uri(src, "model/gltf-binary"), "animation_type": "biped", "skeleton_template": "mixamo", "include_fingers": True, "height_meters": 1.8}, head, timeout=600); t = r.get("result") or r.get("id"); said = ""
            if not t: raise RuntimeError("Meshy gave no task back: %s" % json.dumps(r)[:200])
            an._say("Meshy task %s" % t); end = time.time() + 1800
            while True:
                if time.time() > end: raise RuntimeError("Meshy has not finished in half an hour; the task is %s" % t)
                time.sleep(6); d = mp.http_json("GET", V2 + "/" + t, None, head); s = "%s %s%%" % (d.get("status", "?").lower().replace("_", " "), d.get("progress", 0))
                if s != said: an._say("Rigging: " + s); said = s
                if d.get("status") in ("FAILED", "CANCELED", "EXPIRED"): raise RuntimeError("Meshy could not rig it: %s" % ((d.get("task_error") or {}).get("message") or d.get("status")))
                if d.get("status") == "SUCCEEDED": break
            url = (d.get("output") or d.get("result") or {}).get("rigged_character_glb_url")
            if not url: raise RuntimeError("Meshy finished without a model: %s" % json.dumps(d)[:300])
            got = RIGS / (m + ".glb"); mp.http_download(url, got); live = m + ("_live" if not (HEROES / (m + "_live.glb")).exists() else "_rig_live"); to = HEROES / (live + ".glb")
            an._say("Giving it the bones this game moves"); an._run([an.python(), str(HERE / "adopt_rig.py"), str(got), str(to)]); an._run([an.python(), str(HERE / "soft_joints.py"), str(to)])
            try: an._say("Making neck, arms and collar solid"); an._run([an.python(), str(HERE / "solid_body.py"), str(to)])
            except Exception as ex: an._say("The neck step could not read this figure (%s); the checks will say what that means" % ex)      # noqa: BLE001
            _import(); m = live
        _check(m)
        with an._lock: an._job.update(running=False, ok=True, place=m)
        an._say("Done.")
    except Exception as ex:  # noqa: BLE001
        with an._lock: an._job.update(running=False, ok=False)
        an._say("Stopped: %s" % ex)


def start(req, mp):
    what, m = str(req.get("what", "")), str(req.get("who", ""))
    if what in ("stop", "setup"): return an.start({"what": what}, [], [])
    if what not in ("rig", "check", "use", "not_yet") or not NAME.match(m) or not (HEROES / (m + ".glb")).exists(): raise ValueError("unknown step or model")
    if what in ("use", "not_yet"):
        d = _said(); d[m] = {"ok": time.strftime("%Y-%m-%d") if what == "use" else None}; SAID.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8"); return {"job": an.job()}
    key = None
    if what == "rig":
        if m.endswith("_live"): raise ValueError("this one has its bones already")
        if req.get("ok_cost") is not True: raise ValueError("the cost was not confirmed")
        key = mp.get_api_key("meshy", required=False)
        if not key: raise ValueError("no Meshy key yet: add it under KEYS on the first page")
    with an._lock:
        if an._job["running"]: raise ValueError("one step at a time: %s is still running" % an._job["what"])
        an._stop[0] = False; an._job.update(running=True, what=what, place=m, log=[], ok=None, started=time.time())
    threading.Thread(target=_work, args=(what, m, mp, key), daemon=True).start(); return {"job": an.job()}
