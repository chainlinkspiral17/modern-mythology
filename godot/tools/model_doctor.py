#!/usr/bin/env python3
"""model_doctor.py — why a character model plays WHITE (2026-12-21).

The user, on the Steam Machine: "character models without texture" — Graciela
and Sam stood in their portraits as white clay. A model reaches the game in
three steps, and any one of them can drop its pictures:

  1. the GLB carries its maps (images + a material that names them);
  2. Godot's import EXTRACTS each map beside it (<stem>_<image name>.jpg)
     and imports it (<map>.import -> .godot/imported/<map>-<hash>.ctex);
  3. the GLB itself is imported (.godot/imported/<stem>.glb-<hash>.scn),
     AFTER its newest version on disk.

This reads all three for each installed character model (heroes and demons,
or the slugs given) and names the first step that fails. It changes nothing.

    python3 godot/tools/model_doctor.py                  # every character
    python3 godot/tools/model_doctor.py sam_miller graciela_ramos
"""
import json
import os
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent          # godot/
DIRS = [REPO / "assets" / "3d" / "characters" / "heroes", REPO / "assets" / "3d" / "characters" / "demons"]
IMPORTED = REPO / ".godot" / "imported"


def glb_json(p):
    try:
        with open(p, "rb") as f:
            head = f.read(20)
            if head[:4] != b"glTF":
                return None
            ln = struct.unpack_from("<I", head, 12)[0]
            return json.loads(f.read(ln))
    except (OSError, ValueError, struct.error):
        return None


def embedded_pictures(glb):
    """{map file name: the GLB's own bytes for it} — what Godot writes when it
    extracts the map (<stem>_<image name or index>.jpg / .png)."""
    out = {}
    try:
        b = Path(glb).read_bytes()
        jl = struct.unpack_from("<I", b, 12)[0]
        j = json.loads(b[20:20 + jl])
        off = 20 + jl
        bl = struct.unpack_from("<I", b, off)[0]
        binc = b[off + 8:off + 8 + bl]
    except (OSError, ValueError, struct.error):
        return out
    views = j.get("bufferViews", [])
    for i, im in enumerate(j.get("images", [])):
        bv = im.get("bufferView")
        if not isinstance(bv, int) or bv >= len(views):
            continue
        ext = "png" if "png" in (im.get("mimeType") or "") else "jpg"
        v = views[bv]
        o = int(v.get("byteOffset", 0))
        out["%s_%s.%s" % (Path(glb).stem, im.get("name") or str(i), ext)] = binc[o:o + int(v["byteLength"])]
    return out


def imported_of(path):
    """The newest file in .godot/imported made from `path` (name-hash.*)."""
    if not IMPORTED.is_dir():
        return None
    best = None
    pre = path.name + "-"
    for f in IMPORTED.iterdir():
        if f.name.startswith(pre) and not f.name.endswith(".md5"):
            if best is None or f.stat().st_mtime > best.stat().st_mtime:
                best = f
    return best


def check(glb):
    j = glb_json(glb)
    rows = []
    if j is None:
        return ["NOT A GLB (or unreadable)"], {}
    images = j.get("images", [])
    textures = j.get("textures", [])
    mats = j.get("materials", [])
    base_refs = 0
    for m in mats:
        if "baseColorTexture" in m.get("pbrMetallicRoughness", {}):
            base_refs += 1
    info = {"images": len(images), "materials": len(mats), "with_colour_map": base_refs,
            "size_mb": round(glb.stat().st_size / 1e6, 1)}
    if not images or base_refs == 0:
        rows.append("1 GLB HAS NO COLOUR MAP (%d image(s), %d material(s) name one) — the file itself is white; "
                    "re-cut it from its _full/ original: python3 godot/tools/meshy_pipeline.py slim --force %s"
                    % (len(images), base_refs, glb.stem))
        return rows, info
    missing, unimported, broken, stale = [], [], [], []
    own = embedded_pictures(glb)
    # (2026-12-22) a JPEG with an ICC profile: Godot 4.6 cannot decode it, and
    # a colour map it cannot decode is no colour map — the model plays white
    icc_in = sorted(n for n, d in own.items() if b"ICC_PROFILE\x00" in d[:65536])
    if icc_in:
        rows.append("1 PICTURES IN THE GLB GODOT CANNOT READ: %s carry a colour profile (Blender writes one) — the "
                    "model imports WHITE. Fix: python3 godot/tools/meshy_pipeline.py maps  (then bash godot/tools/play.sh)"
                    % ", ".join(icc_in))
    for i, im in enumerate(images):
        ext = "png" if "png" in (im.get("mimeType") or "") else "jpg"
        name = im.get("name") or str(i)
        mp = glb.parent / f"{glb.stem}_{name}.{ext}"
        if not mp.exists():
            missing.append(mp.name)
            continue
        try:
            data = mp.read_bytes()
        except OSError:
            data = b""
        ok_pic = (ext == "jpg" and data[:2] == b"\xff\xd8" and data.rstrip(b"\x00")[-2:] == b"\xff\xd9") \
            or (ext == "png" and data[:8] == b"\x89PNG\r\n\x1a\n")
        if ok_pic and ext == "jpg" and b"ICC_PROFILE\x00" in data[:65536]:
            broken.append("%s (a colour profile Godot cannot read)" % mp.name)
        if not ok_pic:
            broken.append("%s (%d bytes)" % (mp.name, len(data)))
        elif mp.name in own and own[mp.name] != data:
            stale.append(mp.name)
        imp = mp.with_name(mp.name + ".import")
        ctex = imported_of(mp)
        if not imp.exists() or ctex is None:
            unimported.append(mp.name)
    gi = glb.with_name(glb.name + ".import")
    scn = imported_of(glb)
    if not gi.exists() or scn is None:
        rows.append("3 THE GLB IS NOT IMPORTED — open the project in the Godot editor, or: bash godot/tools/reimport_models.sh")
    elif scn.stat().st_mtime < glb.stat().st_mtime:
        rows.append("3 THE IMPORT IS OLDER THAN THE GLB — the game plays the previous model: bash godot/tools/reimport_models.sh")
    if missing:
        rows.append("2 MAPS NOT EXTRACTED: %s — Godot has not unpacked this GLB's pictures (re-import)" % ", ".join(missing))
    if stale:
        rows.append("2 MAPS ARE NOT THIS MODEL'S OWN PICTURES: %s — Godot extracted them from an older version "
                    "of the model and never replaced them, so the game paints old pictures on it (white, grey or "
                    "scrambled). Fix: python3 godot/tools/meshy_pipeline.py maps  (then bash godot/tools/play.sh)"
                    % ", ".join(stale))
    if broken:
        rows.append("2 MAP FILES BROKEN: %s — a cut-off download or copy; delete them and re-import "
                    "(Godot unpacks them again from the GLB)" % ", ".join(broken))
    if unimported:
        rows.append("2 MAPS NOT IMPORTED: %s — the picture files are there but Godot has no import of them" % ", ".join(unimported))
    # an extracted map's .import written before Godot extracted it
    for mp in glb.parent.glob(glb.stem + "_*.jpg.import"):
        txt = mp.read_text(errors="replace")
        if "[remap]" in txt and "path=" not in txt and "dest_files" not in txt and imported_of(mp.with_suffix("")) is None:
            rows.append("2 %s was written before Godot imported the map (no import record)" % mp.name)
    return rows, info


def main():
    want = set(a for a in sys.argv[1:] if not a.startswith("-"))
    n = bad = 0
    for d in DIRS:
        if not d.is_dir():
            continue
        for glb in sorted(d.glob("*.glb")):
            if want and glb.stem not in want:
                continue
            n += 1
            rows, info = check(glb)
            tag = "OK  " if not rows else "FAIL"
            if rows:
                bad += 1
            print("%s %-28s %s" % (tag, glb.stem, " ".join("%s=%s" % kv for kv in info.items())))
            for r in rows:
                print("       " + r)
    if not IMPORTED.is_dir():
        print("(no godot/.godot/imported here — the project has never been opened on this machine)")
    print("model_doctor · %d model(s) · %d with a problem" % (n, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
