#!/usr/bin/env python3
"""speaker_field_audit.py — a line's two speaker fields agree (pass 697).

Some vol 5 say nodes carry two speaker fields: `c` (who speaks, as written)
and `char` (what GameEngine shows as the name and what the Voice Studio
voices). Pass 695 found 38 lines in vol5_ch19_sun / vol5_ch20_judgement whose
`char` disagreed with `c` — John and Elicia swapped line by line, Maya and
Jimmy's phone call labelled "antonio", Philip as "natalie" — so the wrong name
showed and the wrong voice was recorded. This fails any say/think node whose
`c` and `char` name different people.

`the_frog` / `frog` are the same name (a leading "the_" is ignored, as are
case and spaces). A deliberate disagreement goes in ALLOW with its reason.

    python3 godot/tools/audit/speaker_field_audit.py
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, "..", ".."))

# (scene id, c, char): a disagreement the text means
ALLOW = {
    # the stranger at the World's end is Dean, unrevealed: the line shows
    # "Stranger" and is voiced as the stranger on purpose
    ("vol5_ch21_world", "dean", "stranger"),
    # the same speaker, the long name on screen
    ("vol5_ch21_world", "third", "third_consciousness"),
}


def norm(s):
    s = str(s).strip().lower().replace(" ", "_")
    return s[4:] if s.startswith("the_") else s


def main():
    bad = []
    n = 0
    for f in sorted(glob.glob(os.path.join(GODOT, "resources", "scenes", "*", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        nodes = d.get("nodes", []) if isinstance(d, dict) else d
        sid = os.path.splitext(os.path.basename(f))[0]
        for i, x in enumerate(nodes):
            if not isinstance(x, dict) or x.get("t") not in ("say", "think"):
                continue
            if "c" not in x or "char" not in x:
                continue
            n += 1
            c, ch = norm(x["c"]), norm(x["char"])
            if c != ch and (sid, c, ch) not in ALLOW:
                bad.append((sid, i, x["c"], x["char"], str(x.get("text", ""))[:70]))
    print("speaker_field_audit · %d line(s) with both speaker fields · %d disagree" % (n, len(bad)))
    for sid, i, c, ch, t in bad:
        print("  %s n%d  c=%s  char=%s  | %s" % (sid, i, c, ch, t))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
