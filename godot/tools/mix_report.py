#!/usr/bin/env python3
"""mix_report.py — the game's own mixdown, measured (2026-12-18, THE SOUND PASS draft 11).

Nothing in the sound of the visual novel had ever been measured as it
leaves the game. The first time it was, every room tone turned out to be
playing at -80 dB (lore/_SOUND_EDIT_PLAYBOOK.md, rule 9).

Godot's movie writer records the mix; tools/VnAutoTrace writes what was
on the page when. Capture a passage twice, with and without the voices:

    cd godot
    godot --path . --resolution 320x180 --write-movie /tmp/mix.avi --fixed-fps 20 \\
        res://tools/VnAutoTrace.tscn -- --scene vol5_ch1_magician --lines 8 --speed 1 --out /tmp/mix.tsv
    godot --path . --resolution 320x180 --write-movie /tmp/bed.avi --fixed-fps 20 \\
        res://tools/VnAutoTrace.tscn -- --scene vol5_ch1_magician --lines 8 --speed 1 --bed --out /tmp/bed.tsv
    ffmpeg -y -i /tmp/mix.avi -vn -ac 1 /tmp/mix.wav && ffmpeg -y -i /tmp/bed.avi -vn -ac 1 /tmp/bed.wav
    python3 tools/mix_report.py /tmp/mix.wav /tmp/mix.tsv          # each voiced line's level, and the gaps
    python3 tools/mix_report.py /tmp/bed.wav /tmp/bed.tsv --bed    # the bed alone, second by second

(--speed 1: the movie's clock is the game's. No renderer is needed for the
per-bus peaks: add --levels to a --headless trace and read its `lvl` rows.)

WHAT TO LOOK FOR (the targets the 2026-12-18 calibration used, against
voices that measure about -19 dBFS):
    a room tone ........ about 20 dB under the voice
    rain outdoors ...... about 14 dB under;  indoors about 23 dB under
    a storm ............ about 4 dB over the rain
    between two lines .. the bed's level, not silence (-50 dBFS and under
                         is a bed that is not playing)
"""
import array
import math
import sys
import wave


def load(path):
    w = wave.open(path, "rb")
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    if sw != 2:
        raise SystemExit("mix_report: 16-bit WAV only (ffmpeg -i in.avi -vn -ac 1 out.wav)")
    a = array.array("h")
    a.frombytes(w.readframes(n))
    w.close()
    if ch > 1:
        a = a[::ch]
    return sr, a


def db(a, i0, i1):
    i0, i1 = max(0, i0), min(len(a), i1)
    if i1 - i0 < 16:
        return -180.0
    s = 0
    for x in a[i0:i1]:
        s += x * x
    return 20.0 * math.log10(max(1e-9, math.sqrt(s / (i1 - i0)) / 32768.0))


def rows(path):
    out = []
    for line in open(path, encoding="utf-8"):
        bits = line.rstrip("\n").split("\t")
        if len(bits) >= 4:
            out.append((float(bits[0]), bits[1], bits[2], bits[3]))
    return out


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 1
    sr, a = load(args[0])
    tr = rows(args[1])
    print("%s · %.1f s · whole file %.1f dBFS" % (args[0], len(a) / sr, db(a, 0, len(a))))
    if "--bed" in sys.argv:
        marks = {}
        for t, _idx, ev, det in tr:
            if ev in ("bg", "air", "sfx"):
                marks.setdefault(int(t), []).append("%s %s" % (ev, det.replace("3d:", "")))
        line = []
        for sec in range(int(len(a) / sr)):
            if sec in marks:
                if line:
                    print("   " + " ".join(line))
                    line = []
                print("  %4d s  %s" % (sec, " · ".join(marks[sec])))
            line.append("%.0f" % db(a, sec * sr, (sec + 1) * sr))
        if line:
            print("   " + " ".join(line))
        return 0
    voices, gaps = [], []
    start, last_end = None, 0.0
    for t, idx, ev, det in tr:
        if ev == "v_start":
            if t - last_end > 0.25:
                g = db(a, int((last_end + 0.1) * sr), int((t - 0.05) * sr))
                gaps.append(g)
                print("   between  %7.2f - %7.2f   %6.1f dBFS" % (last_end, t, g))
            start = (t, idx)
        elif ev == "v_end" and start is not None:
            v = db(a, int(start[0] * sr), int(t * sr))
            voices.append(v)
            print("   n%-5s   %7.2f - %7.2f   %6.1f dBFS  voice" % (start[1], start[0], t, v))
            last_end, start = t, None
        elif ev in ("sfx", "air"):
            print("   %s %s at %.2f" % (ev, det, t))
    if voices and gaps:
        vm, gm = sum(voices) / len(voices), sum(gaps) / len(gaps)
        print("\nvoices %.1f dBFS (mean of %d) · between lines %.1f dBFS (mean of %d) · the bed sits %.0f dB under the voice"
              % (vm, len(voices), gm, len(gaps), vm - gm))
        if gm < -50.0:
            print("  -50 dBFS and under between lines: no bed is playing there.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
