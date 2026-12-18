#!/usr/bin/env python3
"""surface_kit_prep.py — turn a CC0 texture download into a SURFACE KIT class.

THE SURFACE KIT (2026-12-18; the user: "we should start getting better quality
imagery for the backgrounds. it's all too flat and ugly. even simple public
domain or stock textures might help."). SurfaceKit.gd lays a tileable surface
on locale parts by world-space triplanar projection, as a LUMINANCE detail
around 1.0 so the builder's colour stays the colour. The per-pixel work is done
here, once, not in GDScript at load:

    python3 godot/tools/surface_kit_prep.py brick ~/Downloads/Bricks076_1K-JPG \
        --credit "Bricks076 · ambientCG · CC0 1.0"

The source is a folder (an unzipped ambientCG / Poly Haven set) or a colour
image. From it: the colour map (`*_Color.*`, `*diff*`, `*albedo*`) becomes
godot/assets/textures/surface_kit/<class>/detail.jpg (grey) —
    d = 1 + g · (L / mean(L) − 1),  stored as linear d / 2 in sRGB,
where g makes the standard deviation of d equal the class's `contrast` in
resources/vn/surface_kit.json (draft 2, 2026-12-18: one `strength` multiplier
left plaster swinging ±1.8% and gravel ±42%; the post stack ate the first) — and the OpenGL normal map
(`*_NormalGL.*`, `*nor_gl*`) becomes normal.jpg. Both at --size (default 1024).
The credit line goes into the kit's CREDITS.md. Needs Pillow.

    python3 godot/tools/surface_kit_prep.py --macro    # (draft 3) the macro mottle, needs numpy

Only CC0 / public-domain / royalty-free sources the user has cleared: this is a
download step, never a generation step (CLAUDE.md, "The user generates").
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, ".."))
KIT_JSON = os.path.join(GODOT, "resources", "vn", "surface_kit.json")
KIT_DIR = os.path.join(GODOT, "assets", "textures", "surface_kit")

COLOR_KEYS = ("_color", "color.", "diff", "albedo", "basecolor", "base_color")
NORMAL_KEYS = ("normalgl", "nor_gl", "normal_gl", "normal.")


def _pick(src, keys, avoid=()):
    if os.path.isfile(src):
        return src
    best = None
    for p in sorted(glob.glob(os.path.join(src, "**", "*"), recursive=True)):
        low = os.path.basename(p).lower()
        if not low.endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff")):
            continue
        if any(a in low for a in avoid):
            continue
        if any(k in low for k in keys):
            best = best or p
    return best


def _srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def make_macro(size=512, seed=1966):
    """(draft 3) THE MACRO LAYER: a tileable low-frequency mottle, written to
    surface_kit/_macro/detail.jpg — the same encoding as a class's detail (d
    around 1.0, linear d / 2 in sRGB), its spread the json's macro `contrast`.
    Noise shaped in the frequency domain (power ~ 1/f^3 above a 2-cycle floor,
    so it tiles exactly and carries no fine grain): stains, wear, sun-fade at
    metres across. Authored by this code, no picture behind it. Needs numpy."""
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        print("the macro layer needs numpy and Pillow: pip install --user numpy pillow")
        return 2
    kit = json.load(open(KIT_JSON, encoding="utf-8"))
    contrast = float(kit.get("macro", {}).get("contrast", 0.12))
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None] * size
    fx = np.fft.fftfreq(size)[None, :] * size
    f = np.sqrt(fx * fx + fy * fy)
    amp = np.where(f < 1.0, 0.0, 1.0 / np.maximum(f, 2.0) ** 1.5)
    amp[f > size / 8] = 0.0                      # no grain: the class pictures carry it
    spec = amp * np.exp(2j * np.pi * rng.random((size, size)))
    n = np.real(np.fft.ifft2(spec))
    n = (n - n.mean()) / max(n.std(), 1e-9)
    d = np.clip(1.0 + contrast * n, 0.0, 2.0) * 0.5
    srgb = np.where(d <= 0.0031308, d * 12.92, 1.055 * np.power(d, 1 / 2.4) - 0.055)
    out_dir = os.path.join(KIT_DIR, "_macro")
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(np.clip(srgb * 255.0 + 0.5, 0, 255).astype("uint8"), "L").convert("RGB").save(
        os.path.join(out_dir, "detail.jpg"), quality=90)
    print("✓ _macro: detail.jpg %dx%d, contrast %.2f (seed %d)" % (size, size, contrast, seed))
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--macro":
        return make_macro()
    ap = argparse.ArgumentParser()
    ap.add_argument("cls")
    ap.add_argument("src")
    ap.add_argument("--credit", default="")
    ap.add_argument("--size", type=int, default=1024)
    a = ap.parse_args()
    try:
        from PIL import Image
    except ImportError:
        print("needs Pillow: pip install --user pillow")
        return 2
    kit = json.load(open(KIT_JSON, encoding="utf-8"))
    spec = kit.get("classes", {}).get(a.cls)
    if spec is None:
        print("no class %r in %s (classes: %s)" % (a.cls, KIT_JSON, ", ".join(kit.get("classes", {}))))
        return 2
    contrast = float(spec.get("contrast", 0.12))
    out_dir = os.path.join(KIT_DIR, a.cls)
    os.makedirs(out_dir, exist_ok=True)
    color = _pick(a.src, COLOR_KEYS, avoid=("normal", "rough", "displace", "_ao", "ambientocclusion", "height", "metalness", "opacity"))
    if not color:
        print("no colour map in %s" % a.src)
        return 2
    img = Image.open(color).convert("RGB").resize((a.size, a.size), Image.LANCZOS)
    lut = [_srgb_to_lin(i / 255.0) for i in range(256)]
    px = img.load()
    w, h = img.size
    lum = [0.0] * (w * h)
    tot = 0.0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            l = 0.2126 * lut[r] + 0.7152 * lut[g] + 0.0722 * lut[b]
            lum[y * w + x] = l
            tot += l
    mean = max(tot / (w * h), 1e-4)
    var = sum((l / mean - 1.0) ** 2 for l in lum) / (w * h)
    gain = contrast / max(var ** 0.5, 1e-4)
    out = Image.new("L", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            # clamped short of black / white: a speck at 0 or 2 reads as dirt
            d = max(0.25, min(1.9, 1.0 + gain * (lum[y * w + x] / mean - 1.0)))
            op[x, y] = int(round(_lin_to_srgb(d * 0.5) * 255))
    # grey, as RGB JPEG (an L8 texture would skip the sRGB decode on some drivers): the grain survives q90 and the kit stays a few MB
    for stale in ("detail.png", "detail.webp", "detail.jpeg"):
        if os.path.exists(os.path.join(out_dir, stale)):
            os.remove(os.path.join(out_dir, stale))
    out.convert("RGB").save(os.path.join(out_dir, "detail.jpg"), quality=90)
    made = ["detail.jpg"]
    normal = None if os.path.isfile(a.src) else _pick(a.src, NORMAL_KEYS, avoid=("normaldx", "nor_dx", "normal_dx"))
    if normal:
        Image.open(normal).convert("RGB").resize((a.size, a.size), Image.LANCZOS).save(
            os.path.join(out_dir, "normal.jpg"), quality=82)
        made.append("normal.jpg")
    if a.credit:
        cred = os.path.join(KIT_DIR, "CREDITS.md")
        lines = open(cred, encoding="utf-8").read().splitlines() if os.path.exists(cred) else [
            "# Surface kit credits", "", "Every picture here is CC0 / public domain unless a line says otherwise.", ""]
        lines = [ln for ln in lines if not ln.startswith("- `%s`" % a.cls)]
        lines.append("- `%s`: %s" % (a.cls, a.credit))
        open(cred, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("✓ %s: %s from %s (contrast %.2f = raw %.3f × %.2f, mean L %.3f)" % (
        a.cls, ", ".join(made), os.path.basename(color), contrast, var ** 0.5, gain, mean))
    return 0


if __name__ == "__main__":
    sys.exit(main())
