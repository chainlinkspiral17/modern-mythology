#!/usr/bin/env python3
"""clerk_back_audit.py — a clerk's back to the wall (REPORT, not a gate).

(2026-12-26, pass 856) The user, on the Gas & Go: "clerks don't have their back and the register
open to most the store behind them. They're usually with their backs to the wall." For every cash
register: which side the clerk stands on (the cash drawer's face, else the stool, on the counter's
short axis), and how far behind them the first tall thing is (a wall, a back bar, a shelf unit).
OPEN = nothing tall within 2.0 m behind the clerk. Supermarket checkout lanes are OPEN by design.

    python3 godot/tools/audit/clerk_back_audit.py [locale ...]
"""
import sys, os, re, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_overlap_audit as P
A = P.A
A.install_stubs()
def tall(b):
    n, c, h = b
    return 2 * h[2] > 1.5 and c[2] - h[2] < 0.6 and max(h[0], h[1]) > 0.5
only = sys.argv[1:]
for path in sorted(glob.glob(os.path.join(A.LOCALES, "build_*.py"))):
    loc = os.path.basename(path)[6:-3]
    if only and loc not in only: continue
    try: boxes, err = P.record_builder(path)
    except Exception: continue
    if not boxes: continue
    regs = [b for b in boxes if (re.search(r"register(machine)?(_body)?$", b[0], re.I) or re.search(r"Checkout_\d+_Register$", b[0])) and not re.search(r"hvac|vent|grille", b[0], re.I)]
    if not regs:
        regs = [b for b in boxes if re.search(r"register", b[0], re.I) and re.search(r"body|base", b[0], re.I)]
    seen = set()
    for r in regs:
        key = (round(r[1][0], 1), round(r[1][1], 1))
        if key in seen: continue
        seen.add(key)
        stools = [b for b in boxes if re.search(r"stool.*(seat|top)", b[0], re.I) and math.dist(b[1][:2], r[1][:2]) < 1.6]
        drawer = [b for b in boxes if re.search(r"drawer_(face|pull)", b[0], re.I) and re.search(r"register", b[0], re.I) and math.dist(b[1][:2], r[1][:2]) < 0.6]
        how = None
        if drawer: tx, ty = drawer[0][1][0], drawer[0][1][1]; how = "drawer"
        elif stools: tx, ty = min(stools, key=lambda s: math.dist(s[1][:2], r[1][:2]))[1][:2]; how = "stool"
        else: continue
        dx, dy = tx - r[1][0], ty - r[1][1]
        if abs(dx) < 0.02 and abs(dy) < 0.02: continue
        # the counter it stands on: the clerk is on its short axis
        under = [b for b in boxes if re.search(r"counter", b[0], re.I) and abs(b[1][0] - r[1][0]) <= b[2][0] + 0.05 and abs(b[1][1] - r[1][1]) <= b[2][1] + 0.05 and max(b[2][0], b[2][1]) > 0.6]
        if under and how == "stool":
            cb = max(under, key=lambda b: max(b[2][0], b[2][1]))
            along_x = cb[2][0] > cb[2][1]
            ux, uy = (0.0, math.copysign(1, dy)) if along_x else (math.copysign(1, dx), 0.0)
        else:
            ux, uy = (math.copysign(1, dx), 0.0) if abs(dx) > abs(dy) else (0.0, math.copysign(1, dy))
        sx, sy = r[1][0] + ux * 0.6, r[1][1] + uy * 0.6
        hit = None
        for k in range(1, 81):
            px, py = sx + ux * k * 0.05, sy + uy * k * 0.05
            for b in boxes:
                n, c, h = b
                if b is r or not tall(b): continue
                if abs(px - c[0]) <= h[0] and abs(py - c[1]) <= h[1]:
                    hit = (round(k * 0.05, 2), n); break
            if hit: break
        flag = "OPEN" if hit is None or hit[0] > 2.0 else "ok  "
        print(flag, "%-26s %-26s by %-6s clerk %s, behind (+%s) -> %s" % (loc, r[0], how, (round(sx,1), round(sy,1)), (ux, uy), hit))
