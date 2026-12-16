#!/usr/bin/env python3
"""render_missing_sfx.py — every SFXBank preset has its WAV (2026-12-17).

New audio binaries are not committed (.gitignore: "nothing new gets in"),
so a preset authored after that rule exists on the machine that rendered
it and nowhere else. This renders, from slowstick_synth.py, every preset
SFXBank.PRESET_MAP names whose file is not on disk. It never overwrites:
a recorded sound dropped over a synthesized one stays.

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
    for tid in beds.ROOM_TONES:
        wav = os.path.join(GODOT, "assets", "audio", "bgm", tid + ".wav")
        if os.path.exists(wav):
            continue
        if check:
            print("  missing: assets/audio/bgm/%s.wav" % tid)
        else:
            import subprocess
            subprocess.run([sys.executable, os.path.join(HERE, "author_vn_beds.py"), tid], check=False,
                           stdout=subprocess.DEVNULL)
            print("  rendered assets/audio/bgm/%s.wav" % tid if os.path.exists(wav) else "  FAILED %s" % tid)
        made += 1
    if absent:
        print("  no file and no synth preset: " + ", ".join(absent))
    print("render_missing_sfx · %d %s · %d with nothing to render from" % (
        made, "missing" if check else "rendered", len(absent)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
