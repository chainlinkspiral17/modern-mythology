#!/usr/bin/env python3
"""voice_recast.py — a character's whole performance, found and re-taken (2026-12-22).

The user: "I'd like to be able to replace a voice actor's lines for their
whole performance, if I'm unhappy, so an easy way to find all the lines for a
character's performance and regenerate them" — "or replace them".

The Voice Studio's PERFORMANCE panel uses this through Hero Studio:

  cast()              every voice in the book with how many lines it speaks
                      and how many of those have a take;
  performance(key)    every line that voice speaks, in every scene (resolved
                      exactly as the game and elevenlabs_render.py resolve
                      them: voice_common), with its current take and any NEW
                      take waiting;
  save_pending()      a new take (generated, recorded or uploaded) written to
                      godot/tools/voice_takes/<scene>/<NNN>.<ext> at once — a
                      take the user paid for is never only in a browser — and
                      not yet in the game;
  keep()              the new take INTO the game: the current take moves to
                      godot/tools/voice_replaced/<scene>/<NNN>.<ext>.<time>
                      (kept, never deleted — "the recordings are the user's"),
                      the new one takes its place in assets/audio/voice/, the
                      scene's "voice" key points at it (patch_text: that key
                      only, the file otherwise byte for byte), and the line's
                      level in voice_levels.json is dropped (it measured the
                      old take; sound_survey.py measures the new one);
  restore()           the newest replaced take back (the current one is kept
                      in its turn);
  discard()           a waiting take thrown away.

A browser recording (webm) or a wav is converted to Ogg Vorbis with ffmpeg,
as import_voice_dropins.py does; mp3 (ElevenLabs) and ogg go in as they are.
Both folders carry a .gdignore (Godot does not import or export them) and are
on the Drive with the voice lines (DRIVE_DIRS).

    python3 godot/tools/voice_recast.py cast
    python3 godot/tools/voice_recast.py lines <voice key>
    python3 godot/tools/voice_recast.py needs [<vol>]   (rewritten / never voiced)
    python3 godot/tools/voice_recast.py gauntlet [<script>]   (the tarot gauntlet's own lines)

The Voice Studio's NEEDS A VOICE panel (1c) uses needs(): every line whose
words were rewritten after its take (listed in voice_rewrites.json, or found
by voice_said.py: what each take says), every line given to another character
since, and every line with no take, by volume or voice — the redub's table, generate (each line in its own voice) and KEEP.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_common as VC  # noqa: E402
import voice_said as VS  # noqa: E402

TOOLS = Path(__file__).resolve().parent
TAKES = TOOLS / "voice_takes"
REPLACED = TOOLS / "voice_replaced"
LEVELS = VC.REPO / "resources" / "audio" / "voice_levels.json"
REWRITES = TOOLS / "voice_rewrites.json"   # lines rewritten after their take (vol6_voice_pass.py)


def _rewrites():
    try:
        return json.loads(REWRITES.read_text(encoding="utf-8")).get("lines", {})
    except (OSError, ValueError):
        return {}


class _Changed:
    """Why a line's take no longer fits it: "words", "speaker" or "". The list
    a rewrite was written into (voice_rewrites.json), and what every take is
    known to say (voice_said.json, 2026-12-25), so a reworded line is found
    even when nobody listed it."""

    def __init__(self, vmap):
        self.listed = _rewrites()
        self.said = VS.load()
        self.chars = vmap.get("characters", {})

    def __call__(self, sid, i, node, key, take):
        why = VS.changed(self.said, self.chars, sid, take, node, key)
        if why:
            return why
        e = self.listed.get(f"{sid}#{i}")
        if e is None or (take and e.get("take") and e["take"] != take):
            return ""                     # the list names lines by number: this one is another line's
        return "speaker" if e.get("speaker") and "new" not in e else "words"


def _forget_rewrite(scene_id, index):
    """A new take was kept for a rewritten line: it no longer needs one."""
    try:
        d = json.loads(REWRITES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if d.get("lines", {}).pop(f"{scene_id}#{index}", None) is not None:
        REWRITES.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _note_said(scene_id, data, index, old_take, old_part, archived, rel, text=None):
    """voice_said.json after KEEP (`text`: the new take says these words) or
    RESTORE (`text` a 1-tuple, the archived file: what it was known to say
    comes back with it; nothing known, no record).
    The take moved aside keeps its record under "replaced/<its file>"."""
    said = VS.load()
    d = said.setdefault(scene_id, {})
    rec = d.pop(VS.take_key(scene_id, old_take, old_part), None) if old_take and archived else None
    if rec and old_part:
        rec = "part " + rec.partition(" ")[2]       # the whole recording says more than its part did
    back = d.pop("replaced/" + Path(text[0]).name, None) if isinstance(text, tuple) else None
    if rec:
        d["replaced/" + Path(archived[0]).name] = rec
    k = VS.take_key(scene_id, rel)
    d.pop(k, None)
    vmap = _vmap()
    aliases = VC.alias_table(vmap)
    vol = VC.scene_vol_number(data, _scene_file(scene_id))
    lines = []
    for j, n in enumerate(data.get("nodes") or []):
        if isinstance(n, dict) and n.get("t") in VC.VOICE_KINDS and n.get("voice"):
            key = VC.resolve_char(vmap, "" if n["t"] == "narrate" else (n.get("char") or ""), n["t"],
                                  scene_id, aliases, vol)[0]
            if j == index:
                if back:
                    d[k] = back
                elif not isinstance(text, tuple):
                    d[k] = VS.record(text, key)
            else:
                lines.append((n["voice"], n, key))
    VS.learn(said, scene_id, lines)
    VS.save(said)
MODELS_CHANGED = VC.REPO / ".godot" / "models_changed"     # play.sh re-imports when it is there
KEEP_EXTS = {".mp3", ".ogg"}
CONVERT_EXTS = {".webm", ".wav", ".m4a", ".opus", ".flac"}
_SCENE_ID = re.compile(r"^[A-Za-z0-9_\-]+$")


def _vmap():
    try:
        return json.loads(VC.MAP_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _scene_file(scene_id):
    if not _SCENE_ID.match(scene_id or ""):
        return None
    hits = sorted(VC.SCENES_ROOT.glob(f"vol*/{scene_id}.json")) + sorted((VC.SCENES_ROOT / VC.GAUNTLET).glob(f"{scene_id}.json"))
    return hits[0] if hits else None


_SCAN = {}


_NAMED = {}


def _named_by_scene(scene_id):
    """Every take a scene's lines name (cached like _SCAN)."""
    if scene_id not in _NAMED:
        f = _scene_file(scene_id)
        names = set()
        try:
            for n in json.loads(f.read_text(encoding="utf-8")).get("nodes") or []:
                if isinstance(n, dict) and n.get("voice"):
                    names.add(n["voice"])
        except (OSError, ValueError, AttributeError):
            pass
        _NAMED[scene_id] = names
    return _NAMED[scene_id]


def _take_on_disk(scene_id, index, node):
    """The line's current take: its "voice" key when that file is there. A key
    whose file is gone is NO take (2026-12-23: the folder's NNN.<other ext> is,
    in a scene numbered off its lines, another line's take). A line with no key
    takes the folder's NNN.<ext> only when no other line names that file."""
    v = (node or {}).get("voice") or ""
    if v:
        return v if (VC.REPO / v).is_file() else ""
    if scene_id not in _SCAN:
        _SCAN[scene_id] = VC.scan_voice_dir(scene_id)
    hit = _SCAN[scene_id].get(index, "")
    return "" if hit and hit in _named_by_scene(scene_id) else hit


def _pending(scene_id, index):
    d = TAKES / scene_id
    if not d.is_dir():
        return ""
    for f in sorted(d.glob(f"{index:03d}.*")):
        if f.suffix.lower() in KEEP_EXTS | CONVERT_EXTS:
            return f.relative_to(TOOLS).as_posix()
    return ""


def _replaced(scene_id, index):
    d = REPLACED / scene_id
    if not d.is_dir():
        return []
    return sorted((f for f in d.glob(f"{index:03d}.*") if f.is_file()), key=lambda f: f.stat().st_mtime)


def _iter_lines(vmap, only=None):
    """(scene_id, vol, index, node, key, chain) for every voiceable line
    (of one scene when `only` names it)."""
    aliases = VC.alias_table(vmap)
    chars = vmap.get("characters", {})
    paths = [_scene_file(only)] if only else VC.find_scenes(index_order=True)
    for path in paths:
        if path is None:
            continue
        data = VC.load_scene(path)
        if data is None:
            continue
        sid = data["id"]
        vol = VC.scene_vol_number(data, path)
        for i, n in enumerate(data["nodes"]):
            if not isinstance(n, dict) or n.get("t") not in VC.VOICE_KINDS:
                continue
            if not VC.speakable_text(n.get("text", "")):
                continue
            kind = n["t"]
            raw = "" if kind == "narrate" else (n.get("char") or "")
            key, fb = VC.resolve_char(vmap, raw, kind, sid, aliases, vol)
            chain = [key] + fb
            if key not in chars and not fb:
                # voice_for: a character with no entry at all is read by the narrator
                nk, nfb = VC.resolve_char(vmap, "", "narrate", sid, aliases, vol)
                chain += [nk] + nfb
            yield sid, vol, i, n, key, chain


def _speaker(vmap, chain):
    """The key whose voice actually reads a line (the first in its chain
    with a voice ID), or the first key when none has one."""
    chars = vmap.get("characters", {})
    for k in chain:
        if ((chars.get(k) or {}).get("voice_id") or "").strip():
            return k
    return chain[0]


def cast():
    _SCAN.clear()
    _NAMED.clear()
    vmap = _vmap()
    changed = _Changed(vmap)
    out = {}
    for sid, _vol, i, n, key, chain in _iter_lines(vmap):
        who = _speaker(vmap, chain)
        take = _take_on_disk(sid, i, n)
        why = changed(sid, i, n, key, take)
        for k in {key, who}:
            r = out.setdefault(k, {"key": k, "lines": 0, "voiced": 0, "scenes": set(),
                                   "voice_id": ((vmap.get("characters", {}).get(k) or {}).get("voice_id") or "")})
            r["lines"] += 1
            r["scenes"].add(sid)
            r["rewritten"] = r.get("rewritten", 0) + (1 if why else 0)
            if take:
                r["voiced"] += 1
    rows = []
    for r in out.values():
        r["scenes"] = len(r["scenes"])
        rows.append(r)
    rows.sort(key=lambda r: (-r["lines"], r["key"]))
    return rows


def performance(key):
    """Every line `key` speaks: its own lines, the lines it reads as a stand-in
    (a character with no voice of its own falls to the narrator), and chorus
    lines it is one of the speakers of (flagged; their take is the chorus's)."""
    _SCAN.clear()
    _NAMED.clear()
    vmap = _vmap()
    changed = _Changed(vmap)
    lines = []
    for sid, vol, i, n, k, chain in _iter_lines(vmap):
        who = _speaker(vmap, chain)
        role = "own" if k == key else "stand_in" if who == key else "chorus" if (k == VC.CHORUS and key in chain) else ""
        if not role:
            continue
        take = _take_on_disk(sid, i, n)
        pend = _pending(sid, i)
        why = changed(sid, i, n, k, take)
        lines.append({
            "scene": sid, "vol": vol, "index": i, "kind": n["t"], "char": n.get("char") or "",
            "text": n.get("text", ""), "chain": chain, "role": role, "speaker": who,
            "take": take, "take_url": ("/" + take) if take else "",
            "pending": pend, "pending_url": ("/" + pend) if pend else "",
            "replaced": len(_replaced(sid, i)),
            "rewritten": bool(why), "why": why,
        })
    entry = vmap.get("characters", {}).get(key) or {}
    return {"key": key, "voice_id": (entry.get("voice_id") or ""), "lines": lines,
            "chars": sum(len(VC.speakable_text(l["text"])) for l in lines if l["role"] != "chorus")}


def scene_lines(scene_id):
    """Every voiced line of ONE scene, in the performance's shape (the Voice
    Studio's scene view: KEEP ALL puts a scene's new takes in the game too)."""
    _SCAN.clear()
    _NAMED.clear()
    vmap = _vmap()
    changed = _Changed(vmap)
    lines = []
    for sid, vol, i, n, k, chain in _iter_lines(vmap, only=scene_id):
        take = _take_on_disk(sid, i, n)
        pend = _pending(sid, i)
        why = changed(sid, i, n, k, take)
        lines.append({
            "scene": sid, "vol": vol, "index": i, "kind": n["t"], "char": n.get("char") or "",
            "text": n.get("text", ""), "chain": chain, "role": "own", "speaker": _speaker(vmap, chain),
            "take": take, "take_url": ("/" + take) if take else "",
            "pending": pend, "pending_url": ("/" + pend) if pend else "",
            "replaced": len(_replaced(sid, i)),
            "rewritten": bool(why), "why": why,
        })
    return {"scene": scene_id, "lines": lines}


def needs(vol=None, what="both", key=None, summary_only=False):
    """Every line that NEEDS A VOICE (2026-12-22, the user: "In the voice tool
    make a section like the character redub, but for all the changed or lines
    needing voice"): its words were REWRITTEN after its take
    (voice_rewrites.json), or it has NO take at all. In every scene, or one
    volume (`vol`), one need (`what`: rewritten | missing | both), one voice
    (`key`: the voice that reads it). The summary counts every volume, and every
    voice within the chosen volume, so the page can offer them with numbers."""
    _SCAN.clear()
    _NAMED.clear()
    vmap = _vmap()
    changed = _Changed(vmap)
    chars = vmap.get("characters", {})
    want_vol = None if vol in (None, "", "all") else str(vol)
    lines = []
    vols, voices = {}, {}
    gaunt = {}
    for sid, v, i, n, k, chain in _iter_lines(vmap):
        if sid not in gaunt:
            gaunt[sid] = _is_gauntlet(sid)
        if gaunt[sid]:
            continue                          # the tarot gauntlet has its own section (1d): gauntlet()
        take = _take_on_disk(sid, i, n)
        why = changed(sid, i, n, k, take)
        need = "rewritten" if why else ("missing" if not take else "")
        if not need:
            continue
        who = _speaker(vmap, chain)
        c = vols.setdefault(str(v), {"rewritten": 0, "missing": 0})
        c[need] += 1
        if want_vol is not None and str(v) != want_vol:
            continue
        w = voices.setdefault(who, {"key": who, "rewritten": 0, "missing": 0,
                                    "voice_id": bool(((chars.get(who) or {}).get("voice_id") or "").strip())})
        w[need] += 1
        if summary_only or (what in ("rewritten", "missing") and need != what) or (key and who != key):
            continue
        pend = _pending(sid, i)
        lines.append({
            "scene": sid, "vol": v, "index": i, "kind": n["t"], "char": n.get("char") or "",
            "text": n.get("text", ""), "chain": chain, "role": "own", "speaker": who,
            "take": take, "take_url": ("/" + take) if take else "",
            "pending": pend, "pending_url": ("/" + pend) if pend else "",
            "replaced": len(_replaced(sid, i)),
            "rewritten": need == "rewritten", "need": need, "why": why,
        })
    summary = {"vols": vols,
               "voices": sorted(voices.values(), key=lambda r: (-(r["rewritten"] + r["missing"]), r["key"]))}
    return {"mode": "needs", "vol": want_vol or "all", "what": what, "voice": key or "",
            "summary": summary, "lines": lines,
            "chars": sum(len(VC.speakable_text(l["text"])) for l in lines)}


def gauntlet(scene_id=None):
    """The TAROT GAUNTLET's section (1d; Andy, 2027-01-01: "I'd also like tarot
    gauntlet text or dialogue to have a section in the audio studio for
    generating new assets"). Every script in resources/scenes/gauntlet/ with how
    many of its lines have a take, and, for one (`scene_id`), EVERY line it
    speaks: speaker, the voice that reads it, its take, a waiting one, and what
    it still needs. A new scenario's script shows up here by being in the folder."""
    _SCAN.clear()
    _NAMED.clear()
    vmap = _vmap()
    changed = _Changed(vmap)
    chars = vmap.get("characters", {})
    scripts, lines, voices = [], [], {}
    for path in VC.find_scenes(vol_filter=VC.GAUNTLET):
        data = VC.load_scene(path)
        sid = data["id"]
        s = {"id": sid, "title": data.get("title") or sid, "lines": 0, "missing": 0, "rewritten": 0, "waiting": 0,
             "chars_needed": 0}
        scripts.append(s)
        for _sid, v, i, n, k, chain in _iter_lines(vmap, only=sid):
            take = _take_on_disk(sid, i, n)
            why = changed(sid, i, n, k, take)
            need = "rewritten" if why else ("" if take else "missing")
            pend = _pending(sid, i)
            size = len(VC.speakable_text(n.get("text", "")))
            s["lines"] += 1
            s["waiting"] += bool(pend)
            if need:
                s[need] += 1
                s["chars_needed"] += 0 if pend else size
            if sid != scene_id:
                continue
            if n["t"] != "narrate" and n.get("char"):
                chain = [c for c in chain if not c.startswith(VC.NARRATOR)] or [k]
            who = _speaker(vmap, chain)            # somebody with no voice chosen is named, never read by the narrator
            w = voices.setdefault(who, {"key": who, "as": n.get("char") or "the narrator", "lines": 0, "need": 0, "chars_needed": 0,
                                        "voice_id": bool(((chars.get(who) or {}).get("voice_id") or "").strip())})
            w["lines"] += 1
            if need:
                w["need"] += 1
                w["chars_needed"] += 0 if pend else size
            lines.append({
                "scene": sid, "vol": v, "index": i, "kind": n["t"], "char": n.get("char") or "",
                "text": n.get("text", ""), "chain": chain, "role": "own", "speaker": who,
                "take": take, "take_url": ("/" + take) if take else "",
                "borrowed": bool(take) and f"/voice/{sid}/" not in take,
                "pending": pend, "pending_url": ("/" + pend) if pend else "",
                "replaced": len(_replaced(sid, i)),
                "rewritten": need == "rewritten", "need": need, "why": why,
            })
    return {"mode": "gauntlet", "scene": scene_id or "", "scripts": scripts, "lines": lines,
            "voices": sorted(voices.values(), key=lambda r: (-r["lines"], r["key"]))}


def _node(scene_id, index):
    f = _scene_file(scene_id)
    if f is None:
        raise ValueError(f"no scene {scene_id!r}")
    data = json.loads(f.read_text(encoding="utf-8"))
    nodes = data.get("nodes") or []
    if not (0 <= index < len(nodes)) or not isinstance(nodes[index], dict) or nodes[index].get("t") not in VC.VOICE_KINDS:
        raise ValueError(f"{scene_id} #{index} is not a voiced line")
    return f, data, nodes[index]


def find_ffmpeg():
    hit = shutil.which("ffmpeg")
    if hit:
        return hit
    local = Path.home() / ".local" / "bin" / "ffmpeg"
    if local.exists():
        return str(local)
    try:
        out = subprocess.run(["bash", str(TOOLS / "get_ffmpeg.sh")], capture_output=True, text=True,
                             timeout=900).stdout.strip().splitlines()
        return out[-1] if out and Path(out[-1]).exists() else None
    except (OSError, subprocess.SubprocessError):
        return None


def _to_ogg(src, dst):
    ff = find_ffmpeg()
    if not ff:
        raise RuntimeError("this take needs converting to Ogg and no ffmpeg was found (bash godot/tools/get_ffmpeg.sh)")
    r = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
                        "-vn", "-c:a", "libvorbis", "-q:a", "5", str(dst)], capture_output=True, text=True)
    if r.returncode or not dst.exists() or dst.stat().st_size == 0:
        raise RuntimeError((r.stderr or "ffmpeg failed").strip()[-200:])


def _gdignore(d):
    """Make `d`; its top folder (voice_takes/ or voice_replaced/) carries a
    .gdignore, so Godot neither imports nor exports what is in it."""
    d.mkdir(parents=True, exist_ok=True)
    for top in (TAKES, REPLACED):
        if d == top or top in d.parents:
            (top / ".gdignore").touch()


def save_pending(scene_id, index, ext, data, text=None):
    """Write a new take for one line beside the game (not in it yet). `text`,
    when given, must be the line's text now: a take for words the scene no
    longer has is refused."""
    _f, _data, node = _node(scene_id, index)
    if text is not None and VC.speakable_text(text) != VC.speakable_text(node.get("text", "")):
        raise ValueError(f"{scene_id} #{index} has changed since the page loaded it — reload the performance")
    ext = "." + (ext or "mp3").lower().lstrip(".")
    if ext not in KEEP_EXTS | CONVERT_EXTS:
        raise ValueError(f"not an audio type the game takes: {ext}")
    if not data:
        raise ValueError("an empty take")
    d = TAKES / scene_id
    _gdignore(d)
    for old in d.glob(f"{index:03d}.*"):
        old.unlink()
    out = d / f"{index:03d}{ext}"
    if ext in CONVERT_EXTS:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
            tf.write(data)
            tmp = Path(tf.name)
        try:
            out = d / f"{index:03d}.ogg"
            try:
                _to_ogg(tmp, out)
            except RuntimeError:
                out = d / f"{index:03d}{ext}"        # kept as it came; keep() converts or says why
                shutil.copyfile(tmp, out)
        finally:
            tmp.unlink(missing_ok=True)
    else:
        out.write_bytes(data)
    return out.relative_to(TOOLS).as_posix()


def _drop_levels(scene_id, index, paths=None):
    """The levels table measured the old take: its entries go (no entry: the
    line plays as recorded until sound_survey.py measures the new one).
    `paths` (repo-relative takes) names the files exactly; without it, the
    line's NNN.* (the old rule, right only when files are numbered by line)."""
    if not LEVELS.exists():
        return 0
    try:
        raw = LEVELS.read_text(encoding="utf-8")
        table = json.loads(raw)
    except (OSError, ValueError):
        return 0
    pre = f"{scene_id}/{index:03d}."
    exact = {p.split("assets/audio/voice/", 1)[-1] for p in (paths or []) if p}
    n = 0
    for sec in ("lines", "tails"):
        d = table.get(sec)
        if isinstance(d, dict):
            for k in [k for k in d if (k in exact if exact else k.startswith(pre))]:
                del d[k]
                n += 1
    if n:
        ind = 1 if raw.startswith("{\n ") and not raw.startswith("{\n  ") else 2
        LEVELS.write_text(json.dumps(table, indent=ind, ensure_ascii=False) + "\n", encoding="utf-8")
    return n


def _set_voice_key(scene_file, data, index, rel):
    import import_voice_dropins as IVD
    orig = scene_file.read_text(encoding="utf-8")
    data["nodes"][index]["voice"] = rel
    data["nodes"][index].pop("voice_part", None)     # it told which part of the OLD take was the line's
    scene_file.write_text(IVD.patch_text(orig, data), encoding="utf-8")


def _others_files(data, index):
    """Every voice file another line of the scene names (repo-relative)."""
    out = set()
    for j, n in enumerate(data.get("nodes") or []):
        if j != index and isinstance(n, dict) and n.get("voice"):
            out.add(n["voice"])
    return out


def _is_gauntlet(scene_id):
    """One of the tarot gauntlet's scripts (resources/scenes/gauntlet/)."""
    return bool(scene_id) and (VC.SCENES_ROOT / VC.GAUNTLET / f"{scene_id}.json").is_file()


def _own_take(data, index):
    """The line's current take when it is ITS OWN: the file its key names, on
    disk, that no other line of the scene also names. (2026-12-23) Many vol 6
    scenes number their takes one off the line (a node was added above them
    after they were recorded), so "NNN.mp3" is often ANOTHER line's take."""
    n = (data.get("nodes") or [])[index]
    v = (n or {}).get("voice") or ""
    if v and _is_gauntlet(data.get("id")) and f"/voice/{data['id']}/" not in v:
        return ""                     # the gauntlet borrows some of volume 5's takes: that chapter still plays them
    if v and (VC.REPO / v).is_file() and v not in _others_files(data, index):
        return v
    return ""


def _archive_current(scene_id, index, data=None):
    """The line's own current take moved to voice_replaced/, stamped and named
    by the LINE (NNN = its index), so RESTORE finds it again. A file another
    line still plays is never moved (2026-12-23: KEEP used to move every
    NNN.* of the line's index — under one-off numbering that was the next
    line's take, which then played this line's new one)."""
    moved = []
    if data is None:
        _f, data, _n = _node(scene_id, index)
    own = _own_take(data, index)
    if not own:
        return moved
    f = VC.REPO / own
    imp = f.with_name(f.name + ".import")
    if imp.is_file():
        imp.unlink()                          # Godot's, made again on import
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dst = REPLACED / scene_id / f"{index:03d}{f.suffix}.{stamp}"
    k = 2
    while dst.exists():
        dst = REPLACED / scene_id / f"{index:03d}{f.suffix}.{stamp}-{k}"
        k += 1
    _gdignore(dst.parent)
    shutil.move(str(f), str(dst))
    moved.append(dst.relative_to(TOOLS).as_posix())
    return moved


def _free_name(data, index, scene_id, ext, keep_stem=""):
    """A file name for the line's new take that no other line names: its own
    old take's name when it had one, else NNN (its index), else NNNk, NNNk2 …"""
    others = _others_files(data, index)
    vd = VC.VOICE_ROOT / scene_id
    def taken(stem):
        return any(o.split("/")[-1].rsplit(".", 1)[0] == stem and o.split("/")[-2] == scene_id for o in others)
    for stem in ([keep_stem] if keep_stem else []) + [f"{index:03d}"] + [f"{index:03d}k" + (str(i) if i > 1 else "") for i in range(1, 50)]:
        if stem and not taken(stem):
            return vd / f"{stem}{ext}"
    raise ValueError(f"{scene_id} #{index}: no free file name for the take")


def _mark_changed():
    try:
        MODELS_CHANGED.parent.mkdir(exist_ok=True)
        MODELS_CHANGED.touch()
    except OSError:
        pass


def keep(scene_id, index):
    """The waiting take into the game, the current one kept aside."""
    scene_file, data, node = _node(scene_id, index)
    pend = _pending(scene_id, index)
    if not pend:
        raise ValueError(f"{scene_id} #{index} has no new take waiting")
    src = TOOLS / pend
    ext = src.suffix.lower()
    own = _own_take(data, index)
    part = node.get("voice_part")
    keep_stem = Path(own).stem if own else ""
    archived = _archive_current(scene_id, index, data)
    vd = VC.VOICE_ROOT / scene_id
    vd.mkdir(parents=True, exist_ok=True)
    if ext in CONVERT_EXTS:
        dst = _free_name(data, index, scene_id, ".ogg", keep_stem)
        _to_ogg(src, dst)
        src.unlink()
    else:
        dst = _free_name(data, index, scene_id, ext, keep_stem)
        shutil.move(str(src), str(dst))
    rel = dst.relative_to(VC.REPO).as_posix()
    _set_voice_key(scene_file, data, index, rel)
    levels = _drop_levels(scene_id, index, [own, rel])
    _forget_rewrite(scene_id, index)
    _note_said(scene_id, data, index, own, part, archived, rel, node.get("text", ""))
    _mark_changed()
    return {"scene": scene_id, "index": index, "take": rel, "archived": archived, "levels_dropped": levels}


def restore(scene_id, index):
    """The newest replaced take back into the game; the current one is kept."""
    scene_file, data, node = _node(scene_id, index)
    old = _replaced(scene_id, index)
    if not old:
        raise ValueError(f"{scene_id} #{index} has no earlier take kept")
    last = old[-1]
    name = last.name.rsplit(".", 1)[0]          # NNN.ext.<stamp>[-k] → NNN.ext
    own = _own_take(data, index)
    part = node.get("voice_part")
    keep_stem = Path(own).stem if own else ""
    archived = _archive_current(scene_id, index, data)
    vd = VC.VOICE_ROOT / scene_id
    vd.mkdir(parents=True, exist_ok=True)
    dst = _free_name(data, index, scene_id, Path(name).suffix, keep_stem)
    shutil.move(str(last), str(dst))
    rel = dst.relative_to(VC.REPO).as_posix()
    _set_voice_key(scene_file, data, index, rel)
    levels = _drop_levels(scene_id, index, [own, rel])
    _note_said(scene_id, data, index, own, part, archived, rel, (last.name,))
    _mark_changed()
    return {"scene": scene_id, "index": index, "take": rel, "archived": archived, "levels_dropped": levels}


def discard(scene_id, index):
    _node(scene_id, index)
    n = 0
    d = TAKES / scene_id
    if d.is_dir():
        for f in d.glob(f"{index:03d}.*"):
            f.unlink()
            n += 1
    return {"scene": scene_id, "index": index, "discarded": n}


def main(argv):
    if not argv or argv[0] not in ("cast", "lines", "needs", "gauntlet"):
        print(__doc__)
        return 1
    if argv[0] == "cast":
        for r in cast():
            print(f"{r['key']:<28} {r['lines']:>5} lines  {r['voiced']:>5} with a take  {r['scenes']:>4} scenes"
                  + ("" if r["voice_id"] else "  (no voice ID)"))
        return 0
    if argv[0] == "gauntlet":
        d = gauntlet(argv[1] if len(argv) > 1 else None)
        for l in d["lines"]:
            print(f"#{l['index']:03d} {l['need'] or 'has a take':<10} {l['speaker']:<16} {VC.speakable_text(l['text'])[:80]}")
        for w in d["voices"]:
            print(f"voice {w['key']}: {w['lines']} line(s), {w['need']} to record" + ("" if w["voice_id"] else "  (NO VOICE CHOSEN)"))
        for s in d["scripts"]:
            print(f"{s['id']}: {s['lines']} lines, {s['missing']} with no take, {s['rewritten']} reworded since, "
                  f"{s['chars_needed']} characters to speak")
        return 0
    if argv[0] == "needs":
        d = needs(vol=argv[1] if len(argv) > 1 else None, what="rewritten")
        for l in d["lines"]:
            print(f"{l['scene']:<34} #{l['index']:03d} {'voice' if l['why'] == 'speaker' else 'words':<6}"
                  f"{l['speaker']:<20} {VC.speakable_text(l['text'])[:70]}")
        for v, c in sorted(d["summary"]["vols"].items(), key=lambda x: int(x[0])):
            print(f"vol {v}: {c['rewritten']} rewritten, {c['missing']} never voiced")
        print(f"{len(d['lines'])} rewritten line(s) listed, {d['chars']} characters to speak")
        return 0
    p = performance(argv[1])
    for l in p["lines"]:
        print(f"{l['scene']:<40} #{l['index']:03d} {l['role']:<8} {l['take'] or '(no take)':<50} {VC.speakable_text(l['text'])[:60]}")
    print(f"{len(p['lines'])} line(s), {p['chars']} characters to speak · voice {p['voice_id'] or '(none)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
