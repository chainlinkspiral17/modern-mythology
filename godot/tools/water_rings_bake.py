#!/usr/bin/env python3
"""water_rings_bake.py — rain rings on water, as 8 tileable normal-map frames.

LocaleWater (scripts/LocaleWater.gd) lays these through the water material's
DETAIL NORMAL while the scene asks for rain, cycling the frames so rings are
born, spread and fade where the drops land (2026-12-19, "keep going" after the
water pass). One tile is 1 m of water at 256 px; each ring grows to ~0.2 m,
wraps at the tile's edges (no seams), and is born at its own phase so the
8-frame loop has no visible beat.

Computed here, once (numpy): per-pixel work in GDScript at load would cost
seconds. Deterministic (fixed seed): re-running writes the same files.

    python3 godot/tools/water_rings_bake.py
    -> godot/assets/textures/water/rain_rings_0.png .. rain_rings_7.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "assets", "textures", "water"))
N = 256            # pixels per 1 m tile
FRAMES = 8
RINGS = 46         # drops landing in a square metre over one loop
R_MAX = 0.20       # metres a ring grows to
WIDTH = 0.012      # metres, the ring's crest
SLOPE = 5.0        # normal strength


def main():
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        print("needs numpy and Pillow")
        return 2
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(7719)
    cx = rng.random(RINGS)
    cy = rng.random(RINGS)
    phase = rng.random(RINGS)
    size = rng.uniform(0.6, 1.0, RINGS)
    yy, xx = np.mgrid[0:N, 0:N] / N
    for f in range(FRAMES):
        h = np.zeros((N, N))
        for i in range(RINGS):
            age = (f / FRAMES + phase[i]) % 1.0
            r = age * R_MAX * size[i]
            amp = (1.0 - age) ** 1.6
            # wrapped distance on the tile, so a ring crossing an edge comes back on the other side
            dx = np.abs(xx - cx[i]); dx = np.minimum(dx, 1.0 - dx)
            dy = np.abs(yy - cy[i]); dy = np.minimum(dy, 1.0 - dy)
            d = np.sqrt(dx * dx + dy * dy)
            h += amp * np.exp(-((d - r) / WIDTH) ** 2)
        gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * SLOPE
        gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * SLOPE
        n = np.stack([-gx, gy, np.ones_like(h)], axis=-1)       # OpenGL: green up
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        img = np.clip((n * 0.5 + 0.5) * 255.0 + 0.5, 0, 255).astype(np.uint8)
        path = os.path.join(OUT, "rain_rings_%d.png" % f)
        Image.fromarray(img, "RGB").save(path, optimize=True)
    print("✓ %d frames in %s" % (FRAMES, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
