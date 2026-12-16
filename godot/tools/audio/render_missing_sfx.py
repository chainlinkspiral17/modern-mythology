#!/usr/bin/env python3
"""render_missing_sfx.py — every SFXBank preset has its WAV (2026-12-17).

New audio binaries are not committed (.gitignore: "nothing new gets in"),
so a preset authored after that rule exists on the machine that rendered
it and nowhere else. This renders, from slowstick_synth.py, every preset
SFXBank.PRESET_MAP names whose file is not on disk. It never overwrites:
a recorded sound dropped over a synthesized one stays.

The ROOM TONES and weather layers (author_vn_beds.ROOM_TONES) follow the
same rule with one addition (2026-12-18): a tone whose SPEC changed is
rendered again, but only over a file this script rendered itself (it
keeps each render's size and spec in .rendered_tones.json, which is not
in git). A file of any other size is someone's recording and is left
alone. SUPERSEDED lists the sizes of renders made before that record
existed.

    python3 godot/tools/audio/render_missing_sfx.py          # render what is missing
    python3 godot/tools/audio/render_missing_sfx.py --check  # list, render nothing
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import slowstick_synth as synth  # noqa: E402

ROOTS = {"e3": "e3", "cp": "cp", "gauntlet": "gauntlet", "ui": "ui", "ff": "ff", "em": "em",
         "nh": "nh", "pmg": "pmg", "sd": "sd", "sb": "sb", "vn": "vn"}


def bank():
    src = open(os.path.join(GODOT, "autoload", "SFXBank.gd"), encoding="utf-8").read()
    body = src[src.index("const PRESET_MAP := {"):]
    body = body[:body.index("\n}")]
    return re.findall(r'^\s*"([a-z0-9_]+)":\s*\["([a-z0-9_]+)",\s*"([^"]+)"\]', body, re.M)


STATE = os.path.join(HERE, ".rendered_tones.json")

# renders made before the record existed, by exact byte size: draft 6's
# vol7_headland (50 bpm, 42 beats; a hiss under a chord) became wind and
# surf in draft 8
SUPERSEDED = {"vol7_headland": (2222684,)}


def _spec_hash(beds, tid):
    import hashlib
    import json
    blob = json.dumps(beds.compose(tid), sort_keys=True) + "|%s" % getattr(beds, "ROOM_TONE_PEAK", "")
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()


def _load_state():
    import json
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _tone_action(beds, tid, wav, state):
    """'render' (no file), 'rerender' (our own stale render), or ''."""
    if not os.path.exists(wav):
        return "render"
    size = os.path.getsize(wav)
    rec = state.get(tid)
    if isinstance(rec, dict):
        if rec.get("size") == size and rec.get("spec") != _spec_hash(beds, tid):
            return "rerender"
        return ""
    if size in SUPERSEDED.get(tid, ()):
        return "rerender"
    return ""


def main():
    check = "--check" in sys.argv
    made, absent = 0, []
    for name, kind, fname in bank():
        path = os.path.join(GODOT, "assets", "audio", "sfx", ROOTS.get(kind, "e3"), fname)
        if os.path.exists(path):
            continue
        fn = synth.SFX_PRESETS.get(name)
        if fn is None:
            absent.append(name)
            continue
        if check:
            print("  missing: %s" % os.path.relpath(path, GODOT))
            made += 1
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sr = synth.SAMPLE_RATE_DEFAULT
        synth.write_wav(fn(sr), sr, path)
        print("  rendered %s" % os.path.relpath(path, GODOT))
        made += 1
    # the room tones (author_vn_beds.ROOM_TONES): the same rule — a view's
    # bed that is not on this machine is rendered; one that is, is left alone
    import author_vn_beds as beds
    import json
    import subprocess
    state = _load_state()
    for tid in beds.ROOM_TONES:
        wav = os.path.join(GODOT, "assets", "audio", "bgm", tid + ".wav")
        action = _tone_action(beds, tid, wav, state)
        if action == "":
            if os.path.exists(wav) and tid not in state:
                # on disk before the record existed and not a superseded
                # size: take it as it is and remember it
                state[tid] = {"size": os.path.getsize(wav), "spec": _spec_hash(beds, tid)}
            continue
        if check:
            print("  %s: assets/audio/bgm/%s.wav" % ("missing" if action == "render" else "spec changed", tid))
            made += 1
            continue
        if action == "rerender":
            os.remove(wav)
        subprocess.run([sys.executable, os.path.join(HERE, "author_vn_beds.py"), tid], check=False,
                       stdout=subprocess.DEVNULL)
        if os.path.exists(wav):
            state[tid] = {"size": os.path.getsize(wav), "spec": _spec_hash(beds, tid)}
            print("  %s assets/audio/bgm/%s.wav" % ("rendered" if action == "render" else "re-rendered (its spec changed)", tid))
        else:
            print("  FAILED %s" % tid)
        made += 1
    if not check:
        with open(STATE, "w", encoding="utf-8") as f:
            f.write(json.dumps(state, indent=1, sort_keys=True) + "\n")
    if absent:
        print("  no file and no synth preset: " + ", ".join(absent))
    print("render_missing_sfx · %d %s · %d with nothing to render from" % (
        made, "missing" if check else "rendered", len(absent)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
