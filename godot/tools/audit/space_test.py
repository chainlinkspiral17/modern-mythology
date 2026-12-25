#!/usr/bin/env python3
"""space_test.py — FREE SPACE never loses a picture (2026-12-25, Andy: "Yes, build it"). A GATE: nonzero exit fails.

Builds a small made-up project in a temp folder, with this checkout's own
space.py, meshy_pipeline.py, drive_guard.py and ANGLES code, and a stand-in for
rclone whose "Drive" is another folder. Never near the real Drive. Covered:
files missing on the Drive, changed (same size), half uploaded, two of one
name, a stale manifest; a connection lost partway and an answer cut off; a
shared drive; a full disk; a stop between the note and the clearing; SAVE,
drive-pull, the painted counts and new names afterwards; bringing it back.

  python3 godot/tools/audit/space_test.py            # with the stand-in
  python3 godot/tools/audit/space_test.py --rclone   # the stand-in hands the work to the real rclone, between two folders
"""
import hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
REAL = "--rclone" in sys.argv

FAKE = r'''#!/usr/bin/env python3
import fnmatch, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
DRIVE = Path(os.environ["FAKE_DRIVE"]); C = json.load(open(os.environ["FAKE_CONF"])); a = sys.argv[1:]; REAL = os.environ.get("FAKE_REAL")
here = lambda p: str(DRIVE / p[len("gdrive:"):]) if p.startswith("gdrive:") else p
def count(k):
    f = Path(os.environ["FAKE_CONF"] + "." + k); n = int(f.read_text()) + 1 if f.exists() else 1; f.write_text(str(n)); return n
if a[:2] == ["config", "dump"]: print(json.dumps(C.get("config", {"gdrive": {"type": "drive", "token": "{}"}}))); sys.exit(0)
if a[:1] == ["listremotes"]: print("gdrive:"); sys.exit(0)
if a[0] == "lsjson" and "-M" in a: print(json.dumps([{"Name": "ModernMythology", "IsDir": True, "ID": "1", "Metadata": {"owner": "me@example.com"}}])); sys.exit(0)
open(os.environ["FAKE_CONF"] + ".log", "a").write(json.dumps(a) + "\n")
if a[0] == "lsjson":
    if C.get("ls_dies_at") and count("ls") >= C["ls_dies_at"]: print("[\n{\"Path\":\"x", end=""); print("dial tcp: network is unreachable", file=sys.stderr); sys.exit(1)
    if REAL:
        r = subprocess.run([REAL] + [here(x) for x in a if x != "--drive-skip-shortcuts"], capture_output=True, text=True); out, code = r.stdout, r.returncode; sys.stderr.write(r.stderr)
    else:
        d = Path(here(a[1])); code = 0
        if not d.is_dir(): print("ERROR : directory not found", file=sys.stderr); sys.exit(3)
        out = json.dumps([{"Path": p.relative_to(d).as_posix(), "Name": p.name, "Size": p.stat().st_size, "IsDir": False, "Hashes": {"md5": hashlib.md5(p.read_bytes()).hexdigest()}} for p in sorted(d.rglob("*")) if p.is_file()])
    if code == 0:
        rows = json.loads(out); rows += [dict(x, Hashes={"md5": "0" * 32}) for x in rows if any(x["Path"].endswith(t) for t in C.get("twice", []))]; out = json.dumps(rows)
    if C.get("cut_off"): out = out[:len(out) // 2]
    print(out); sys.exit(code)
if a[0] == "copy":
    if C.get("copy_dies_at") and count("copy") >= C["copy_dies_at"]: print("network is unreachable", file=sys.stderr); sys.exit(1)
    if REAL: sys.exit(subprocess.run([REAL] + [here(x) for x in a if x != "--drive-skip-shortcuts"]).returncode)
    src, dst = Path(here(a[1])), Path(here(a[2])); o = a[3:]; val = lambda k: [o[i + 1] for i, x in enumerate(o) if x == k]
    names = None
    for k in ("--files-from", "--files-from-raw"):
        for f in val(k): names = [x for x in open(f).read().splitlines() if x]
    ex = val("--exclude") + [x for f in val("--exclude-from") for x in open(f).read().splitlines() if x]
    out = lambda n: any(n == re.sub(r"\\(.)", r"\1", e[1:]) if e.startswith("/") else ("/" + n).find("/" + e.split("/")[0] + "/") >= 0 for e in ex)
    suffix = next((x.split("=", 1)[1] for x in o if x.startswith("--suffix=")), None)
    if not src.is_dir(): print("directory not found", file=sys.stderr); sys.exit(3)
    for n in names if names is not None else [p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()]:
        s, t = src / n, dst / n
        if not s.is_file() or out(n) or (t.exists() and ("--ignore-existing" in o or t.read_bytes() == s.read_bytes())): continue
        t.parent.mkdir(parents=True, exist_ok=True)
        if t.exists() and suffix: t.rename(t.with_name(t.stem + suffix + t.suffix))
        shutil.copy2(s, t)
    sys.exit(0)
sys.exit("stand-in: " + " ".join(a))
'''

A = "godot/assets/concept/scenes/angles/"
M = "godot/assets/concept/meshy/"
H = "godot/assets/3d/characters/heroes/"
bad = []


def check(what, ok, more=""):
    print(("ok    " if ok else "FAIL  ") + what + ("" if ok else "   " + str(more)[:400]))
    if not ok:
        bad.append(what)


class World:
    """the made-up project, its Drive, and the modules loaded from it"""

    def __init__(s, conf=None, link=""):
        s.top = Path(tempfile.mkdtemp(prefix="space_test_")).resolve(); s.root = s.top / "repo"; s.far = None
        if link: s.far = Path(tempfile.mkdtemp(prefix="space_test_", dir=link)).resolve(); (s.far / "repo").mkdir(); s.root.symlink_to(s.far / "repo")      # the project on another disk, a link where it used to be
        s.drive = s.top / "drive"; t = s.root / "godot/tools"
        s.home = s.top / "home"; s.home.mkdir()
        (t / "splat/plans").mkdir(parents=True); (t / "splat/packs").mkdir()
        for f in ("space.py", "meshy_pipeline.py", "drive_guard.py", "meshy_integrity.py", "splat/paid.py", "splat/angle_studio.py", "splat/patch.py", "splat/running.py"):
            shutil.copy(SRC / f, t / f)
        s.write("godot/tools/meshy_roster.json", json.dumps({"defaults": {}, "entries": [{"slug": x, "name": x.title(), "kind": "hero"} for x in ("frasier", "john", "marty", "imp")]}))
        s.write("godot/resources/music/liner_notes.json", '{"art": ["res://assets/concept/meshy/vol8_pier/front.png"]}')
        s.write("godot/scripts/x.gd", "extends Node\n"); s.write(".gitignore", "godot/.godot/\n**/*.import\n*.png\n*.glb\nbuilds/\ngodot/tools/.*\n")
        plan = lambda n: json.dumps({"title": n.title(), "angles": [{"name": "a%d" % k, "at": [0, 0, 0, 0, 0]} for k in range(2)]})
        for p in ("diner", "van", "attic"):
            s.write("godot/tools/splat/plans/%s.json" % p, plan(p))
            for k in range(2):
                s.big(A + "%s/v%03d.png" % (p, k)); s.big(A + "%s/ask/v%03d.back.png" % (p, k)); s.big(A + "%s/ask/v%03d.ref.png" % (p, k)); s.big(A + "%s/fuse/v%03d.png" % (p, k))
                if p != "attic" or k == 0: s.big(A + "%s/painted/v%03d.png" % (p, k))            # the attic isn't finished
                s.big(A + "%s/sets/one/painted/v%03d.png" % (p, k)); s.big(A + "%s/sets/one/ask/v%03d.back.png" % (p, k)); s.big(A + "%s/painted/before/v%03d.png" % (p, k))
            s.write(A + "%s/views.json" % p, json.dumps([{"k": k, "pos": [0, 0, 0], "rot": [0, 0], "fov": 60, "keep": 1} for k in range(2)])); s.write(A + "%s/set.json" % p, '{"set": "now"}'); s.write(A + "%s/sets/one/views.json" % p, "[]")
        s.big(A + "diner/sets/owed/ask/v001.back.png"); s.write(A + "diner/sets/owed/views.json", "[]")          # paid for, never finished
        s.write("godot/tools/splat/packs/van.json", json.dumps({"title": "van", "reads": ["painted/v*.png", "fuse/v000.png"], "makes": [], "steps": []}))
        for h in ("frasier", "john", "marty", "imp"): s.big(H + "_full/%s.glb" % h, 5000); s.big(H + "%s.glb" % h, 700)
        s.write(H + "_full/frasier.kept.json", '{"tris": 1}'); s.big(H + "_full/nobody.glb", 5000)                # its lighter model isn't here
        s.big(M + "marty/marty_front_openai_x_01.png"); shutil.copy(s.root / (M + "marty/marty_front_openai_x_01.png"), s.root / (M + "marty/front.png")); s.big(M + "marty/marty_front_openai_x_02.png"); s.big(M + "vol8_pier/front.png"); s.big("godot/assets/bg/room.png")
        for p in [*(s.root / "godot/assets").rglob("*.png")]:
            s.godots_copy(p)
        s.godots_copy(s.root / "godot/assets/bg/deleted.png", note=False); s.write("godot/.godot/imported/strange_file.bin", "?")
        s.git("init", "-q"); s.git("add", "-A"); s.git("add", "-f", A + "van/painted/before/v000.png"); s.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")
        fake = s.top / "bin/rclone"; fake.parent.mkdir(); fake.write_text(FAKE); fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        s.conf = s.top / "conf.json"; s.set(**(conf or {}))
        s.was = dict(os.environ); os.environ.update(FAKE_DRIVE=str(s.drive), FAKE_CONF=str(s.conf), PATH=str(fake.parent) + os.pathsep + os.environ["PATH"], HOME=str(s.home), XDG_CACHE_HOME=str(s.home / ".cache"))
        for k in [k for k in os.environ if k.upper().startswith("RCLONE_") or k.startswith("MM_DRIVE")]: del os.environ[k]
        if REAL: os.environ["FAKE_REAL"] = REALBIN
        for m in ("space", "meshy_pipeline", "drive_guard", "meshy_integrity", "paid", "angle_studio", "patch", "running"): sys.modules.pop(m, None)
        sys.path[:0] = [str(t), str(t / "splat")]
        import meshy_pipeline, space; s.mp, s.sp = meshy_pipeline, space
        assert Path(space.__file__).resolve() == (t / "space.py").resolve(), space.__file__
        space.godot_running = lambda: False
        # everything is saved, as SAVE does it
        r = s.mp.drive_push(); assert r["ok"], r

    def set(s, **kw):
        s.conf.write_text(json.dumps(kw))
        for k in ("ls", "copy"): Path(str(s.conf) + "." + k).unlink(missing_ok=True)

    def git(s, *a): subprocess.run(["git", "-C", str(s.root), *a], check=True, capture_output=True)
    def write(s, r, t): p = s.root / r; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)
    def big(s, r, n=900): p = s.root / r; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(hashlib.sha512(r.encode()).digest() * (n // 64 + 1))
    def godots_copy(s, p, note=True):
        res = "res://" + p.relative_to(s.root / "godot").as_posix(); n = "%s-%s" % (p.name, hashlib.md5(res.encode()).hexdigest()); c = s.root / "godot/.godot/imported"; c.mkdir(parents=True, exist_ok=True); (c / (n + ".ctex")).write_bytes(b"c" * 400); (c / (n + ".md5")).write_text("m")
        if note: Path(str(p) + ".import").write_text('[remap]\npath="res://.godot/imported/%s.ctex"\n' % n)
    def files(s, top=None): top = top or s.root; return {p.relative_to(top).as_posix(): hashlib.md5(p.read_bytes()).hexdigest() for p in top.rglob("*") if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix() and p.name not in (".cleared.json", ".drive_owner", ".gdignore")}
    def copies(s): return {p.name for p in (s.root / "godot/.godot/imported").iterdir()}
    def all(s): return {g["id"]: [p["id"] for p in g["pieces"]] for g in s.sp.survey() if g["pieces"] and not g["locked"]}
    def clear(s, picks=None): return s.sp.clear(s.mp, picks or s.all(), wait=True)["job"]
    def there(s, r): return (s.root / r).exists()
    def on(s, r): return s.drive / "ModernMythology" / r
    def end(s):
        os.environ.clear(); os.environ.update(s.was); sys.path[:] = [p for p in sys.path if not p.startswith(str(s.top))]; shutil.rmtree(s.top); s.far and shutil.rmtree(s.far)


REALBIN = shutil.which("rclone") or ""


def straight():
    w = World(); sp = w.sp; before, drive = w.files(), w.files(w.drive); man = (w.root / "godot/tools/drive_manifest.json").read_bytes(); picks = w.all()
    n0 = {p["id"]: (p["earlier"][0]["n"], p["aside"]) for p in __import__("angle_studio").places({})["places"]}
    check("looking changes nothing", w.files() == before)
    check("the unfinished place is not on the list", "attic" not in picks["earlier"] + picks["working"], picks)
    check("an original whose lighter model isn't here is not on the list", "heroes/nobody" not in picks["originals"] and len(picks["originals"]) == 4, picks["originals"])
    j = w.clear(picks); after = w.files(); went = {r for r in before if r not in after}
    check("it finished", j["ok"] and not j["kept"], j)
    want = {H + "_full/%s.glb" % h for h in ("frasier", "john", "marty", "imp")} | {A + "%s/%s%03d%s" % (p, d, k, e) for p in ("diner", "van") for k in (0, 1) for d, e in (("sets/one/painted/v", ".png"), ("sets/one/ask/v", ".back.png"), ("painted/before/v", ".png"), ("ask/v", ".ref.png"), ("fuse/v", ".png"))} - {A + "van/painted/before/v000.png", A + "van/fuse/v000.png"}
    lost = {r for r in went if not r.startswith("godot/.godot/") and not r.endswith(".import")}
    check("exactly the finished pieces went: not the paid picture, not what git keeps, not what a pack reads", lost == want, (lost - want, want - lost))
    check("everything else is as it was", all(after[r] == before[r] for r in after if r in before) and not [r for r in after if r not in before], [r for r in after if before.get(r) != after[r]])
    check("nothing on the Drive changed", w.files(w.drive) == drive)
    key = lambda r: "%s-%s.ctex" % (Path(r).name, hashlib.md5(("res://" + r[6:]).encode()).hexdigest()); c = w.copies()
    check("Godot keeps its copies of what the game shows, and of what isn't understood", {key("godot/assets/bg/room.png"), key(M + "vol8_pier/front.png"), "strange_file.bin"} <= c, c)
    check("Godot's other copies went", len(c) == 5, c)
    check("Godot is kept out of the paintings, not out of the game's own pictures", w.there("godot/assets/concept/scenes/.gdignore") and w.there(M + "marty/.gdignore") and not w.there(M + "vol8_pier/.gdignore") and not w.there("godot/assets/concept/.gdignore"))
    a, b = (w.root / (M + "marty/" + n) for n in ("front.png", "marty_front_openai_x_01.png")); check("the take and the choice are one file now, the other take is untouched", a.samefile(b) and (w.root / (M + "marty/marty_front_openai_x_02.png")).stat().st_nlink == 1)
    # what SAVE, drive-pull and the pages make of it
    check("SAVE has nothing to upload, and its list still holds every cleared file", w.mp.drive_pending() == [] and w.mp.drive_push()["ok"] and (w.root / "godot/tools/drive_manifest.json").read_bytes() == man)
    r = w.mp.drive_pull(); check("drive-pull leaves them on the Drive and says so", r["ok"] and w.files() == after and any("free space" in x for x in r["steps"]), r["steps"])
    (w.root / (A + "diner/painted/v000.png")).unlink(); w.mp.drive_pull(); check("drive-pull still brings what is really missing", w.there(A + "diner/painted/v000.png") and not w.there(A + "diner/sets/one/painted/v000.png"))
    st = __import__("angle_studio"); check("the ANGLES page counts the same earlier paintings", {p["id"]: (p["earlier"][0]["n"], p["aside"]) for p in st.places({})["places"]} == n0)
    check("nothing is offered to be bought again", all(p["late"] == [] for p in st.places({})["places"] if p["id"] != "attic"))
    # new pictures under old names
    f = w.root / (A + "diner/x/v000.png"); f.parent.mkdir(); f.write_bytes(b"new"); to = st._keep(f, w.root / (A + "diner/painted/before")); check("a painting put by later gets a name of its own", to.name == "v000-2.png", to)
    e = {"slug": "marty", "kind": "hero"}; (w.root / (M + "marty/marty_front_openai_x_02.png")).unlink(); check("a new take never gets the name of one on the Drive", w.mp.next_candidate_path(e, "front", "openai", "x").name.endswith("_03.png"))
    w.big(H + "_full/john.glb", 5000); (w.root / (H + "_full/john.glb")).write_bytes(b"another"); old = w.on(H + "_full/john.glb").read_bytes(); r = w.mp.drive_push(); kept = list(w.on(H + "_full").glob("john.before-*.glb")); check("even then SAVE keeps the older file on the Drive", r["ok"] and len(kept) == 1 and kept[0].read_bytes() == old and w.on(H + "_full/john.glb").read_bytes() == b"another", (r, kept))
    w.big(A + "diner/fuse/v000.png", 1500); r = w.mp.drive_push(); check("a splat built again saves its new working pictures, with no old copy kept", r["ok"] and w.on(A + "diner/fuse/v000.png").stat().st_size > 1400 and not list(w.on(A + "diner/fuse").glob("*before*")) and A + "diner/fuse/v000.png" not in sp.ledger()["files"], r)
    # back again
    j = sp.bring(w.mp, [["originals", "heroes/marty"]], wait=True)["job"]; check("one piece comes back, and only that one", j["ok"] and w.there(H + "_full/marty.glb") and not w.there(H + "_full/imp.glb"), j)
    n = sp.bring_under(w.root / (A + "diner/sets/one")); check("an earlier set comes back by itself when it is asked for", n == 4 and w.there(A + "diner/sets/one/painted/v001.png"))
    j = sp.bring(w.mp, "all", wait=True)["job"]; now = w.files(); check("everything comes back as it was", j["ok"] and all(now[r] == before[r] for r in want if not r.endswith(("john.glb", "diner/fuse/v000.png"))) and not sp.away(), (j, sp.away()))
    w.end()


def doubts():
    w = World(); d = lambda r: w.on(r)
    d(H + "_full/frasier.glb").unlink()                                                     # missing
    x = bytearray(d(H + "_full/john.glb").read_bytes()); x[7] ^= 1; d(H + "_full/john.glb").write_bytes(x)          # changed, same size
    d(H + "_full/marty.glb").write_bytes(d(H + "_full/marty.glb").read_bytes()[:2000])                              # half uploaded
    w.set(twice=["_full/imp.glb", "imp.glb"])                                               # two of one name, one of them different
    d(A + "diner/sets/one/painted/v000.png").unlink()
    (w.root / (A + "diner/fuse/v001.png")).write_bytes(b"changed here since")
    t = w.root / (A + "van/sets/one/painted/v001.png"); t2 = w.top / "elsewhere.png"; shutil.move(t, t2); t.symlink_to(t2)
    j = w.clear(); why = {k["title"]: k["why"] for k in j["kept"]}
    check("missing on the Drive: stays", w.there(H + "_full/frasier.glb") and "isn't on your Drive" in why.get("Frasier", ""), why)
    check("changed on the Drive: stays", w.there(H + "_full/john.glb") and "different" in why.get("John", ""), why)
    check("half uploaded: stays", w.there(H + "_full/marty.glb") and "whole" in why.get("Marty", ""), why)
    check("two of one name: stays", w.there(H + "_full/imp.glb"), why)
    check("one missing painting stays while its neighbours go", w.there(A + "diner/sets/one/painted/v000.png") and not w.there(A + "diner/sets/one/painted/v001.png"))
    check("changed here since SAVE: stays", w.there(A + "diner/fuse/v001.png"))
    check("a link is left alone", t.is_symlink() and t2.exists())
    check("the rest still went, and it says so", j["ok"] and not w.there(A + "van/ask/v000.ref.png"), j); w.end()


def lost():
    w = World(); before = w.files(); picks = {g: v for g, v in w.all().items() if g in w.sp.ON_DRIVE}; w.set(ls_dies_at=3); j = w.clear(picks); now = w.files(); led = w.sp.cleared()
    went = {r for r in before if r not in now and not r.endswith(".import")}
    check("connection lost partway: it stops and says so", not j["ok"] and "stopped answering" in j["why"], j)
    check("what went before that is written down, all the rest is here", went == set(led) and len(went) > 0 and w.there(A + "van/ask/v000.ref.png"), (len(went), len(led)))
    w.set(); j = w.clear(); check("the next press carries on", j["ok"]); have = w.sp.away()
    w.set(copy_dies_at=2); j = w.sp.bring(w.mp, "all", wait=True)["job"]; check("connection lost while bringing back: said, and nothing is forgotten", not j["ok"] and 0 < sum(x["n"] for x in w.sp.away()) < sum(x["n"] for x in have), j)
    w.set(); j = w.sp.bring(w.mp, "all", wait=True)["job"]; now = w.files(); check("then all of it is back", j["ok"] and all(now.get(r) == before[r] for r in before if "/.godot/" not in r and not r.endswith(".import")), [r for r in before if now.get(r) != before[r]][:4]); w.end()
    w = World(); b = w.files(); picks = {g: v for g, v in w.all().items() if g in w.sp.ON_DRIVE}; w.set(cut_off=True); j = w.clear(picks); check("an answer that is cut off counts for nothing", not j["ok"] and w.files() == b, j)
    w.set(config={"gdrive": {"type": "drive", "team_drive": "0AEnZu3oDWBFuUk9PVA"}}); j = w.clear(picks); check("a copy on a shared drive is no copy", not j["ok"] and w.files() == b and "own Drive" in j["why"], j)
    w.set(config={}); j = w.clear(picks); check("no Drive connection: nothing goes", not j["ok"] and w.files() == b, j); w.set()
    real = w.sp._write
    def full(d): raise OSError(28, "No space left on device")
    w.sp._write = full; j = w.clear(picks); check("a full disk: it can't be written down, so it stays", not j["ok"] and w.files() == b, j); w.sp._write = real
    unlink = Path.unlink
    def cut(p, *a, **k):
        if p.suffix == ".glb": raise KeyboardInterrupt()
        return unlink(p, *a, **k)
    Path.unlink = cut
    try: w.sp._clear_drive(w.mp, "originals", picks["originals"], w.sp._drive_pieces())
    except KeyboardInterrupt: pass
    finally: Path.unlink = unlink
    check("cut off between the note and the clearing: the file is here and counts as here", w.there(H + "_full/imp.glb") and not w.sp.cleared()); w.end()


def around():
    w = World(); sp = w.sp; b = w.root / "builds/steam_machine/ModernMythology.x86_64"; b.parent.mkdir(parents=True); b.write_bytes(b"x" * 5000)
    g = {x["id"]: x for x in sp.survey()}["build"]; check("the exported game is never ticked by itself", g["pieces"] and not g["ticked"] and not g["locked"])
    v = w.home / ".local/share/Steam/userdata/1/config/shortcuts.vdf"; v.parent.mkdir(parents=True); v.write_bytes(b'\0Exe\0"/home/deck/x/builds/steam_machine/ModernMythology.x86_64"\0')
    try: sp.survey(); sp.clear(w.mp, {"build": ["steam_machine"]}, wait=True); r = False
    except ValueError as ex: r = "Steam" in str(ex)
    check("it stays when Steam starts it", r and b.exists()); v.unlink(); sp.survey(); j = w.clear({"build": ["steam_machine"]}); check("and goes when it is asked for", j["ok"] and not b.exists() and w.files(w.drive), j)
    sp.godot_running = lambda: True
    try: sp.clear(w.mp, {"godot": ["takes"]}, wait=True); r = False
    except ValueError: r = True
    check("Godot's cache is left alone while Godot runs", r); sp.godot_running = lambda: False
    for p in (None, {}, {"nonsense": ["x"]}, {"godot": "takes"}):
        try: sp.clear(w.mp, p, wait=True); r = False
        except ValueError: r = True
        check("refused: %r" % (p,), r)
    w.big(H + "_full/new.glb"); w.big(H + "new.glb"); check("what SAVE hasn't sent yet isn't offered", "heroes/new" not in w.all()["originals"])
    # a model is never cut from the lighter one
    w.clear({"originals": ["heroes/imp"]}); w.mp.glb_budget = lambda p: (10 ** 7, 99999); w.mp.find_blender = lambda: ["false"]; w.mp.model_texture_settings = lambda *a, **k: 0; __import__("meshy_integrity").measure = lambda p: {}
    w.set(copy_dies_at=1); keep = shutil.copy(w.root / (H + "imp.glb"), w.top / "imp"); r = w.mp.slim_glb(w.root / (H + "imp.glb"), next(iter(w.mp.SLIM_BUDGET)), log=lambda *a: 0)
    check("a cleared original is never replaced by the lighter model", not r["ok"] and not w.there(H + "_full/imp.glb"), r); w.end()


def linked():
    """Andy, 2026-12-25: the project moves to his second disk, with a link where it was"""
    shm = "/dev/shm" if os.path.isdir("/dev/shm") and os.stat("/dev/shm").st_dev != os.stat(tempfile.gettempdir()).st_dev else tempfile.gettempdir()
    w = World(link=shm); sp = w.sp; old = w.top / "repo-old"; shutil.copytree(w.far / "repo", old, symlinks=True); was = w.files(old); before = w.files(w.far / "repo"); d = shutil.disk_usage(w.far)
    check("through a link: the free space is that of the disk it is on" + ("" if shm == "/dev/shm" else " (no second disk here to tell them apart)"), abs(sp.state()["disk"]["total"] - d.total) == 0 and sp.state()["folder"] == str(w.far / "repo"), sp.state()["disk"])
    j = w.clear(); check("through a link: it clears, and a second copy of the project beside it is untouched", j["ok"] and not j["kept"] and not w.there(H + "_full/imp.glb") and w.files(old) == was, j)
    link = w.root / (A + "diner/painted/before/v000.png"); check("a name asked for through the link counts as used", sp.taken(link) and not sp.taken(str(link) + "x"))
    check("SAVE and drive-pull through the link", w.mp.drive_push()["ok"] and w.mp.drive_pull()["ok"] and not w.there(H + "_full/imp.glb"))
    # moved back to where it was: the list of what was cleared goes along
    w.root.unlink(); shutil.copytree(w.far / "repo", w.root, symlinks=True); r = subprocess.run([sys.executable, str(w.root / "godot/tools/meshy_pipeline.py"), "space", "--back", "all"], capture_output=True, text=True)
    check("moved again after clearing: everything still comes back", r.returncode == 0 and all(w.files().get(k) == v for k, v in before.items() if "/.godot/" not in k and not k.endswith(".import")), r.stdout + r.stderr); w.end()


def readers():
    """no script of the game loads a picture under assets/concept through Godot's copy, but for those named in the liner notes"""
    sys.path.insert(0, str(SRC)); sys.modules.pop("space", None); import space
    odd = []
    for top in ("scripts", "scenes", "autoload"):
        for p in (SRC.parent / top).rglob("*"):
            if p.suffix in (".gd", ".tscn", ".tres") and p.relative_to(SRC.parent).as_posix() not in space.FILE_READERS and re.search(rb"assets/concept(?![/\w.-]*meshy/[\w-]+/)", p.read_bytes()): odd.append(p.name)
    check("only the known scripts read the concept folders, and those open the file itself", not odd, odd)
    for f in space.FILE_READERS: t = (SRC.parent / f).read_text(); check(f + " opens the file itself", not re.search(r"\bload\((?:DIR|marks_file)", t) and ("Image.load_from_file" in t or "get_file_as_string" in t))


if __name__ == "__main__":
    t = time.time()
    for f in (straight, doubts, lost, around, linked, readers):
        print("── " + f.__name__); f()
    print("space_test · %s · %.0f s" % ("%d FAILED" % len(bad) if bad else "all good", time.time() - t)); sys.exit(1 if bad else 0)
