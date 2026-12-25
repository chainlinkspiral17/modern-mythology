#!/usr/bin/env python3
"""angles_page_audit.py — Hero Studio's ANGLES page opens with saved paintings in place (2026-12-24, Andy: "angles not loading on hero studui",
"failed to fetch"). A GATE: run by run_changed_audits.sh on every change and by run_all_audits.sh; nonzero exit fails. Seconds, no Godot, no picture maths.

A helper was used in one file and defined only in another. Nobody saw it: a fresh copy has no paintings, and the line runs only for a painted room
whose set was built again. So this makes stand-in paintings for EVERY place, in a temporary folder, and asks for the page's list as the page does:

  as they are now · from an earlier set · one waiting for a newer set · painted by an older step of the tool · nothing painted yet ·
  one that came back from the painter and was never finished, because the tool stopped on it (2026-12-25, the water tower)

and then with one place's notes cut short, as a save can leave them: only that place may say so. It also reads the files behind the page for names that are
used and defined nowhere (the slip itself). Run it before pushing anything in tools/splat or hero_uploader:

  python3 godot/tools/audit/angles_page_audit.py"""
import ast, builtins, importlib.util, json, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parent.parent; SPLAT = TOOLS / "splat"; sys.path.insert(0, str(SPLAT)); bad = []
PIC = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360606060000000050001a5f645400000000049454e44ae426082")


def undefined(f):
    """names a file reads that neither it nor Python defines: a NameError that waits for the one case that gets there"""
    t = ast.parse(f.read_text(encoding="utf-8")); have = set(dir(builtins)) | {"__file__", "__name__"}; read = []
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): have.add(n.name)
        elif isinstance(n, ast.arg): have.add(n.arg)
        elif isinstance(n, ast.Name): (read.append((n.id, n.lineno)) if isinstance(n.ctx, ast.Load) else have.add(n.id))
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                if a.name == "*": return []                    # recipes take all of touch.py
                have.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name: have.add(n.name)
        elif isinstance(n, (ast.Global, ast.Nonlocal)): have.update(n.names)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name: have.add(n.name)
    return sorted({(l, x) for x, l in read if x not in have})


def studio(root):
    """the page's own code, with its paintings folder in a temporary place"""
    s = importlib.util.spec_from_file_location("angle_studio_under_test", SPLAT / "angle_studio.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    m.GODOT = root; m.WORK = root / "assets/concept/scenes/angles"; m.SPLATS = root / "assets/3d/splats"; m.mend.WORK = m.WORK; m.python = lambda: ""; m.godot = lambda: ""; return m


def paint(work, plan, name, state):
    w = work / name; at = [a["at"] for a in plan["angles"]]; n = max(1, min(8, len(at)))
    if state == "nothing painted yet": return
    for d in ("ask", "painted"): (w / d).mkdir(parents=True, exist_ok=True)
    if state == "from an earlier set": at = [[x + .5 for x in a[:3]] + a[3:] for a in at]
    elif state == "as they are now": at = [a.get("was", a["at"]) for a in plan["angles"]]
    for k in range(n):
        for p in ("v%03d.png", "ask/v%03d.png", "ask/v%03d.back.png", "painted/v%03d.png"): (w / (p % k)).write_bytes(PIC)
        (w / ("painted/v%03d.json" % k)).write_text(json.dumps({"outlines": .8, "elsewhere": .1, "shifted": 2, "good": k != 1, "take": 1 if state.startswith("painted by") else 9}))
    (w / "views.json").write_text(json.dumps([{"k": k, "pos": a[:3], "rot": a[3:5], "fov": a[5]} for k, a in enumerate(at[:n])]))
    (w / "names.json").write_text(json.dumps([a["name"] for a in plan["angles"]])); (w / "set.json").write_text(json.dumps({"set": (plan.get("painted_on") or ["000000000000"])[-1]}))
    if state == STOPPED: [(w / ("painted/v%03d.%s" % (n - 1, e))).unlink() for e in ("png", "json")]
    if state == "one waiting for a newer set": (w / "next").mkdir(exist_ok=True); (w / "next/moved.json").write_text(json.dumps({str(k): .3 for k in range(n)}))


STOPPED = "the last one came back and was never finished"
files = [SPLAT / f for f in ("angle_studio.py", "angle_tool.py", "paid.py", "patch.py", "running.py", "paint_set.py", "walls.py", "set_fix.py", "in_shots.py", "supports.py", "views_to_splat.py", "patches/titles/titles.py")]
for f in files:
    if f.exists(): bad += ["%s:%d uses %s, which is defined nowhere in it" % (f.name, l, x) for l, x in undefined(f)]
plans = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((SPLAT / "plans").glob("*.json"))}; cost = {"high": .12}
for state in ("as they are now", "from an earlier set", "one waiting for a newer set", "painted by an older step of the tool", "nothing painted yet", STOPPED):
    with tempfile.TemporaryDirectory() as t:
        S = studio(Path(t)); S.WORK.mkdir(parents=True)
        for name, plan in plans.items(): paint(S.WORK, plan, name, state)
        try: got = json.loads(json.dumps(S.places(cost)))["places"]
        except Exception as e: bad.append("the page does not open (%s): %s: %s" % (state, type(e).__name__, e)); continue
        if {p["id"] for p in got} != set(plans): bad.append("%d of %d places on the page (%s)" % (len(got), len(plans), state))
        for p in got:
            want = 0 if state == "nothing painted yet" else max(1, min(8, len(plans[p["id"]]["angles"]))); n = sum(bool(a["painted"]) for a in p["angles"])
            if p.get("unread"): bad.append("%s can't be read (%s): %s" % (p["id"], state, p["unread"]))
            elif state == STOPPED and p["late"] != [want - 1]: bad.append("%s would sell a picture again that is paid for: angle %d came back, and the page offers to finish %s" % (p["id"], want, p["late"] or "none"))
            elif state != STOPPED and p["late"]: bad.append("%s calls finished paintings unfinished (%s): %s" % (p["id"], state, p["late"]))
            elif n != want - (state == STOPPED): bad.append("%s shows %d of its %d paintings (%s)" % (p["id"], n, want, state))
        if state == "as they are now":                          # a save cut one note short
            one = sorted(plans)[0]; (S.WORK / one / "painted/v000.json").write_text('{"outl')
            try: sick = [p["id"] for p in S.places(cost)["places"] if p.get("unread")]
            except Exception as e: sick = ["the whole page: %s" % e]
            if sick != [one]: bad.append("one place with a broken note took down: %s" % (sick or "nothing, and does not say so"))
for b in bad[:40]: print("  ✗ " + b)
print("angles_page_audit: %d places, 6 kinds of saved paintings, %d faults" % (len(plans), len(bad))); sys.exit(bool(bad))
