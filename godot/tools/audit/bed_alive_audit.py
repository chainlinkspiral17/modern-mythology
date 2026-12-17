#!/usr/bin/env python3
"""bed_alive_audit.py — the bed is PLAYING (2026-12-18, THE SOUND PASS draft 12).

From 2026-07-13 to 2026-12-17 every room tone in the game played at -80 dB:
AudioMgr muted the hum's player and never raised it. No gate could have
seen it, because no gate listened. This one does, without a renderer: it
plays a passage in auto-play (tools/VnAutoTrace, --headless, --levels) and
reads each bus's peak, once a second.

  ALIVE   in a room with a tone the Ambient bus is heard (peak over -55 dB);
          in the rain the Weather bus is (over -50 dB);
  UNDER   neither is as loud as a voice (peak under -14 dB): unmuted and
          untrimmed, the first tone measured -19 dBFS, the voices' own level.

Needs Godot (GODOT_BIN, or godot4 / godot on PATH) and the bed files, which
are not in git: without either it says so and passes.

    python3 godot/tools/audit/bed_alive_audit.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# (scene, from node, lines, the bed file the room plays, the weather bed or "")
PASSAGES = [
    ("vol5_ch1_magician", 7, 3, "assets/audio/bgm/vol5_cathedral_drone.wav", ""),
    ("vol7_ch1_finn", 17, 4, "assets/audio/bgm/vol7_cabin_woodstove.wav", "assets/audio/bgm/air_rain_light.wav"),
]
ALIVE_AMBIENT_DB = -55.0
ALIVE_WEATHER_DB = -50.0
CEILING_DB = -14.0


def godot_bin():
    env = os.environ.get("GODOT_BIN", "").strip()
    if env:
        return env
    for name in ("godot4", "godot"):
        p = shutil.which(name)
        if p:
            return p
    return ""


def peaks(tsv):
    """bus -> the loudest once-a-second peak after the first two seconds."""
    out = {}
    for line in open(tsv, encoding="utf-8"):
        bits = line.rstrip("\n").split("\t")
        if len(bits) < 4 or bits[2] != "lvl" or float(bits[0]) < 2.0:
            continue
        for part in bits[3].split(" | "):
            name, _, val = part.rpartition(" ")
            out[name] = max(out.get(name, -200.0), float(val))
    return out


def main():
    gd = godot_bin()
    if not gd:
        print("bed_alive_audit · no Godot here (set GODOT_BIN): not run")
        return 0
    problems, ran = [], 0
    for scene, start, lines, bed, air in PASSAGES:
        if not os.path.exists(os.path.join(GODOT, bed)):
            print("bed_alive_audit · %s: %s is not on this machine — not measured" % (scene, bed))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            tsv = os.path.join(tmp, "t.tsv")
            subprocess.run([gd, "--headless", "--path", GODOT, "res://tools/VnAutoTrace.tscn", "--",
                            "--scene", scene, "--from", str(start), "--lines", str(lines),
                            "--speed", "2", "--levels", "--out", tsv],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900, check=False)
            if not os.path.exists(tsv):
                problems.append("%s: the trace wrote nothing" % scene)
                continue
            pk = peaks(tsv)
        ran += 1
        amb = pk.get("Ambient", -200.0)
        if amb < ALIVE_AMBIENT_DB:
            problems.append("SILENT  %s: the room tone peaks at %.0f dB on the Ambient bus (alive is over %.0f)"
                            % (scene, amb, ALIVE_AMBIENT_DB))
        elif amb > CEILING_DB:
            problems.append("LOUD    %s: the room tone peaks at %.0f dB, a voice's level (ceiling %.0f)"
                            % (scene, amb, CEILING_DB))
        if air and os.path.exists(os.path.join(GODOT, air)):
            wx = pk.get("Weather", -200.0)
            if wx < ALIVE_WEATHER_DB:
                problems.append("SILENT  %s: the weather peaks at %.0f dB on the Weather bus (alive is over %.0f)"
                                % (scene, wx, ALIVE_WEATHER_DB))
            elif wx > CEILING_DB:
                problems.append("LOUD    %s: the weather peaks at %.0f dB (ceiling %.0f)" % (scene, wx, CEILING_DB))
        print("   %-20s Ambient %4.0f dB · Weather %4.0f dB · BGM %4.0f dB (bus peaks)"
              % (scene, amb, pk.get("Weather", -200.0), pk.get("BGM", -200.0)))
    for p in problems:
        print(p)
    print("bed_alive_audit · %d passage(s) played · %d problem(s)" % (ran, len(problems)))
    # Godot rewrites project.godot on every open; leave the tree as it was
    subprocess.run(["git", "-C", GODOT, "checkout", "-q", "--", "project.godot"], check=False)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
