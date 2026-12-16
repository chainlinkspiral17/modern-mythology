#!/usr/bin/env python3
"""auto_trace_report.py — read a VnAutoTrace timeline as an editor would.

tools/VnAutoTrace.gd plays a chapter in auto-play and writes when each
voice starts and stops. This prints the DEAD AIR between one line's last
word and the next line's first, with what lay between them (a title card,
another place), and where in a long reading each page turned.

    python3 godot/tools/auto_trace_report.py trace.tsv [more.tsv …]

Read it for: the same pause after every line (no edit at all); a reply
that waits as long as a paragraph; a pause over two seconds with no card
or place change in it (a load hitch, a portrait entrance, a line typed
slower than it is spoken); "cut" on a line that is not the last of its
reading (a voice stopped mid-word); pages that turn well before their
share of the reading. (2026-12-17, THE SOUND PASS draft 1.)
"""
import statistics
import sys


def report(path):
    rows = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8") if l.strip()]
    last_end, vstart, between, who, gaps, cuts, sfx, hitches = None, None, [], {}, [], [], [], []
    for t, idx, ev, det in rows:
        t, idx = float(t), int(idx)
        if ev == "v_start":
            if last_end is not None:
                gaps.append((t - last_end[0], last_end[1], idx, "+".join(between)))
            vstart, between = (t, float(det or 0.0), idx), []
        elif ev == "v_end":
            last_end = (t, idx)
            if det == "cut" and vstart and vstart[1] > 0 and (t - vstart[0]) < vstart[1] * 0.9:
                cuts.append((idx, t - vstart[0], vstart[1]))
        elif ev in ("bg", "card"):
            between.append(ev)
        elif ev == "hitch":
            hitches.append((idx, int(det)))
        elif ev == "sfx":
            into = (" %.1f s into n%d's %.1f s take" % (t - vstart[0], vstart[2], vstart[1])) if vstart and t - vstart[0] <= vstart[1] + 0.05 else ""
            sfx.append("   sfx %-18s at n%d%s" % (det, idx, into))
        elif ev == "air":
            sfx.append("   air %-18s at n%d (t %.1f s)" % (det, idx, t))
        elif ev == "line":
            kind, _chars, voiced, name = det.split("|")
            who[idx] = name or kind
            if voiced == "-" and vstart and vstart[1] > 0:
                between.append("page@%.0f%%" % (100.0 * (t - vstart[0]) / vstart[1]))
    print("== %s" % path)
    for g, a, b, btw in gaps:
        print("%6.2f s  n%-4d → n%-4d %-10s → %-10s %s" % (g, a, b, who.get(a, "")[:10], who.get(b, "")[:10], btw))
    plain = [g for g, _a, _b, btw in gaps if "bg" not in btw and "card" not in btw]
    if plain:
        print("   %d line-to-line pauses: median %.2f s, shortest %.2f, longest %.2f, %d distinct (to 0.05 s)" % (
            len(plain), statistics.median(plain), min(plain), max(plain), len({round(g * 20) for g in plain})))
    if hitches:
        print("   %d frozen frame(s) over 80 ms: %s" % (len(hitches), ", ".join("n%d %d ms" % h for h in hitches[:14])
              + (" …" if len(hitches) > 14 else "")))
    for line in sfx:
        print(line)
    for idx, at, total in cuts:
        print("   CUT: n%d's voice stopped %.1f s into a %.1f s take" % (idx, at, total))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        report(p)
