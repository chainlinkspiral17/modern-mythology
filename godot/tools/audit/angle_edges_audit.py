#!/usr/bin/env python3
"""angle_edges_audit.py — mending the sky of a painted angle works right up to the edge of the picture (2026-12-25, Andy, at the water tower:
"Stopped: IndexError: index 2048 is out of bounds for axis 1 with size 2048"). A second sun near the right edge was painted out with sky from beside it,
and up to 2 % of that sky lay past the edge. It only happened for some spots, so this tries spots along every edge and corner, at the size the angles are
painted in, and that clouds and a white tank are left alone. A GATE where numpy and OpenCV are installed (run_all_audits.sh); without them it says so and passes. About half a minute. Run it after any change to angle_tool.py.

  python3 godot/tools/audit/angle_edges_audit.py"""
import sys, types
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "splat"))
try: import numpy as np, cv2, angle_tool as A
except ImportError as e: print("angle_edges_audit: left out here (%s)" % e); sys.exit(0)
W, H = 2048, 1152; bad = []; n = 0; rng = np.random.default_rng(1); img = cv2.resize(rng.random((18, 32, 3)).astype(np.float32) * 120 + 40, (W, H), interpolation=cv2.INTER_CUBIC)
full = np.full((H, W), 100., np.float32); low = full.copy(); low[700:] = 5; gap = low.copy(); gap[:, 500:640] = 5      # sky all over · sky over ground · a tower stands in it
spots = [(x, y) for y in (0, 40, 360, 690) for x in (0, 60, 420, 1160, 1640, 1700, 1990, W - 1)]
for name, z in (("open sky", full), ("sky over ground", low), ("a tower in the sky", gap)):
    V = types.SimpleNamespace(z=z, reach=100., w=W, h=H)
    for x, y in spots:
        if z[y, x] < 98: continue
        n += 1
        try:
            out = A.clear_sky(img.copy(), V, x, y, 90)
            if out.shape != img.shape or not np.isfinite(out).all(): bad.append("a second sun at %d, %d (%s): the picture came back broken" % (x, y, name))
        except Exception as e: bad.append("a second sun at %d, %d (%s): %s: %s" % (x, y, name, type(e).__name__, e))
for box in ([.9, 0, 1, .3], [0, .2, .12, .5], [.4, 0, .6, .1], [.95, .5, 1, .62], [0, 0, .05, .05]):
    n += 1
    try: A.sky_beside(img.copy(), low > 98, [box])
    except Exception as e: bad.append("something in the sky at %s: %s: %s" % (box, type(e).__name__, e))
# what is a second sun and what is not: at sunrise the tool once took lit clouds and a white tank for one, and laid sky over them
base = np.full((H, W), 120, np.float32); sky = low > 98; cloud = cv2.GaussianBlur((rng.random((H, W)) > .5).astype(np.float32), (0, 0), 22); cloud = np.clip((cloud - np.percentile(cloud, 60)) / np.ptp(cloud) * 3, 0, 1) * 70; yy, xx = np.mgrid[0:H, 0:W]
for name, extra, x, y, want in (("a sun over clouds", 120 * np.exp(-(np.hypot(xx - 1200, yy - 300) / 30) ** 6), 1200, 300, True), ("a moon near the edge", 120 * np.exp(-(np.hypot(xx - 2000, yy - 60) / 26) ** 6), 2000, 60, True), ("a white tank on legs", 80. * ((abs(xx - 800) < 95) & (yy > 100) & (yy < 330) | (abs(abs(xx - 800) - 80) < 12) & (yy >= 330)), 800, 250, False), ("a lit cloud", None, 0, 0, False)):
    pic = np.clip(base + cloud, 0, 190) if extra is None else np.clip(np.where(extra > 8, base + extra, base + cloud * .6), 0, 250); l = np.where(sky, A.soft(pic.astype(np.float32), 9), 0); n += 1
    if extra is None: y, x = np.unravel_index(int(l.argmax()), l.shape)
    if A.shines(l, A.soft(pic.astype(np.float32), 3), sky, int(x), int(y), None) != want: bad.append("%s is %s for a second sun" % (name, "not taken" if want else "taken"))
for b in bad[:20]: print("  ✗ " + b)
print("angle_edges_audit: %d places in the sky, %d faults" % (n, len(bad))); sys.exit(bool(bad))
