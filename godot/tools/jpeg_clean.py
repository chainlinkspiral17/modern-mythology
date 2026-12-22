#!/usr/bin/env python3
"""jpeg_clean.py — JPEGs Godot can read (2026-12-22).

The user, of Graciela and Sam on the Steam Machine: "Still white". Every JPEG
the Machine's Blender writes carries an ICC colour profile (an APP2
"ICC_PROFILE" segment, 480 bytes, lcms, sRGB-like), and Godot 4.6 refuses to
decode those files: Image.load_jpg_from_buffer returns ERR_PARSE_ERROR,
the texture import fails (`valid=false` in the .import), and a model whose
maps are such JPEGs imports with NO colour map — it plays white. Measured on
alberto's colour map as the Machine re-cut it: refused with the profile,
read whole without it (the picture data, the scan, is byte-for-byte the same).
All 69 music sleeves the Machine made were refused the same way.

Dropping the profile segment changes no pixel (the scan is untouched), so
this is lossless. Used by:
  - slim_model.py — every re-cut GLB is cleaned as it is written;
  - meshy_pipeline.py — `maps` (run by tools/play.sh before each game) cleans
    every installed model GLB and every JPEG under godot/assets, and the
    picture installer cleans what it writes.

    python3 godot/tools/jpeg_clean.py [paths …]     # default: godot/assets
"""
import json
import os
import struct
import sys
from pathlib import Path

ICC_TAG = b"ICC_PROFILE\x00"


def strip_icc(data):
    """`data` (JPEG bytes) without its APP2 ICC_PROFILE segment(s); the same
    object when it has none or is not a JPEG."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return data
    out = bytearray(data[:2])
    i = 2
    changed = False
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF:
            return data                        # not a marker where one must be: leave it
        m = data[i + 1]
        if m == 0xFF:                          # fill byte
            out.append(0xFF)
            i += 1
            continue
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            out += data[i:i + 2]
            i += 2
            continue
        if m in (0xDA, 0xD9):                  # start of scan / end: the rest is picture data
            out += data[i:]
            break
        ln = struct.unpack_from(">H", data, i + 2)[0]
        seg = data[i:i + 2 + ln]
        if m == 0xE2 and seg[4:4 + len(ICC_TAG)] == ICC_TAG:
            changed = True
        else:
            out += seg
        i += 2 + ln
    else:
        return data
    return bytes(out) if changed else data


def has_icc(data):
    return strip_icc(data) is not data


def clean_jpeg_file(path):
    """Strip the profile from one JPEG file in place. True when it changed."""
    path = Path(path)
    try:
        data = path.read_bytes()
    except OSError:
        return False
    new = strip_icc(data)
    if new is data:
        return False
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(new)
    os.replace(tmp, path)
    retry_import(path)
    return True


def retry_import(path):
    """Godot marks a picture it failed to import `valid=false` in its .import
    and never tries it again, even after the file changes (measured: a cleaned
    sleeve stayed unimported through two --import passes until the line went).
    Drop the line so the next import tries again. True when it was there."""
    imp = Path(str(path) + ".import")
    try:
        txt = imp.read_text(errors="replace")
    except OSError:
        return False
    if "\nvalid=false\n" not in "\n" + txt:
        return False
    imp.write_text("\n".join(ln for ln in txt.split("\n") if ln.strip() != "valid=false"))
    return True


def _pad(b, fill):
    return b + fill * ((4 - len(b) % 4) % 4)


def clean_glb(path):
    """Strip the profile from every JPEG a GLB carries, rewriting the binary
    chunk (each buffer view laid back in order, 4-byte aligned; accessors
    point into views, so they need no change). Returns how many pictures
    changed (0: the file is left as it was)."""
    path = Path(path)
    try:
        b = path.read_bytes()
        if b[:4] != b"glTF":
            return 0
        jl = struct.unpack_from("<I", b, 12)[0]
        j = json.loads(b[20:20 + jl])
        off = 20 + jl
        if off + 8 > len(b):
            return 0
        bl, btype = struct.unpack_from("<II", b, off)
        if btype != 0x004E4942:                # "BIN\0"
            return 0
        binc = b[off + 8:off + 8 + bl]
    except (OSError, ValueError, struct.error):
        return 0
    views = j.get("bufferViews", [])
    if any(int(v.get("buffer", 0)) != 0 for v in views):
        return 0                               # an external buffer: not ours to repack
    new_data = {}
    for im in j.get("images", []):
        bv = im.get("bufferView")
        if not isinstance(bv, int) or bv >= len(views) or "jp" not in (im.get("mimeType") or ""):
            continue
        v = views[bv]
        o = int(v.get("byteOffset", 0))
        data = binc[o:o + int(v["byteLength"])]
        new = strip_icc(data)
        if new is not data:
            new_data[bv] = new
    if not new_data:
        return 0
    out = bytearray()
    for k, v in enumerate(views):
        o = int(v.get("byteOffset", 0))
        data = new_data.get(k, binc[o:o + int(v["byteLength"])])
        while len(out) % 4:
            out.append(0)
        v["byteOffset"] = len(out)
        v["byteLength"] = len(data)
        out += data
    j["buffers"][0]["byteLength"] = len(out)
    js = _pad(json.dumps(j, separators=(",", ":")).encode("utf-8"), b" ")
    bn = _pad(bytes(out), b"\x00")
    total = 12 + 8 + len(js) + 8 + len(bn)
    blob = (struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js
            + struct.pack("<II", len(bn), 0x004E4942) + bn)
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(blob)
    os.replace(tmp, path)
    return len(new_data)


def clean_tree(root):
    """Every .jpg / .jpeg under `root` (not _full/ originals) cleaned in place.
    Returns the paths that changed."""
    changed = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ("_full", ".godot", ".import")]
        for f in fn:
            if f.lower().endswith((".jpg", ".jpeg")):
                p = os.path.join(dp, f)
                try:
                    with open(p, "rb") as fh:
                        head = fh.read(65536)
                except OSError:
                    continue
                if ICC_TAG in head:
                    if clean_jpeg_file(p):
                        changed.append(p)
                elif retry_import(p):
                    # already clean (a git pull brought the cleaned file) but
                    # Godot gave up on it while it had the profile: try again
                    changed.append(p)
    return changed


def main(argv):
    roots = argv or [str(Path(__file__).resolve().parent.parent / "assets")]
    n_pic = n_glb = 0
    for r in roots:
        p = Path(r)
        if p.is_file() and p.suffix.lower() == ".glb":
            n = clean_glb(p)
            n_glb += 1 if n else 0
            print(f"{p}: {n} picture(s) cleaned" if n else f"{p}: clean")
        elif p.is_file():
            if clean_jpeg_file(p):
                n_pic += 1
                print(f"{p}: profile removed")
        else:
            for c in clean_tree(p):
                n_pic += 1
                print(f"{c}: fixed (colour profile removed, or a failed import set to retry)")
            for g in sorted(p.rglob("*.glb")):
                if "_full" in g.parts or "locales" in g.parts:
                    continue
                n = clean_glb(g)
                if n:
                    n_glb += 1
                    print(f"{g}: {n} picture(s) cleaned")
    print(f"jpeg_clean · {n_pic} picture file(s) and {n_glb} model(s) had a colour profile Godot cannot read — removed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
