#!/usr/bin/env python3
"""fog_veil_audit — fog may hide the far edge, never veil the near room.

2026-12-18 (pass 747): seven locale environments carried Godot HEIGHT fog
(fog_height 6-8 m, fog_height_density 0.04-0.10). Height fog does not grow
with distance: every fragment below fog_height takes

    1 - exp(-(fog_height - y) * fog_height_density)

of the fog colour, wherever it stands. At eye level that was 22-39 % of a
flat grey over everything, a car two metres from the lens as much as the
horizon: the darkest 5 % of a New Auburn lot frame sat at 96/255 under it
and at 48 without it (the user's "washed out imagery"). Distance fog
(fog_density) is the tool for a dissolving edge.

Fails when, in any locale's Environment with fog on:
  · the height veil at 1 m above the floor is over 5 %, or
  · the distance veil at 3 m (1 - exp(-3 * fog_density)) is over 10 %.
A room that wants a mist on purpose lowers fog_height under the floor of
the frame or says so here in ALLOW with the reason.

Exit 1 on any finding; the last line is the summary.
"""
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
HEIGHT_MAX = 0.05
NEAR_MAX = 0.10
ALLOW = {}   # scene stem -> reason


def _num(v, default):
    if v is None:
        return default
    try:
        return float(v.split(";")[0].strip())
    except ValueError:
        return default


def main() -> int:
    findings = []
    checked = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "scenes", "locales", "*.tscn"))):
        stem = os.path.basename(path)[:-5]
        text = open(path, encoding="utf-8").read()
        for m in re.finditer(r'\[sub_resource type="Environment"[^\]]*\](.*?)(?=\n\[|\Z)', text, re.S):
            body = m.group(1)

            def g(key):
                mm = re.search(r"\n" + key + r" = ([^\n]+)", body)
                return mm.group(1) if mm else None

            if (g("fog_enabled") or "").split(";")[0].strip() != "true":
                continue
            checked += 1
            if stem in ALLOW:
                continue
            hd = _num(g("fog_height_density"), 0.0)
            h = _num(g("fog_height"), 0.0)
            dens = _num(g("fog_density"), 0.01)
            veil_h = 1.0 - math.exp(min(0.0, (1.0 - h) * hd)) if hd > 0.0001 else 0.0
            veil_n = 1.0 - math.exp(-3.0 * dens)
            if veil_h > HEIGHT_MAX:
                findings.append("HEIGHT  %s: fog_height %.1f, fog_height_density %.3f veils %.0f %% of every frame at 1 m"
                                % (stem, h, hd, veil_h * 100.0))
            if veil_n > NEAR_MAX:
                findings.append("NEAR    %s: fog_density %.4f veils %.0f %% at 3 m" % (stem, dens, veil_n * 100.0))
    for f in findings:
        print(f)
    print("fog_veil_audit · %d fogged environment(s) · %d veil(s) over the near room" % (checked, len(findings)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
