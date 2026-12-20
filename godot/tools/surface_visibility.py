#!/usr/bin/env python3
"""surface_visibility.py — how much of each surface class SURVIVES the frame (pass 807).

The surface kit's grain is laid on in 3D and then the VN painter washes the
frame; what the player sees is what survives both. This measures it per
class, from three renders of the same lines:

    BITS MM_SURFACE_DEBUG=bit:K, K = 0..4, into BITS/bit0 .. BITS/bit4 —
                             five black/white planes of each part's class
                             code (kit order + 1; bare 30, skipped 31)
    ON   normal              the kit on
    OFF  MM_SURFACE_KIT=0    the kit off

For every class, over the pixels the coverage view paints that class
(decoded from the five planes; a pixel counts only where every plane is
clearly black or white, so portraits and text drop out; 3 px off every
class edge so silhouettes don't count), it compares fine-detail energy (the frame
minus a 2 px blur, on luminance) ON vs OFF:

    gain = energy(ON) / energy(OFF)     1.0 = the kit adds nothing visible

    python3 godot/tools/surface_visibility.py BITS ON OFF

Prints one row per class: pixels seen, energy OFF / ON, gain. A class whose
gain stays near 1 is invisible to the player whatever its `contrast` says;
one far above the rest is the loud one.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))


def legend():
    kit = json.load(open(os.path.join(HERE, "..", "resources", "vn", "surface_kit.json")))
    names = {i + 1: c for i, c in enumerate(kit["order"])}
    names[30] = "_bare"
    names[31] = "_skip"
    return names


def class_map(bits_dir, frame):
    code = None
    ok = None
    for k in range(5):
        a = np.asarray(Image.open(os.path.join(bits_dir, "bit%d" % k, frame)).convert("L"), float) / 255.0
        on = a > 0.6
        sure = (a > 0.6) | (a < 0.25)
        code = (on.astype(int) << k) if code is None else code | (on.astype(int) << k)
        ok = sure if ok is None else ok & sure
    ok &= code > 0
    edge = np.zeros_like(ok)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= np.roll(code, (dy, dx), axis=(0, 1)) != code
    em = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    ok &= np.asarray(em) == 0
    return code, ok


def hp(img):
    g = img.convert("L")
    a = np.asarray(g, float)
    b = np.asarray(g.filter(ImageFilter.GaussianBlur(2)), float)
    return np.abs(a - b)


def main():
    bits_dir, on_dir, off_dir = sys.argv[1:4]
    names = legend()
    tot = {}
    for f in sorted(os.listdir(os.path.join(bits_dir, "bit0"))):
        if not f.endswith(".png") or not os.path.exists(os.path.join(off_dir, f)):
            continue
        on = Image.open(os.path.join(on_dir, f))
        off = Image.open(os.path.join(off_dir, f))
        code, ok = class_map(bits_dir, f)
        ok[int(code.shape[0] * 0.62):, :] = False     # the dialogue box lives down here
        hon, hoff = hp(on), hp(off)
        for c, n in names.items():
            m = ok & (code == c)
            npx = int(m.sum())
            if npx < 400:
                continue
            t = tot.setdefault(n, [0, 0.0, 0.0, set()])
            t[0] += npx
            t[1] += float(hoff[m].sum())
            t[2] += float(hon[m].sum())
            t[3].add(f)
    print(f"{'class':12s} {'pixels':>9s} {'frames':>6s} {'off':>6s} {'on':>6s} {'gain':>6s}")
    for n, (c, eo, en, fr) in sorted(tot.items(), key=lambda kv: -(kv[1][2] / max(kv[1][1], 1e-6))):
        print(f"{n:12s} {c:9d} {len(fr):6d} {eo / c:6.2f} {en / c:6.2f} {en / max(eo, 1e-6):6.2f}")


if __name__ == "__main__":
    main()
