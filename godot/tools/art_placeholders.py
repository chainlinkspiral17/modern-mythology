#!/usr/bin/env python3
"""art_placeholders.py — stand-in PICTURES for a machine that has none (2026-12-18).

The generated pictures (Hero Studio's `art` kind, 786 of them) live on the
Drive and on the Deck; a cloud session's checkout has none, so every frame
rendered there showed the box stand-ins. Two things followed:

  · passes were spent polishing stand-ins the pictures cover (the user:
    "Not sure why working on areas that are covered up by generated art is
    a priority"), and
  · nothing rendered there could show what a picture does to a frame — the
    Missing Link's laminated menu burnt to a white card, a box sasquatch
    standing on the painted one.

This writes a PLACEHOLDER for every roster picture that is not installed,
into godot/assets/art/hero/ (not in git): the picture's own shape, a tone
for its kind (a page is paper-white with lines of "type", a screen is lit,
a window is sky), its name across it, and PLACEHOLDER in the corner so it is
never mistaken for the picture. HeroArt then lays it exactly as it would
the real one: its stand-in hides, its light and its place in the frame are
there to be read.

It REFUSES to run where real pictures are (any file in the folder it did
not write itself): on the Deck a placeholder under a picture's name would
shadow the real one and could be saved to the Drive in its place.

    python3 godot/tools/art_placeholders.py            # write what is missing
    python3 godot/tools/art_placeholders.py --remove   # take them all away
    python3 godot/tools/art_placeholders.py --list     # what is there
Needs Pillow.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.abspath(os.path.join(HERE, ".."))
ART = os.path.join(GODOT, "assets", "art", "hero")
ROSTER = os.path.join(HERE, "meshy_roster.json")
LEDGER = os.path.join(ART, ".placeholders.json")
KEEP = {"README.md", ".placeholders.json", ".gitkeep"}

# ground, ink — per kind (sRGB 0..255)
TONES = {
    "PICTURE": ((232, 226, 204), (48, 46, 50)),      # a page, a print
    "SIGN": ((226, 214, 176), (60, 30, 24)),         # enamel, paint
    "PAINTED": ((150, 128, 104), (40, 34, 30)),      # a mural, a door
    "SCREEN": ((150, 190, 205), (16, 22, 30)),       # lit glass
    "WINDOW": ((142, 156, 170), (60, 70, 80)),       # an overcast sky and a treeline
    "BACKLOT": ((120, 132, 128), (52, 60, 58)),      # far scenery
}


def ledger():
    try:
        return set(json.load(open(LEDGER, encoding="utf-8")))
    except (OSError, ValueError):
        return set()


def strangers(mine):
    return sorted(f for f in os.listdir(ART)
                  if f not in KEEP and f not in mine and not f.endswith(".import"))


def main():
    os.makedirs(ART, exist_ok=True)
    mine = ledger()
    if "--list" in sys.argv:
        print("art_placeholders · %d placeholder(s) here · %d other file(s)" % (len(mine), len(strangers(mine))))
        return 0
    if "--remove" in sys.argv:
        n = 0
        for f in sorted(mine):
            for p in (os.path.join(ART, f), os.path.join(ART, f + ".import")):
                if os.path.exists(p):
                    os.remove(p)
                    n += 1
        if os.path.exists(LEDGER):
            os.remove(LEDGER)
        print("art_placeholders · %d file(s) removed" % n)
        return 0
    real = strangers(mine)
    if real:
        print("art_placeholders · REFUSED: %d picture(s) here are not placeholders (%s …). "
              "This is a machine with the real art; nothing was written." % (len(real), real[0]))
        return 1
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("art_placeholders · needs Pillow (pip install pillow)")
        return 1

    def font(sz):
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
            if os.path.exists(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    roster = json.load(open(ROSTER, encoding="utf-8"))
    made = 0
    for e in roster.get("entries", []):
        if e.get("kind") != "art" or not e.get("file"):
            continue
        fname = os.path.basename(str(e["file"]))
        stem = os.path.splitext(fname)[0]
        if any(os.path.exists(os.path.join(ART, stem + x)) for x in (".png", ".jpg", ".jpeg", ".webp")):
            continue
        rows = [r for r in (e.get("apply") or []) if isinstance(r, dict) and r.get("size")]
        w_m, h_m = (rows[0]["size"] if rows else (1.0, 1.0))
        aspect = max(0.2, min(5.0, float(w_m) / max(float(h_m), 0.01)))
        long_side = 512
        w = long_side if aspect >= 1.0 else max(64, int(long_side * aspect))
        h = long_side if aspect < 1.0 else max(64, int(long_side / aspect))
        ground, ink = TONES.get(str(e.get("art_cat", "")), TONES["PICTURE"])
        im = Image.new("RGB", (w, h), ground)
        d = ImageDraw.Draw(im)
        cat = str(e.get("art_cat", ""))
        if cat in ("PICTURE", "SIGN"):
            # lines of "type": what a page or a sign's lettering does to a frame
            y, step = int(h * 0.30), max(10, int(h * 0.085))
            while y < h * 0.90:
                d.rectangle((int(w * 0.10), y, int(w * (0.55 + 0.35 * ((y // step) % 3) / 2.0)), y + max(3, step // 3)), fill=ink)
                y += step
        elif cat == "WINDOW":
            d.rectangle((0, int(h * 0.62), w, h), fill=(62, 78, 66))
        d.rectangle((0, 0, w - 1, h - 1), outline=ink, width=max(2, w // 160))
        name = str(e.get("name", stem))[:60]
        fs = max(12, min(w // 14, h // 8))
        d.text((int(w * 0.06), int(h * 0.06)), name, font=font(fs), fill=ink)
        d.text((int(w * 0.06), h - fs - int(h * 0.04)), "PLACEHOLDER", font=font(max(10, fs * 2 // 3)), fill=(190, 40, 40))
        out = stem + ".png"
        im.save(os.path.join(ART, out))
        mine.add(out)
        made += 1
    with open(LEDGER, "w", encoding="utf-8") as f:
        f.write(json.dumps(sorted(mine), indent=1) + "\n")
    print("art_placeholders · %d written · %d placeholder(s) here in all" % (made, len(mine)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
