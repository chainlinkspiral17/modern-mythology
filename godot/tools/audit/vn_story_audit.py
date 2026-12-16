#!/usr/bin/env python3
"""VN story audit — every directive in every chapter must RESOLVE.

Born 2026-08-30, the day the VN pillar was declared the focus
("bring it up to top tier professional level"). The first mark of a
professional book is that nothing in it dangles: every background
preset, CG path, jump target, mood, beat, and panel a chapter names
must exist. The engine degrades gracefully (missing bg → warning,
missing panel → silent nothing), which is exactly why these rot
unnoticed — a broken reference LOOKS like a stylistic choice.

Checks across resources/scenes/vol*/*.json:
  1.  JSON parses; scene ids unique.
  2.  bg "3d:<preset>" → preset exists in Background3D.CAMERA_PRESETS.
  3.  bg non-3d src → file exists on disk.
  4.  cg src → file exists.
  5.  substrate src → <root><src>.json or .png exists.
  6.  composition src → compositions/<src>.json exists.
  7.  jump/choice/check scene targets → a scene with that id exists.
  8.  choice goto / check pass+fail indices in node range.
  9.  [mood:x] → a MoodCycler mood name.
 10.  [beat:x] → a VnDirector BEATS key.
 11.  [trip:x] → 0..1.5, reset, off or full (TripSync scene scale).
 12.  [register:x] → a TripSync.REGISTERS name, or reset.
 11.  [panel:x] → resources/vn/panels/<x>.json (x=off ok).
 12.  bgm/sfx src → audio file exists.
 13.  unknown node types (vs the engine's dispatch table).
Info-only (reported, never fails):
  - voice files missing (the voice program is aspirational)
  - distinct char names with counts (typo hunting by eye)

Usage:
    python3 godot/tools/audit/vn_story_audit.py            # all vols
    python3 godot/tools/audit/vn_story_audit.py vol5 vol6  # some
    python3 godot/tools/audit/vn_story_audit.py --chars    # char report
"""
import os as _os, sys as _sys
_sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__))))
import inline_view as IV   # a line can change the room itself: [view:preset] (pass 447)
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SCENES = os.path.join(GODOT, "resources", "scenes")
PANELS = os.path.join(GODOT, "resources", "vn", "panels")
SUBSTRATES = os.path.join(GODOT, "resources", "substrates")
COMPOSITIONS = os.path.join(SUBSTRATES, "compositions")

NODE_TYPES = {
    "narrate", "say", "think", "choice", "show", "hide", "bg",
    "substrate", "composition", "bgm", "sfx", "flag", "jump", "end",
    "interlude", "cg", "videoscene", "gallery", "retired",
}
BEATS = {"still", "hit", "chill", "lift"}
DIRECT_RX = re.compile(r"^\[(\w+):([^\]]*)\]")
# Node types GameEngine._dispatch runs through _directed(), i.e. the
# only ones whose `text` may carry a leading directive.
DIRECTED_TYPES = ("narrate", "say", "think", "interlude")


def camera_presets():
    src = open(os.path.join(GODOT, "scripts", "vn", "Background3D.gd")).read()
    m = re.search(r"const CAMERA_PRESETS := \{", src)
    depth = 0
    keys = set()
    for line in src[m.start():].splitlines():
        depth += line.count("{") - line.count("}")
        km = re.match(r'\s*"([\w~]+)":\s*\{', line)
        if km and depth >= 1:
            keys.add(km.group(1))
        if depth == 0 and "{" in line is False:
            break
        if depth <= 0 and keys:
            break
    return keys


_SFX = None


def sfx_presets():
    """The names SFXBank.PRESET_MAP can play."""
    global _SFX
    if _SFX is None:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                "autoload", "SFXBank.gd"), encoding="utf-8").read()
        body = src[src.index("const PRESET_MAP := {"):]
        body = body[:body.index("\n}")]
        _SFX = set(re.findall(r'^\s*"([a-z0-9_]+)":\s*\[', body, re.M))
    return _SFX


_AIR = None


def air_layers():
    """The weather layers `[air:NAME]` can start (resources/audio/weather.json)."""
    global _AIR
    if _AIR is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                            "resources", "audio", "weather.json")
        _AIR = set(json.load(open(path, encoding="utf-8")).get("air", {}))
    return _AIR


def registers():
    """The register names TripSync.REGISTERS defines."""
    src = open(os.path.join(GODOT, "autoload", "TripSync.gd"),
               encoding="utf-8").read()
    i = src.find("const REGISTERS")
    if i < 0:
        return set()
    body = src[i:src.find("\n}", i)]
    return set(re.findall(r'\n\t"(\w+)":\s*\{', body))


def mood_names():
    src = open(os.path.join(GODOT, "scripts", "MoodCycler.gd")).read()
    return set(re.findall(r'"name":\s*"(\w+)"', src))


def exists(rel):
    return os.path.exists(os.path.join(GODOT, rel))


def leading_directives(text):
    out = []
    while text.startswith("["):
        m = DIRECT_RX.match(text)
        if not m:
            break
        out.append((m.group(1), m.group(2).strip()))
        text = text[m.end():]
    return out


def main():
    args = [a for a in sys.argv[1:]]
    chars_only = "--chars" in args
    only = [a for a in args if not a.startswith("-")]

    presets = camera_presets()
    bg_places_path = os.path.join(GODOT, "resources", "vn", "bg_places.json")
    bg_places = {}
    if os.path.exists(bg_places_path):
        with open(bg_places_path, encoding="utf-8") as f:
            bg_places = json.load(f).get("places", {})
    moods = mood_names()

    # The index is RUNTIME TRUTH: SceneDataDB only loads scene ids
    # listed in index.json — a file on disk but unindexed is
    # unreachable, and a jump to it fails in-game even though the
    # file exists. Audit jump targets against the index, and report
    # orphan files as info (retired stubs live there deliberately).
    indexed = set()
    try:
        idx = json.load(open(os.path.join(SCENES, "index.json")))
        for _vol, ids in idx.items():
            if isinstance(ids, list):
                indexed.update(str(i) for i in ids)
    except Exception as e:
        print("PROBLEM  index.json unreadable: %s" % e)
        sys.exit(1)

    # ALWAYS load every scene file — jump targets cross volumes and
    # the index spans the whole book, so the reference sets must be
    # complete even when `only` limits which files get node checks.
    files = []
    checked_vols = set()
    for vol in sorted(os.listdir(SCENES)):
        vd = os.path.join(SCENES, vol)
        if not os.path.isdir(vd):
            continue
        if not only or vol in only:
            checked_vols.add(vol)
        for fn in sorted(os.listdir(vd)):
            if fn.endswith(".json"):
                files.append(os.path.join(vd, fn))

    scenes = {}
    problems = []
    voice_missing = 0
    voice_total = 0
    char_uses = {}

    for path in files:
        rel = os.path.relpath(path, GODOT)
        try:
            data = json.load(open(path))
        except Exception as e:
            problems.append((rel, "JSON PARSE: %s" % e))
            continue
        sid = str(data.get("id", ""))
        if sid in scenes:
            problems.append((rel, "duplicate scene id '%s' (also %s)" %
                             (sid, scenes[sid][0])))
        scenes[sid] = (rel, data)

    # id → node count for goto range checks
    for sid, (rel, data) in scenes.items():
        if rel.split(os.sep)[-2] not in checked_vols:
            continue
        nodes = data.get("nodes", [])
        n_count = len(nodes)
        for i, n in IV.walk(nodes):
            t = str(n.get("t", ""))
            where = "%s#%d" % (rel, i)
            if t not in NODE_TYPES:
                problems.append((where, "unknown node type '%s'" % t))
            if t == "bg":
                # Engine's _s() maps null → "" (clear-bg); mirror it.
                src = n.get("src") if isinstance(n.get("src"), str) else ""
                if src.startswith("3d:"):
                    if src[3:] not in presets:
                        problems.append((where, "bg 3d preset '%s' not in "
                                         "CAMERA_PRESETS" % src[3:]))
                elif src and not exists(src):
                    # (2026-10-17) GameEngine.resolve_bg plays a stem that
                    # bg_places.json maps to a 3D set instead of the picture
                    # by_scene: one stem, a different view per scene
                    place = bg_places.get(os.path.splitext(os.path.basename(src))[0]) or {}
                    to = str((place.get("by_scene") or {}).get(sid) or place.get("to") or "")
                    if to.startswith("3d:"):
                        if to[3:] not in presets:
                            problems.append((where, "bg %s maps to 3d preset '%s', not in "
                                             "CAMERA_PRESETS" % (src, to[3:])))
                    else:
                        problems.append((where, "bg file missing: %s" % src))
            elif t == "cg":
                src = str(n.get("src", ""))
                if src and not exists(src):
                    problems.append((where, "cg file missing: %s" % src))
            elif t == "substrate":
                src = str(n.get("src", ""))
                if src and not (
                        os.path.exists(os.path.join(SUBSTRATES, src + ".json"))
                        or os.path.exists(os.path.join(SUBSTRATES, src + ".png"))):
                    problems.append((where, "substrate missing: %s" % src))
            elif t == "composition":
                src = str(n.get("src", ""))
                if src and not os.path.exists(
                        os.path.join(COMPOSITIONS, src + ".json")):
                    problems.append((where, "composition missing: %s" % src))
            elif t in ("bgm", "sfx"):
                src = str(n.get("src", ""))
                # AudioMgr falls back across .ogg / .wav / .mp3 (2026-10-17)
                if src and not any(exists(os.path.splitext(src)[0] + x)
                                   for x in (os.path.splitext(src)[1], ".ogg", ".wav", ".mp3")):
                    problems.append((where, "%s file missing: %s" % (t, src)))
            elif t == "jump":
                tgt = str(n.get("scene", ""))
                if tgt and tgt not in scenes:
                    problems.append((where, "jump target '%s' not found" % tgt))
                elif tgt and sid in indexed and tgt not in indexed:
                    problems.append((where, "jump target '%s' exists on disk "
                                     "but is UNINDEXED (unreachable)" % tgt))
            elif t == "choice":
                for oi, opt in enumerate(n.get("opts", [])):
                    tgt = str(opt.get("scene", ""))
                    if tgt and tgt not in scenes:
                        problems.append((where, "opt %d scene '%s' not found"
                                         % (oi, tgt)))
                    elif tgt and sid in indexed and tgt not in indexed:
                        problems.append((where, "opt %d scene '%s' UNINDEXED "
                                         "(unreachable)" % (oi, tgt)))
                    if "goto" in opt:
                        if not (0 <= int(opt["goto"]) < n_count):
                            problems.append((where, "opt %d goto %s out of "
                                             "range (%d nodes)" % (oi, opt["goto"], n_count)))
                        elif int(opt["goto"]) == i:
                            # _run_next reads THEN increments, so a goto
                            # aimed at the choice's own index re-presents
                            # the choice forever. Three shipped (vol7
                            # ch6/ch8) — the traversal sweep caught them
                            # as stalls, this catches them statically.
                            problems.append((where, "opt %d goto %d is the "
                                             "choice itself — infinite loop"
                                             % (oi, i)))
                    chk = opt.get("check")
                    if isinstance(chk, dict):
                        # The engine reads pass/fail from INSIDE the check
                        # dict; authored as siblings they're silently
                        # ignored and both branches fall through.
                        for k in ("pass", "fail"):
                            if k in opt and k not in chk:
                                problems.append((where, "opt %d has '%s' "
                                                 "beside check — must be "
                                                 "inside it" % (oi, k)))
                            if k not in chk:
                                problems.append((where, "opt %d check missing "
                                                 "'%s'" % (oi, k)))
                            elif not (0 <= int(chk[k]) < n_count):
                                problems.append((where, "opt %d check %s=%s "
                                                 "out of range" % (oi, k, chk[k])))
                            elif int(chk[k]) == i:
                                problems.append((where, "opt %d check %s=%d "
                                                 "is the choice itself — "
                                                 "infinite loop" % (oi, k, i)))
            # (2026-12-18) READ, NOT SPOKEN: a `say` whose role says it is a
            # text, a chat or a letter must say HOW it arrives ("via"), or the
            # engine stands its sender in the room (fourteen texts and F.T.'s
            # note did). text / chat → "text"; letter / handwritten → "letter".
            if t == "say":
                role = str(n.get("role", "")).lower()
                via = str(n.get("via", ""))
                if ("letter" in role or "handwritten" in role) and via != "letter":
                    problems.append((where, 'role "%s" needs "via": "letter"' % n.get("role")))
                elif re.search(r"\b(text|chat)\b", role) and via not in ("text", "call"):
                    problems.append((where, 'role "%s" needs "via": "text"' % n.get("role")))
            if t in ("say", "think", "show"):
                cn = str(n.get("char", "")).strip()
                if cn:
                    char_uses[cn] = char_uses.get(cn, 0) + 1
            text = n.get("text", "")
            if isinstance(text, str):
                for kind, arg in leading_directives(text):
                    if kind == "mood" and arg.lower() not in moods:
                        problems.append((where, "[mood:%s] unknown" % arg))
                    elif kind == "beat" and arg.lower() not in BEATS:
                        problems.append((where, "[beat:%s] unknown" % arg))
                    elif kind == "trip":
                        a = arg.lower()
                        ok = a in ("reset", "off", "full")
                        if not ok:
                            try:
                                ok = 0.0 <= float(a) <= 1.5
                            except ValueError:
                                ok = False
                        if not ok:
                            problems.append((where, "[trip:%s] not 0..1.5 / reset / off / full" % arg))
                    elif kind == "register":
                        # `[register:X]` (2026-09-11) — a chapter that
                        # is a different KIND of room from its pillar
                        # names its own register. Must be one TripSync
                        # actually defines, or the cue is a no-op with
                        # a warning nobody reads.
                        if arg.lower() not in registers() | {"reset", ""}:
                            problems.append(
                                (where, "[register:%s] unknown" % arg))
                    elif kind == "sfx":
                        # `[sfx:name [level] [@seconds | @NN%]]` (2026-12-17): the
                        # name must be one SFXBank can play, or the cue is
                        # a warning nobody reads and a silence
                        bits = arg.split()
                        if not bits or bits[0] not in sfx_presets():
                            problems.append((where, "[sfx:%s] is not an SFXBank preset" % arg))
                        if t == "interlude" and any(b.startswith("@") and b.endswith("%") for b in bits[1:]):
                            # a title card has no take and no reading time:
                            # a share-of-the-line cue would wait for the
                            # NEXT line and play there
                            problems.append((where, "[sfx:%s] @NN%% on a title card has nothing to be a share of" % arg))
                        for b in bits[1:]:
                            if b == "pre":
                                continue
                            try:
                                float(b.lstrip("@").rstrip("%"))
                            except ValueError:
                                problems.append((where, "[sfx:%s] level / @seconds / @NN%% must be numbers" % arg))
                    elif kind == "air":
                        # `[air:NAME [in|out]]` (2026-12-18): the weather from
                        # this line on. An unknown layer is a warning in a
                        # log and no rain.
                        bits = arg.split()
                        if not bits or bits[0] not in air_layers() | {"clear", "off", "none"}:
                            problems.append((where, "[air:%s] is not a weather.json layer (or clear)" % arg))
                        if len(bits) > 2 or (len(bits) == 2 and bits[1] not in ("in", "out")):
                            problems.append((where, "[air:%s] takes one layer and, at most, in / out" % arg))
                    elif kind == "panel" and arg.lower() not in ("off", ""):
                        if not os.path.exists(
                                os.path.join(PANELS, arg.lower() + ".json")):
                            problems.append((where, "[panel:%s] missing" % arg))
            # A directive only fires on a node type the engine hands
            # to _directed(). On any other node it RENDERS — the
            # Magician's title card read "[mood:arcana_warehouse]
            # Chapter I — The Magician" on screen for months, because
            # `interlude` was not in that list (it is now). Any other
            # field is the same trap: a directive in `sub` or
            # `caption` is text.
            for fld in ("text", "sub", "caption", "title"):
                fv = n.get(fld, "")
                if not isinstance(fv, str) or not fv.startswith("["):
                    continue
                if DIRECT_RX.match(fv) is None:
                    continue
                if not (fld == "text" and t in DIRECTED_TYPES):
                    problems.append((where,
                        "directive in %s.%s renders as text: %s"
                        % (t, fld, fv[:40])))
            v = n.get("voice", "")
            if isinstance(v, str) and v:
                voice_total += 1
                if not exists(v):
                    voice_missing += 1

    if chars_only:
        for cn, ct in sorted(char_uses.items(), key=lambda x: -x[1]):
            print("%5d  %s" % (ct, cn))
        return

    for iid in sorted(indexed):
        if iid not in scenes:
            problems.append(("index.json", "indexed id '%s' has no file" % iid))
    orphans = sorted(set(scenes) - indexed - {""})
    print("vn_story_audit · %d scene file(s) · %d preset(s) · %d mood(s)"
          % (len(files), len(presets), len(moods)))
    if orphans:
        print("unindexed files (unreachable at runtime · info only): %d "
              "(stubs + retired drafts)" % len(orphans))
    if voice_total:
        print("voice lines: %d referenced · %d missing on disk (info only)"
              % (voice_total, voice_missing))
    if problems:
        for where, msg in problems:
            print("PROBLEM  %-52s %s" % (where, msg))
        print("%d problem(s)" % len(problems))
        sys.exit(1)
    print("0 problems: every directive resolves")


if __name__ == "__main__":
    main()
