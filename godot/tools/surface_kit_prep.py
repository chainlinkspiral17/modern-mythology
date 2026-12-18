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
`--variant N` (pass 763) writes detail_N / normal_N / wear_N, another picture
of the class that SurfaceKit hands to some rooms. Draft 3 adds wear.jpg: the same photograph low-passed (wrapping) into a
broad mottle at the class's `wear` contrast, which SurfaceKit lays again at
`wear_scale_x` times the tile size. The credit line goes into the kit's
CREDITS.md. Needs Pillow.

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


def _wear(lum, w, h, contrast, size=256):
    """The photograph's luminance ratio, low-passed with wrap-around (the source
    tiles, so the mottle must too), normalised to `contrast` and stored like
    the detail: linear d / 2 in sRGB grey. Needs numpy."""
    import numpy as np
    from PIL import Image
    ratio = np.asarray(lum, dtype=np.float64).reshape(h, w)
    ratio /= max(ratio.mean(), 1e-4)
    small = np.asarray(Image.fromarray(ratio.astype(np.float32), "F").resize((size, size), Image.BOX), dtype=np.float64)
    sigma = size / 16.0                              # wider than a tile course: no grid survives
    r = int(sigma * 3)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    blur = np.zeros_like(small)
    for i, kv in enumerate(k):                       # separable, wrapping
        blur += kv * np.roll(small, i - r, axis=1)
    small, blur = blur, np.zeros_like(blur)
    for i, kv in enumerate(k):
        blur += kv * np.roll(small, i - r, axis=0)
    rel = blur / blur.mean() - 1.0
    d = np.clip(1.0 + rel * (contrast / max(rel.std(), 1e-4)), 0.4, 1.6) * 0.5
    srgb = np.where(d <= 0.0031308, d * 12.92, 1.055 * np.power(d, 1 / 2.4) - 0.055)
    return Image.fromarray(np.round(srgb * 255).astype(np.uint8), "L")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cls")
    ap.add_argument("src")
    ap.add_argument("--credit", default="")
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--variant", type=int, default=1,
                    help="2.. writes detail_N / normal_N / wear_N: another picture of the class, chosen per room")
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
    for stale in (("detail.png", "detail.webp", "detail.jpeg") if a.variant <= 1 else ()):
        if os.path.exists(os.path.join(out_dir, stale)):
            os.remove(os.path.join(out_dir, stale))
    sfx = "" if a.variant <= 1 else "_%d" % a.variant
    out.convert("RGB").save(os.path.join(out_dir, "detail%s.jpg" % sfx), quality=90)
    made = ["detail%s.jpg" % sfx]
    # THE WEAR (draft 3): the same photograph low-passed into a broad mottle,
    # laid again at `wear_scale_x` times the tile size. The VN painter keeps
    # 0.3-1 m variation and drops 1-2 px grain; this is the part it keeps.
    wear_c = float(spec.get("wear", kit.get("wear", {}).get("contrast", 0.10)))
    if wear_c > 0.0:
        out_w = _wear(lum, w, h, wear_c)
        out_w.convert("RGB").save(os.path.join(out_dir, "wear%s.jpg" % sfx), quality=90)
        made.append("wear%s.jpg" % sfx)
    normal = None if os.path.isfile(a.src) else _pick(a.src, NORMAL_KEYS, avoid=("normaldx", "nor_dx", "normal_dx"))
    if normal:
        # half size: the relief under the painter is broad, and the kit stays small (pass 763)
        Image.open(normal).convert("RGB").resize((max(256, a.size // 2),) * 2, Image.LANCZOS).save(
            os.path.join(out_dir, "normal%s.jpg" % sfx), quality=82)
        made.append("normal%s.jpg" % sfx)
    if a.credit:
        cred = os.path.join(KIT_DIR, "CREDITS.md")
        lines = open(cred, encoding="utf-8").read().splitlines() if os.path.exists(cred) else [
            "# Surface kit credits", "", "Every picture here is CC0 / public domain unless a line says otherwise.", ""]
        tag = "- `%s`" % a.cls + ("" if a.variant <= 1 else " #%d" % a.variant) + ":"
        lines = [ln for ln in lines if not ln.startswith(tag)]
        lines.append("%s %s" % (tag, a.credit))
        lines = lines[:4] + sorted(ln for ln in lines[4:] if ln.strip())
        open(cred, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("✓ %s: %s from %s (contrast %.2f = raw %.3f × %.2f, mean L %.3f)" % (
        a.cls, ", ".join(made), os.path.basename(color), contrast, var ** 0.5, gain, mean))
    return 0


if __name__ == "__main__":
    sys.exit(main())
