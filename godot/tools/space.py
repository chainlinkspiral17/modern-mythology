#!/usr/bin/env python3
"""space.py — FREE SPACE, the section of Hero Studio that clears finished
pieces from this machine (hero_uploader/space.html).

DRAFT 1 (2026-12-25). Andy: "modern mythology folder is close to 100 gigs.
Going to run out of space on the internal HD soon. Is there a good management
for that?" and, to a button that clears finished pieces after checking each
one against the Drive: "Yes, build it".

WHAT CAN GO (survey), and why it is safe:
  godot      Godot's own copies of paintings and takes under assets/concept.
             Nobody looks at those: the Studio reads the pictures themselves,
             and the game shows only the ones its files name (those stay).
             A .gdignore keeps Godot from copying them again.
  leftover   Godot's copies of files that were moved or deleted. Godot never
             clears its cache by itself.
  twins      a take that is byte for byte the picture chosen from it: the two
             names share one file from then on. No picture goes.
  originals  the full-size models the game's lighter ones were cut from
             (<kind>/_full/). On the Drive.
  earlier    earlier sets of a finished place and paintings replaced since.
             On the Drive.
  working    what the painter was shown and what the splat was built from, of
             finished places. On the Drive.
  build      builds/steam_machine, the exported game. One command makes it
             again; it stays when a Steam shortcut starts it.

THE RULES
  1. A piece that lives on the Drive goes only when Google, asked at that very
     moment, lists a file of that name with the same size and the same md5 as
     the file here, read again from the disk. drive_manifest.json has to agree.
     Missing, different, two of one name, half a file, no answer: it stays.
  2. drive_guard first proves the folder is on Andy's own Drive. A file on a
     shared drive is not a backup.
  3. Nothing here writes to the Drive. Every rclone line is a read.
  4. What is cleared is written down (.cleared.json, this machine only) before
     it goes. drive_pull leaves those files on the Drive, the ANGLES page still
     counts them, and bring() puts them back.
  5. The name of a cleared file is never used again (taken): SAVE would put
     the new file over the old one on the Drive.
  6. Files git tracks, links, and pictures a paid and unfinished angle still
     needs are never touched.

  python3 godot/tools/meshy_pipeline.py space              # what could go; changes nothing
  python3 godot/tools/meshy_pipeline.py space --back all   # everything cleared comes back (or: a group, or part of a name)
Tested by tools/audit/space_test.py, on a made-up project with a stand-in for
the Drive.
"""
import fnmatch, hashlib, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GODOT = TOOLS.parent
ROOT = GODOT.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
LEDGER = TOOLS / ".cleared.json"
MANIFEST = TOOLS / "drive_manifest.json"
CONCEPT = GODOT / "assets" / "concept"
ANGLES = CONCEPT / "scenes" / "angles"
TAKES = CONCEPT / "meshy"
CACHE = GODOT / ".godot" / "imported"
BUILD = ROOT / "builds" / "steam_machine"
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
GB = 2 ** 30                  # as df and du count
SPARE = 2 * GB               # bringing something back leaves at least this much room on the disk

GROUPS = {
    "godot": ("Godot's copies of pictures the game never shows",
              "Godot keeps its own copy of every painting and take in the project. Hero Studio reads your pictures themselves, and the game never opens these copies. Your pictures stay.", True),
    "leftover": ("Godot's leftovers",
                 "Copies of files that have been moved or deleted since. Godot never clears them by itself.", True),
    "twins": ("Second copies of pictures you chose",
              "Each picture you chose is saved twice, as the take and as the choice. Both names stay and share one file.", True),
    "originals": ("Full-size originals of your models",
                  "The game uses the lighter models cut from these. If a model has to be cut again, its original comes back from your Drive by itself.", True),
    "earlier": ("Earlier paintings of finished places",
                "Paintings of an earlier set, and ones you painted again. The ANGLES page still counts them, and brings them back when you ask for them there.", True),
    "working": ("Working pictures of finished places",
                "What the painter was shown, and the pictures the splat was built from. Your paintings stay.", True),
    "build": ("The exported copy of the game",
              "Only needed if you start the game from your Steam library. It isn't on your Drive: godot/tools/build_steam_machine.sh makes it again.", False),
}
ON_DRIVE = ("originals", "earlier", "working")
_lock = threading.RLock()
_seen = {"at": 0.0, "groups": None}
_job = {"running": False, "what": "", "say": "", "done": 0, "total": 0, "freed": 0, "kept": [], "ok": None, "why": "", "started": 0.0, "finished": 0.0}
_stop = [False]


class NoAnswer(Exception):
    """the Drive could not be asked"""


class Halt(Exception):
    """the person pressed stop"""


# ── what is written down ──────────────────────────────────────────────

_led = {"stamp": None, "data": None}


def _stamp(p):
    try:
        s = p.stat()
        return (s.st_mtime_ns, s.st_size, s.st_ino)
    except OSError:
        return None


def ledger():
    """{"quiet": bool, "files": {path from the repo's top: {size, md5, group, piece, at}}}. A file that is here again is not cleared."""
    with _lock:
        now = _stamp(LEDGER)
        if _led["data"] is None or _led["stamp"] != now:
            try:
                d = json.loads(LEDGER.read_text(encoding="utf-8"))
                assert isinstance(d.get("files"), dict)
            except (OSError, ValueError, AssertionError, AttributeError):
                d = {"files": {}}
            _led.update(stamp=now, data=d)
        return _led["data"]


def cleared():
    return {r: m for r, m in ledger()["files"].items() if not (ROOT / r).exists()}


def _write(data):
    """whole or not at all: a full disk or a power cut leaves the old list"""
    with _lock:
        tmp = LEDGER.with_name(LEDGER.name + ".new")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=0, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, LEDGER)
        _led.update(stamp=_stamp(LEDGER), data=data)


_man = {"stamp": None, "files": {}}


def manifest():
    """what SAVE has written down as held by the Drive"""
    with _lock:
        now = _stamp(MANIFEST)
        if _man["stamp"] != now or now is None:
            try:
                files = json.loads(MANIFEST.read_text(encoding="utf-8")).get("files", {})
            except (OSError, ValueError):
                files = {}
            _man.update(stamp=now, files=files)
        return _man["files"]


def _rel(p):
    """its path from the repo's top; ValueError when it isn't in the repo"""
    a = Path(os.path.abspath(p))
    if ROOT in a.parents:
        return a.relative_to(ROOT).as_posix()
    return (Path(os.path.realpath(a.parent)) / a.name).relative_to(ROOT).as_posix()      # the same folder by another way (a link to it)


def taken(p):
    """is this name in use, here or on the Drive? A new file under the name of a cleared one would be saved over it."""
    if os.path.exists(p):
        return True
    try:
        r = _rel(p)
    except ValueError:                       # a work folder outside the project
        return False
    return r in manifest() or r in ledger()["files"]


def gone(folder, pattern="*"):
    """the names in this folder that were cleared and are on the Drive only"""
    try:
        at = _rel(folder) + "/"
    except ValueError:
        return []
    return sorted(r[len(at):] for r in cleared() if r.startswith(at) and "/" not in r[len(at):] and fnmatch.fnmatch(r[len(at):], pattern))


def write_over(rels):
    """of the files SAVE is about to upload: those that would replace a different, cleared one on the Drive (taken() keeps this from happening; this is the net under it)"""
    had = ledger()["files"]
    return [r for r in rels if r in had and had[r].get("group") != "working" and (ROOT / r).is_file() and md5(ROOT / r) != had[r].get("md5")]


def forget(rels):
    """SAVE has put these files on the Drive as they are here now: a note about what was cleared under the same name no longer holds"""
    d = ledger()
    left = {r: m for r, m in d["files"].items() if r not in set(rels)}
    if len(left) != len(d["files"]):
        _write(dict(d, files=left))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ── Godot's cache ─────────────────────────────────────────────────────

COPY = re.compile(r"^.+-([0-9a-f]{32})(?=\.|_|$)")        # name.png-<md5 of its res:// path>.ctex
NAMED = re.compile(rb"assets/concept/([A-Za-z0-9_./-]+)")
FILE_READERS = {"scripts/vn/SplatStage.gd", "scripts/vn/TitlePatch.gd"}      # they open the picture itself, never Godot's copy (space_test.py checks that no other script joins them unseen)


def named_by_game():
    """folders of concept/meshy the game's own files point at: Godot's copies of those stay"""
    out = set()
    for top in ("resources", "scenes", "scripts", "autoload"):
        for dp, dn, fn in os.walk(GODOT / top):
            dn[:] = [d for d in dn if d not in ("substrates",)]
            for f in fn:
                if not f.endswith((".gd", ".json", ".tscn", ".tres", ".cfg")):
                    continue
                p = Path(dp) / f
                if p.relative_to(GODOT).as_posix() in FILE_READERS:
                    continue
                try:
                    out.update(m.decode() for m in NAMED.findall(p.read_bytes()))
                except OSError:
                    pass
    slugs = {m.split("/")[1] for m in out if m.startswith("meshy/") and m.count("/") >= 1 and m.split("/")[1]}
    return slugs, any(m.startswith("scenes") for m in out)


def quiet_folders():
    """the folders under assets/concept that Godot has no business in"""
    slugs, scenes = named_by_game()
    out = [] if scenes or not (CONCEPT / "scenes").is_dir() else [CONCEPT / "scenes"]
    if TAKES.is_dir():
        out += sorted(d for d in TAKES.iterdir() if d.is_dir() and not d.is_symlink() and d.name not in slugs)
    return out


def keep_quiet():
    """after the first clearing: folders made since are kept from Godot too (the Studio calls this when it starts)"""
    if ledger().get("quiet"):
        for d in quiet_folders():
            _hush(d)


def _hush(d):
    f = d / ".gdignore"
    if not f.exists():
        try:
            f.touch()
        except OSError:
            pass


def _cache():
    """Godot's copies, told apart: {"godot": {paintings: [...], takes: [...]}, "leftover": [...]}, and the notes beside the pictures. Anything not understood is left alone."""
    if not CACHE.is_dir():
        return {}, [], []
    quiet = {str(q) for q in quiet_folders()}
    live, still = set(), {}
    side = []
    names = re.compile(rb"imported/[^\"\r\n]*?-([0-9a-f]{32})[._]")
    for dp, dn, fn in os.walk(GODOT):
        here = Path(dp)
        if here == GODOT:
            dn[:] = [d for d in dn if d not in (".godot", ".git")]
        inside = next((q for q in (str(here), *map(str, here.parents)) if q in quiet), None)
        for f in fn:
            res = "res://" + (here / f).relative_to(GODOT).as_posix()
            ks = {hashlib.md5(res.encode()).hexdigest()}
            if f.endswith(".import"):
                # what the note beside a file points at counts as in use, also when that file was moved there with its note
                try:
                    ks = {m.decode() for m in names.findall((here / f).read_bytes())} | {hashlib.md5(res[:-7].encode()).hexdigest()}
                except OSError:
                    pass
                if inside:
                    side.append(here / f)
            if inside:
                for k in ks:
                    still.setdefault(k, "paintings" if inside == str(CONCEPT / "scenes") else "takes")
            else:
                live |= ks
    mine, left = {}, []
    for e in os.scandir(CACHE):
        m = COPY.match(e.name)
        if not m or not e.is_file(follow_symlinks=False) or m[1] in live:
            continue
        x = (e.path, e.stat(follow_symlinks=False).st_size)
        if m[1] in still:
            mine.setdefault(still[m[1]], []).append(x)
        else:
            left.append(x)
    return mine, left, side


# ── the pieces ────────────────────────────────────────────────────────

def _tracked():
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", "godot/assets", "builds"], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return set(r.stdout.decode("utf-8", "replace").split("\0")) if r.returncode == 0 else None


def _plain(p):
    """a real file of this project: no link anywhere on the way to it"""
    try:
        return p.is_file() and not p.is_symlink() and Path(os.path.realpath(p)) == Path(os.path.realpath(ROOT)) / _rel(p)
    except (OSError, ValueError):
        return False


def _pack_reads():
    """[(folder, pattern)]: what the painted places are packed from before every play (splat/packs). Clearing one would only fetch it again"""
    out = []
    for f in sorted((TOOLS / "splat" / "packs").glob("*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        out += [(r.get("angles", f.stem), w) for w in r.get("reads", [])]
    return out


V = re.compile(r"v\d{3}\.png")


def _place_files(w, plan):
    """({earlier: [...], working: [...]}) of a finished place, or nothing: every angle is painted, and no picture waits that was paid for and never finished"""
    sys.path.insert(0, str(TOOLS / "splat")) if str(TOOLS / "splat") not in sys.path else None
    import paid
    n = len(plan.get("angles", []))
    done = [k for k in range(n) if (w / "painted" / ("v%03d.png" % k)).is_file()]
    if not n or len(done) < n or (w / "next").exists() or paid.owed(w) or paid.again(w):
        return {}
    pics = lambda d, deep=False: [p for p in (d.rglob("*") if deep else d.glob("*")) if p.suffix.lower() in PICTURES]
    old = []
    for top in ("sets", "older"):
        for s in sorted((w / top).glob("*")) if (w / top).is_dir() else []:
            if not s.is_dir():
                continue
            back = {p.name[:4] for p in (s / "ask").glob("v[0-9][0-9][0-9].back.png")}
            if any(not (s / "painted" / (v + ".png")).exists() for v in back):
                continue                       # a picture that was paid for and never finished sits in here (paid.py looks for it)
            old += pics(s, True)
    for d in ("painted/before", "painted/before_patch", "painted/older_set", "painted/laid_over", "ask/before"):
        old += pics(w / d)
    work = pics(w / "fuse") + pics(w / "fill") + [p for p in (w / "ask").glob("v*.png") if re.fullmatch(r"v\d{3}\.ref\d?\.png", p.name)]
    return {"earlier": old, "working": work}


def _drive_pieces():
    """{group: {piece: {"title", "files": [Path]}}} of what could go because the Drive has it. Not checked yet"""
    out = {g: {} for g in ON_DRIVE}
    have = manifest()
    tracked = _tracked()
    if tracked is None:                      # git can't say what is its own: nothing goes
        return out
    try:
        names = {e["slug"]: e.get("name") or e["slug"] for e in json.loads((TOOLS / "meshy_roster.json").read_text(encoding="utf-8")).get("entries", [])}
    except (OSError, ValueError, KeyError):
        names = {}
    ok = lambda p: _rel(p) in have and _rel(p) not in tracked and _plain(p)
    for kind in ("characters/heroes", "characters/demons", "props"):
        d = GODOT / "assets" / "3d" / kind / "_full"
        for p in sorted(d.glob("*.glb")) if d.is_dir() else []:
            if (d.parent / p.name).is_file() and ok(p):            # only while the lighter one the game uses is here
                out["originals"][kind.split("/")[-1] + "/" + p.stem] = {"title": names.get(p.stem, p.stem.replace("_", " ")), "files": [p]}
    reads = _pack_reads()
    for f in sorted((TOOLS / "splat" / "plans").glob("*.json")):
        w = ANGLES / f.stem
        if not w.is_dir():
            continue
        try:
            plan = json.loads(f.read_text(encoding="utf-8"))
            got = _place_files(w, plan)
        except (OSError, ValueError, KeyError, TypeError):
            continue                         # a place that can't be read is left alone
        needed = lambda p: any(a == f.stem and p.relative_to(w).as_posix().count("/") == q.count("/") and fnmatch.fnmatch(p.relative_to(w).as_posix(), q) for a, q in reads)
        for g, files in got.items():
            files = [p for p in files if ok(p) and not needed(p)]
            if files:
                out[g][f.stem] = {"title": plan.get("title", f.stem), "files": files}
    return out


def _twins():
    """[(the choice, the take, bytes)]: same size, two files, one of them named as a take of that very view"""
    out = []
    for d in sorted(TAKES.iterdir()) if TAKES.is_dir() else []:
        if not d.is_dir() or d.is_symlink() or d.name == "recovered":
            continue
        fs = [e for e in os.scandir(d) if e.is_file(follow_symlinks=False)]
        for view in ("front", "side", "back"):
            pick = next((e for e in fs if e.name in [view + x for x in PICTURES]), None)
            if not pick:
                continue
            a = pick.stat()
            for e in fs:
                b = e.stat()
                if e.name.startswith("%s_%s_" % (d.name, view)) and b.st_size == a.st_size and (b.st_ino, b.st_dev) != (a.st_ino, a.st_dev) and b.st_dev == a.st_dev and b.st_nlink == 1:
                    out.append((Path(pick.path), Path(e.path), b.st_size))
    return out


def _steam_starts_build():
    """does a Steam shortcut on this machine start the exported copy?"""
    home = Path.home()
    for base in (home / ".local/share/Steam", home / ".steam/steam", home / ".var/app/com.valvesoftware.Steam/.local/share/Steam"):
        for f in base.glob("userdata/*/config/shortcuts.vdf"):
            try:
                b = f.read_bytes()
            except OSError:
                return True                  # can't tell: it stays
            if b"builds/steam_machine" in b or b"ModernMythology.x86_64" in b:
                return True
    return False


def _tree(d):
    n = size = 0
    for dp, _, fn in os.walk(d):
        for f in fn:
            try:
                size += os.lstat(os.path.join(dp, f)).st_size
                n += 1
            except OSError:
                pass
    return n, size


def survey():
    """what could go, with sizes. ROOT is the real folder, also when the Studio was started through a link to it, so the disk shown is the one it is on. Looks at this machine only and changes nothing"""
    size = lambda ps: sum(p.stat().st_size for p in ps)
    out = {}
    mine, left, _ = _cache()
    out["godot"] = [{"id": k, "title": {"paintings": "of the painted places", "takes": "of concept pictures and takes"}[k], "n": len(v), "bytes": sum(s for _, s in v)} for k, v in sorted(mine.items())]
    out["leftover"] = [{"id": "all", "title": "files whose original is gone", "n": len(left), "bytes": sum(s for _, s in left)}] if left else []
    tw = _twins()
    out["twins"] = [{"id": "all", "title": "takes that are the picture you chose", "n": len(tw), "bytes": sum(s for _, _, s in tw)}] if tw else []
    for g, ps in _drive_pieces().items():
        out[g] = sorted(({"id": k, "title": v["title"], "n": len(v["files"]), "bytes": size(v["files"])} for k, v in ps.items()), key=lambda x: -x["bytes"])
    n, b = _tree(BUILD) if BUILD.is_dir() and not BUILD.is_symlink() else (0, 0)
    out["build"] = [{"id": "steam_machine", "title": "builds/steam_machine", "n": n, "bytes": b}] if n else []
    lock = {"build": "Your Steam library starts this copy, so it stays."} if n and _steam_starts_build() else {}
    with _lock:
        _seen.update(at=time.time(), groups=[{"id": g, "title": t, "about": a, "ticked": on and g not in lock, "locked": lock.get(g, ""), "drive": g in ON_DRIVE, "pieces": out.get(g, []), "n": sum(p["n"] for p in out.get(g, [])), "bytes": sum(p["bytes"] for p in out.get(g, []))} for g, (t, a, on) in GROUPS.items()])
    return _seen["groups"]


def away():
    """what was cleared and waits on the Drive, by group and piece"""
    out = {}
    for m in cleared().values():
        x = out.setdefault((m["group"], m["piece"]), {"group": m["group"], "id": m["piece"], "title": m.get("title", m["piece"]), "n": 0, "bytes": 0})
        x["n"] += 1
        x["bytes"] += m["size"]
    return sorted(out.values(), key=lambda x: (list(GROUPS).index(x["group"]) if x["group"] in GROUPS else 99, -x["bytes"]))


def state():
    d = shutil.disk_usage(ROOT)
    with _lock:
        return {"folder": str(ROOT), "disk": {"total": d.total, "used": d.used, "free": d.free}, "groups": _seen["groups"], "at": _seen["at"], "away": away(), "job": dict(_job, kept=list(_job["kept"]))}


# ── the Drive ─────────────────────────────────────────────────────────

def ask_drive(mp, folder):
    """{path under `folder`: [(size, md5), …]} as Google has it right now. A folder that isn't there is empty; anything else that goes wrong is NoAnswer, and a partial answer counts for nothing"""
    rc = mp._rclone()
    if not rc:
        raise NoAnswer("rclone is not installed (bash godot/tools/drive_setup.sh)")
    try:
        r = subprocess.run([rc, "lsjson", f"{mp.DRIVE_REMOTE}/{folder}", "-R", "--files-only", "--hash", "--no-modtime", "--no-mimetype", "--drive-skip-shortcuts", "--contimeout", "20s", "--timeout", "60s", "--retries", "2"], capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as ex:
        raise NoAnswer(type(ex).__name__)
    if r.returncode == 3 or (r.returncode and "directory not found" in (r.stderr or "")):
        return {}
    if r.returncode:
        raise NoAnswer((r.stderr or r.stdout or "no reason given").strip()[-200:])
    try:
        rows = json.loads(r.stdout or "[]")
        out = {}
        for x in rows:
            h = {k.lower(): v for k, v in (x.get("Hashes") or {}).items()}
            out.setdefault(x["Path"], []).append((x.get("Size"), h.get("md5") or ""))
        return out
    except (ValueError, KeyError, TypeError, AttributeError):
        raise NoAnswer("its answer was cut off")


def _own_drive(mp):
    """raises unless the folder is on the owner's own Drive"""
    changed = mp._code_changed()
    if changed:
        raise RuntimeError("Hero Studio was updated while it was open. Restart it first: bash godot/tools/hero_studio.sh")
    import drive_guard
    try:
        drive_guard.verify(mp.DRIVE_REMOTE)
    except drive_guard.DriveRefused as ex:
        raise RuntimeError(f"I couldn't make sure that the pictures are on your own Drive ({str(ex).replace('Nothing written.', '').strip()})")
    except subprocess.SubprocessError:
        raise RuntimeError("Your Drive didn't answer")


def _why_stays(p, r, there):
    """"" when this file may go, or why it stays, in plain words. Reads it from the disk again"""
    if not _plain(p):
        return "it isn't a plain file"
    m, size = manifest().get(r), p.stat().st_size
    if not m:
        return "SAVE hasn't put it on your Drive yet"
    if not there:
        return "it isn't on your Drive"
    if any(s != size for s, _ in there):
        return "the copy on your Drive isn't whole, or is another version"
    h = md5(p)
    if any(k != h for _, k in there):
        return "the copy on your Drive is different"
    if m.get("md5") != h or m.get("size") != size:
        return "SAVE has another version written down; press SAVE first"
    return ""


# ── the work ──────────────────────────────────────────────────────────

def _say(t):
    with _lock:
        _job["say"] = t
    print("free space: " + t, flush=True)


def _went(b):
    with _lock:
        _job["freed"] += b


def _passed(b):
    with _lock:
        _job["done"] += b
    if _stop[0]:
        raise Halt()


def _stays(title, why, n=1):
    with _lock:
        for k in _job["kept"]:
            if k["title"] == title and k["why"] == why:
                k["n"] += n
                return
        _job["kept"].append({"title": title, "why": why, "n": n})


def godot_running():
    """a Godot at work on this machine (the game from play.sh, or the editor): its cache is not touched under it"""
    for d in Path("/proc").glob("[0-9]*"):
        try:
            exe = (d / "cmdline").read_bytes().split(b"\0")[0].decode("utf-8", "replace")
        except OSError:
            continue
        n = os.path.basename(exe).lower()
        if n.startswith(("godot", "modernmythology")):
            return True
    return False


def working():
    return _job["running"]


def busy(mp):
    """what else is at work in the Studio, or """""
    if mp.save_job()["running"]:
        return "SAVE is still running"
    a = sys.modules.get("angle_studio")
    if a and a.job()["running"]:
        return "the ANGLES page is still working"
    return ""


def _clear_godot(ids):
    mine, _, side = _cache()
    folders = quiet_folders()
    for d in folders:
        if ("paintings" if d == CONCEPT / "scenes" else "takes") in ids:
            _hush(d)
    tracked = _tracked() or set()
    for f in side:                           # Godot's notes beside the pictures: with a note and no copy it would look for the copy
        if ("paintings" if CONCEPT / "scenes" in f.parents else "takes") in ids and _rel(f) not in tracked:
            f.unlink(missing_ok=True)
    with _lock:
        d = dict(ledger(), quiet=True)
        _write(d)
    for k in ids:
        _say("Clearing Godot's copies " + {"paintings": "of the painted places", "takes": "of concept pictures and takes"}.get(k, k))
        _drop(mine.get(k, []))


def _drop(files):
    for i, (p, b) in enumerate(files):
        try:
            os.unlink(p)
            _went(b)
        except FileNotFoundError:
            pass
        except OSError as ex:
            _stays("a copy of Godot's", str(ex.strerror or ex))
        _passed(b)


def _join_twins():
    _say("Joining second copies")
    for pick, take, b in _twins():
        try:
            if md5(pick) == md5(take) and pick.stat().st_size == b:
                tmp = take.with_name(take.name + ".one")
                tmp.unlink(missing_ok=True)
                os.link(pick, tmp)
                os.chmod(tmp, 0o444)         # one file under two names: nothing may write into it (a new choice makes a new file)
                os.replace(tmp, take)
                _went(b)
        except OSError as ex:
            _stays("second copies", "this disk can't let two names share a file" if ex.errno in (1, 18, 31, 38, 95) else str(ex.strerror or ex))
        _passed(b)


def _clear_drive(mp, g, ids, pieces):
    by = {}
    for k in ids:
        if k in pieces[g]:
            by.setdefault(_rel(pieces[g][k]["files"][0].parent) if g == "originals" else _rel(ANGLES / k), []).append(k)
    for folder, ks in by.items():
        x = [pieces[g][k]["title"] for k in ks]
        _say("Asking your Drive about " + (x[0] if g != "originals" else "%d model originals" % len(x)))
        with mp._drive_lock:                 # SAVE's upload and this never overlap
            there = ask_drive(mp, folder)
            for k in ks:
                title, go = pieces[g][k]["title"], []
                if g == "originals":
                    _say("Checking and clearing the original of " + title)
                else:
                    _say("Checking and clearing " + title)
                for p in pieces[g][k]["files"]:
                    if not p.exists():
                        continue
                    r = _rel(p)
                    was = p.stat()
                    why = _why_stays(p, r, there.get(r[len(folder) + 1:]))
                    if why:
                        _stays(title, why)
                        _passed(was.st_size)
                    else:
                        go.append((p, r, was))
                    if _stop[0]:
                        raise Halt()
                if not go:
                    continue
                with _lock:                  # written down first, then cleared
                    d = ledger()
                    files = dict(d["files"])
                    for p, r, was in go:
                        files[r] = {"size": was.st_size, "md5": manifest()[r]["md5"], "group": g, "piece": k, "title": title, "at": time.strftime("%Y-%m-%d %H:%M")}
                    _write(dict(d, files=files))
                for p, r, was in go:
                    now = p.stat()
                    if (now.st_size, now.st_mtime_ns, now.st_ino) != (was.st_size, was.st_mtime_ns, was.st_ino):
                        _stays(title, "it changed while I was checking")
                    else:
                        p.unlink()
                        Path(str(p) + ".import").unlink(missing_ok=True)
                        if was.st_nlink == 1:
                            _went(was.st_size)
                    _passed(was.st_size)


def _clear_build():
    _say("Clearing the exported copy of the game")
    if BUILD.is_symlink() or not BUILD.is_dir() or Path(os.path.realpath(BUILD)) != Path(os.path.realpath(ROOT)) / "builds" / "steam_machine":
        return _stays("the exported copy of the game", "it isn't a plain folder")
    if _steam_starts_build():
        return _stays("the exported copy of the game", "your Steam library starts it")
    if any(r.startswith("builds/steam_machine/") for r in _tracked() or ["builds/steam_machine/?"]):
        return _stays("the exported copy of the game", "git keeps a file in it")
    _, b = _tree(BUILD)
    shutil.rmtree(BUILD)
    _went(b)
    _passed(b)


def _run(what, fn, total):
    try:
        fn()
        ok, why = True, ""
    except Halt:
        ok, why = False, "You stopped it. Everything that wasn't cleared yet is still here." if what == "clear" else "You stopped it. The rest is still on your Drive."
    except NoAnswer as ex:
        ok, why = False, ("Your Drive stopped answering, so the rest stays here. " if what == "clear" else "Your Drive stopped answering. The rest is safe there; try again later. ") + f"({ex})"
    except Exception as ex:  # noqa: BLE001 — the Studio stays up and says so
        if getattr(ex, "errno", 0) == 28:
            ex = RuntimeError("The disk is so full that I couldn't write down what goes, so nothing more went. Clear Godot's copies first; they need no list")
        if not isinstance(ex, RuntimeError):
            import traceback
            traceback.print_exc()
        ok, why = False, str(ex) if isinstance(ex, RuntimeError) else f"It stopped with an error, and nothing more was touched. Send Claude this line: {type(ex).__name__}: {ex}"
    try:
        survey()
    except Exception as ex:  # noqa: BLE001
        print(f"free space: the list could not be made again: {type(ex).__name__}: {ex}", flush=True)
    with _lock:
        _job.update(running=False, ok=ok, why=why, finished=time.time(), say="")
    print("free space: " + ("done" if ok else why), flush=True)


def _start(what, fn, total, wait=False):
    with _lock:
        if _job["running"]:
            raise ValueError("one step at a time: this is still running")
        _stop[0] = False
        _job.update(running=True, what=what, say="", done=0, total=total, freed=0, kept=[], ok=None, why="", started=time.time(), finished=0.0)
    if wait:
        _run(what, fn, total)
    else:
        threading.Thread(target=_run, args=(what, fn, total), daemon=True).start()
    return state()


def look(mp=None, wait=False):
    return _start("look", survey, 0, wait)


def clear(mp, picks, wait=False):
    """picks: {group: [piece, …]}, what the page showed ticked when the person confirmed. Nothing outside it goes"""
    if not isinstance(picks, dict) or not picks or any(g not in GROUPS or not isinstance(v, list) for g, v in picks.items()):
        raise ValueError("nothing was picked")
    b = busy(mp)
    if b:
        raise ValueError(b + ". Clear space when it has finished")
    if {"godot", "leftover", "build"} & set(picks) and godot_running():
        raise ValueError("Close the game and Godot first: they use the files you ticked")
    groups = {g["id"]: g for g in _seen["groups"] or survey()}
    if any(groups[g]["locked"] for g in picks):
        raise ValueError(next(groups[g]["locked"] for g in picks if groups[g]["locked"]))
    total = sum(p["bytes"] for g in picks for p in groups[g]["pieces"] if p["id"] in picks[g])

    def work():
        if picks.get("godot"):
            _clear_godot([i for i in ("paintings", "takes") if i in picks["godot"]])
        if picks.get("leftover"):
            _say("Clearing Godot's leftovers")
            _drop(_cache()[1])
        if picks.get("twins"):
            _join_twins()
        if picks.get("build"):
            _clear_build()
        if any(picks.get(g) for g in ON_DRIVE):
            _say("Making sure it's your own Drive")
            _own_drive(mp)
            pieces = _drive_pieces()
            for g in ON_DRIVE:
                if picks.get(g):
                    _clear_drive(mp, g, picks[g], pieces)
    return _start("clear", work, total, wait)


# ── back again ────────────────────────────────────────────────────────

def _fetch(mp, rels):
    """these cleared files from the Drive, each compared with what was cleared. Never writes over a file that is here"""
    import tempfile
    rc = mp._rclone()
    if not rc:
        raise NoAnswer("rclone is not installed (bash godot/tools/drive_setup.sh)")
    led = ledger()["files"]
    by = {}
    for r in rels:
        d = next((d for d in mp.DRIVE_DIRS if r.startswith(d + "/")), None)
        if d:
            by.setdefault(d, []).append(r)
    bad = 0
    for d, rs in by.items():
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, dir=str(TOOLS), encoding="utf-8") as tf:
            tf.write("".join(r[len(d) + 1:] + "\n" for r in rs))
        try:
            # drive-read: Drive → this machine (writes only local files)
            r = subprocess.run([rc, "copy", f"{mp.DRIVE_REMOTE}/{d}", str(ROOT / d), "--files-from-raw", tf.name, "--no-traverse", "--ignore-existing", "--transfers", "4", "--contimeout", "20s", "--timeout", "60s"], capture_output=True, text=True, timeout=7200)
        except subprocess.SubprocessError as ex:
            raise NoAnswer(type(ex).__name__)
        finally:
            os.unlink(tf.name)
        ok = []
        for x in rs:
            p = ROOT / x
            if p.is_file() and p.stat().st_size == led[x]["size"] and md5(p) == led[x]["md5"]:
                ok.append(x)
            elif p.is_file():
                bad += 1
                _stays(led[x].get("title", x), "it came back, but it isn't the file that was cleared. Tell Claude")
        with _lock:
            cur = ledger()
            _write(dict(cur, files={k: v for k, v in cur["files"].items() if k not in ok}))
        if r.returncode:
            raise NoAnswer((r.stderr or r.stdout or "").strip()[-200:])
        lost = [x for x in rs if not (ROOT / x).exists()]
        for x in lost:
            _stays(led[x].get("title", x), "it isn't on your Drive under its name any more. Look in the Drive's trash")
        bad += len(lost)
    return bad


def _room(bytes_):
    free = shutil.disk_usage(ROOT).free
    if free < bytes_ + SPARE:
        raise ValueError("that needs %.1f GB and only %.1f GB is free" % ((bytes_ + SPARE) / GB, free / GB))


def bring(mp, picks, wait=False):
    """picks: [[group, piece], …], or "all" """
    had = cleared()
    want = {r: m for r, m in had.items() if picks == "all" or [m["group"], m["piece"]] in picks}
    if not want:
        raise ValueError("nothing of that was cleared")
    b = busy(mp)
    if b:
        raise ValueError(b + ". Try again when it has finished")
    total = sum(m["size"] for m in want.values())
    _room(total)

    def work():
        by = {}
        for r, m in want.items():
            by.setdefault((m["group"], m["piece"]), []).append(r)
        for (g, k), rs in by.items():
            _say("Bringing back " + want[rs[0]].get("title", k))
            _fetch(mp, rs)
            _passed(sum(want[r]["size"] for r in rs))
    return _start("bring", work, total, wait)


def bring_under(folder, mp=None):
    """whatever was cleared below this folder comes back now, or RuntimeError (the ANGLES page, before it puts an earlier set in use again)"""
    at = _rel(folder) + "/"
    rs = [r for r in cleared() if r.startswith(at)]
    if not rs:
        return 0
    if mp is None:
        mp = sys.modules.get("meshy_pipeline") or next((m for m in [sys.modules.get("__main__")] if hasattr(m, "DRIVE_REMOTE")), None)
        if mp is None:
            import meshy_pipeline as mp
    try:
        _room(sum(ledger()["files"][r]["size"] for r in rs))
        bad = _fetch(mp, rs)
    except (NoAnswer, ValueError) as ex:
        raise RuntimeError("these paintings are on your Drive and I couldn't bring them back (%s). Nothing here has changed" % ex)
    if bad:
        raise RuntimeError("%d of these paintings didn't come back from your Drive as they were. Nothing here has changed; send Claude this line" % bad)
    return len(rs)


def stop():
    _stop[0] = True
    return state()


def pull_excludes(folder):
    """lines for rclone's --exclude-from: what was cleared from this folder stays on the Drive"""
    at = folder + "/"
    return ["/" + re.sub(r"([\\*?\[\]{}])", r"\\\1", r[len(at):]) for r in sorted(cleared()) if r.startswith(at)]


def main(mp, back=None):
    gb = lambda b: "%6.1f GB" % (b / GB)
    if back:
        picks = "all" if back == "all" else [[x["group"], x["id"]] for x in away() if back in (x["group"], x["id"]) or back.lower() in x["title"].lower()]
        try:
            s = bring(mp, picks, wait=True)["job"]
        except ValueError as ex:
            print(ex)
            return 1
        for k in s["kept"]:
            print("!!", k["title"] + ":", k["why"])
        print("back" if s["ok"] else s["why"])
        return 0 if s["ok"] else 1
    for g in survey():
        print(gb(g["bytes"]), " ", g["title"], "(%d)" % g["n"], g["locked"])
    s = state()
    for x in s["away"]:
        print("  on your Drive only:", gb(x["bytes"]), x["title"])
    print("Free on this disk:", gb(s["disk"]["free"]), "· nothing was changed. To clear: Hero Studio, FREE SPACE")
    return 0
