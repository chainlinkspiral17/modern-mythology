#!/usr/bin/env python3
"""art_drawn.py — pictures DRAWN from data, not generated (2026-12-21).

The user, of Diego's periodic table: "table of elements needs the elements,
not just the table." An image generator lays out the colour blocks and
drops the letters; a chart whose whole point is its text is drawn here from
the data instead, exactly, and lands in godot/assets/art/drawn/<slug>.jpg
(tracked in git — small, and nobody generates it). HeroArt reads drawn/
before hero/, so the drawn picture wins over a generated one.

    python3 godot/tools/art_drawn.py            # every drawn picture
    python3 godot/tools/art_drawn.py periodic_table_diego

Needs Pillow and a TrueType sans (DejaVu Sans, or the game's Inter).
Never an image generator: the user generates; this only draws charts from data.
"""
import math
import os
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = REPO / "assets" / "art" / "drawn"

SYMBOLS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr "
           "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu "
           "Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr "
           "Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og").split()
NAMES = ("Hydrogen Helium Lithium Beryllium Boron Carbon Nitrogen Oxygen Fluorine Neon Sodium Magnesium Aluminum "
         "Silicon Phosphorus Sulfur Chlorine Argon Potassium Calcium Scandium Titanium Vanadium Chromium Manganese "
         "Iron Cobalt Nickel Copper Zinc Gallium Germanium Arsenic Selenium Bromine Krypton Rubidium Strontium "
         "Yttrium Zirconium Niobium Molybdenum Technetium Ruthenium Rhodium Palladium Silver Cadmium Indium Tin "
         "Antimony Tellurium Iodine Xenon Cesium Barium Lanthanum Cerium Praseodymium Neodymium Promethium Samarium "
         "Europium Gadolinium Terbium Dysprosium Holmium Erbium Thulium Ytterbium Lutetium Hafnium Tantalum Tungsten "
         "Rhenium Osmium Iridium Platinum Gold Mercury Thallium Lead Bismuth Polonium Astatine Radon Francium Radium "
         "Actinium Thorium Protactinium Uranium Neptunium Plutonium Americium Curium Berkelium Californium "
         "Einsteinium Fermium Mendelevium Nobelium Lawrencium Rutherfordium Dubnium Seaborgium Bohrium Hassium "
         "Meitnerium Darmstadtium Roentgenium Copernicium Nihonium Flerovium Moscovium Livermorium Tennessine "
         "Oganesson").split()
assert len(SYMBOLS) == 118 and len(NAMES) == 118

FAMILY_COL = {                       # muted school-chart colours
    "alkali": (229, 160, 120), "alkaline": (238, 201, 128), "transition": (150, 182, 214),
    "post": (160, 198, 158), "metalloid": (196, 190, 132), "nonmetal": (226, 222, 140),
    "halogen": (236, 176, 156), "noble": (190, 172, 214), "lanthanide": (150, 204, 196),
    "actinide": (214, 172, 196), "unknown": (204, 204, 200),
}
LEGEND = [("alkali", "Alkali metals"), ("alkaline", "Alkaline earth metals"), ("transition", "Transition metals"),
          ("post", "Post-transition metals"), ("metalloid", "Metalloids"), ("nonmetal", "Nonmetals"),
          ("halogen", "Halogens"), ("noble", "Noble gases"), ("lanthanide", "Lanthanides"), ("actinide", "Actinides")]


def family(z):
    if z in (1, 6, 7, 8, 15, 16, 34):
        return "nonmetal"
    if z in (9, 17, 35, 53, 85, 117):
        return "halogen"
    if z in (2, 10, 18, 36, 54, 86, 118):
        return "noble"
    if z in (3, 11, 19, 37, 55, 87):
        return "alkali"
    if z in (4, 12, 20, 38, 56, 88):
        return "alkaline"
    if z in (5, 14, 32, 33, 51, 52):
        return "metalloid"
    if z in (13, 31, 49, 50, 81, 82, 83, 84):
        return "post"
    if 57 <= z <= 71:
        return "lanthanide"
    if 89 <= z <= 103:
        return "actinide"
    if z in (113, 114, 115, 116):
        return "unknown"
    return "transition"


def position(z):
    """(row, col) on the chart: rows 0-6 the periods, 8-9 the f-block."""
    if 57 <= z <= 71:
        return 8, 3 + (z - 57)
    if 89 <= z <= 103:
        return 9, 3 + (z - 89)
    if z == 1:
        return 0, 0
    if z == 2:
        return 0, 17
    if 3 <= z <= 10:
        return 1, (z - 3) if z <= 4 else (z - 3) + 10
    if 11 <= z <= 18:
        return 2, (z - 11) if z <= 12 else (z - 11) + 10
    if 19 <= z <= 36:
        return 3, z - 19
    if 37 <= z <= 54:
        return 4, z - 37
    if 55 <= z <= 56:
        return 5, z - 55
    if 72 <= z <= 86:
        return 5, z - 72 + 3
    if 87 <= z <= 88:
        return 6, z - 87
    if 104 <= z <= 118:
        return 6, z - 104 + 3
    raise ValueError(z)


def font(size, bold=False):
    cands = (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]
             if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"])
    cands.append(str(REPO / "resources" / "fonts" / "Inter-Variable.ttf"))
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def fade(rgb, amount=0.22, warm=(244, 236, 214)):
    """sun-bleached: toward the paper's warm white"""
    return tuple(int(c + (w - c) * amount) for c, w in zip(rgb, warm))


def periodic_table(path, W=3000, H=2000):
    rnd = random.Random(1978)
    paper = (240, 233, 216)
    im = Image.new("RGB", (W, H), paper)
    d = ImageDraw.Draw(im)
    margin_x, top = 120, 250
    cols, cell_gap = 18, 8
    cw = (W - 2 * margin_x - 60) / cols
    ch = cw * 1.02
    x0 = margin_x + 60
    def cell_xy(r, c):
        y = top + r * (ch + cell_gap) + (30 if r >= 8 else 0)
        return x0 + c * (cw + cell_gap * 0) , y
    cw_in = cw - cell_gap
    # title
    tf = font(84, True)
    title = "PERIODIC TABLE OF THE ELEMENTS"
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 70), title, font=tf, fill=(52, 50, 58))
    # group numbers
    gf = font(30, True)
    for g in range(18):
        x, y = cell_xy(0 if g in (0, 17) else (1 if g >= 12 or g == 1 else 3), g)
        label = str(g + 1)
        lw = d.textlength(label, font=gf)
        d.text((x + (cw_in - lw) / 2, y - 42), label, font=gf, fill=(90, 86, 92))
    # period numbers
    pf = font(34, True)
    for r in range(7):
        x, y = cell_xy(r, 0)
        d.text((x - 52, y + ch / 2 - 20), str(r + 1), font=pf, fill=(90, 86, 92))
    nf, sf, zf = font(int(cw_in * 0.105)), font(int(cw_in * 0.40), True), font(int(cw_in * 0.15), True)
    for z in range(1, 119):
        r, c = position(z)
        x, y = cell_xy(r, c)
        col = fade(FAMILY_COL[family(z)], 0.18 + 0.10 * (c / 17.0))      # the window side fades more
        d.rectangle([x, y, x + cw_in, y + ch - cell_gap], fill=col, outline=(118, 112, 106), width=2)
        d.text((x + 10, y + 6), str(z), font=zf, fill=(60, 56, 60))
        sym = SYMBOLS[z - 1]
        swd = d.textlength(sym, font=sf)
        d.text((x + (cw_in - swd) / 2, y + ch * 0.24), sym, font=sf, fill=(38, 36, 42))
        nm = NAMES[z - 1]
        size = int(cw_in * 0.105)
        f2 = nf
        while d.textlength(nm, font=f2) > cw_in - 10 and size > 10:
            size -= 1
            f2 = font(size)
        nwd = d.textlength(nm, font=f2)
        d.text((x + (cw_in - nwd) / 2, y + ch * 0.74), nm, font=f2, fill=(52, 50, 56))
    # the f-block's places in the main table
    for r, label in ((5, "57–71"), (6, "89–103")):
        x, y = cell_xy(r, 2)
        fam = "lanthanide" if r == 5 else "actinide"
        d.rectangle([x, y, x + cw_in, y + ch - cell_gap], fill=fade(FAMILY_COL[fam], 0.3), outline=(118, 112, 106), width=2)
        lwd = d.textlength(label, font=zf)
        d.text((x + (cw_in - lwd) / 2, y + ch * 0.38), label, font=zf, fill=(60, 56, 60))
    # legend in the open space over the transition metals
    lx, ly = cell_xy(0, 2)
    lx += 20
    lf = font(30)
    for i, (fam, label) in enumerate(LEGEND):
        cx = lx + (i % 2) * 560
        cy = ly + 10 + (i // 2) * 58
        d.rectangle([cx, cy, cx + 44, cy + 40], fill=fade(FAMILY_COL[fam], 0.18), outline=(118, 112, 106), width=2)
        d.text((cx + 60, cy + 2), label, font=lf, fill=(60, 56, 60))
    # the key cell
    kx, ky = cell_xy(0, 12)
    kx -= 40
    kf = font(26)
    d.text((kx, ky + 10), "atomic number", font=kf, fill=(80, 76, 80))
    d.text((kx, ky + 50), "SYMBOL", font=font(34, True), fill=(60, 56, 60))
    d.text((kx, ky + 96), "name", font=kf, fill=(80, 76, 80))
    # five years on a bedroom wall: paper grain, a sun-faded side, a crease
    px = im.load()
    for _ in range(int(W * H * 0.02)):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r, g, b = px[x, y]
        k = rnd.randint(-10, 6)
        px[x, y] = (max(0, min(255, r + k)), max(0, min(255, g + k)), max(0, min(255, b + k)))
    veil = Image.new("RGB", (W, H), (250, 244, 226))
    mask = Image.linear_gradient("L").rotate(90, expand=True).resize((W, H))
    mask = mask.point(lambda v: int(v * 0.16))
    im = Image.composite(veil, im, mask)
    d = ImageDraw.Draw(im)
    # the crease across the top-right corner
    cx0, cy0, cx1, cy1 = W - 420, 0, W, 300
    d.line([(cx0, cy0), (cx1, cy1)], fill=(214, 206, 188), width=5)
    d.line([(cx0 + 4, cy0), (cx1, cy1 - 5)], fill=(252, 248, 236), width=3)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    # a thin border
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(206, 198, 180), width=6)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=90, optimize=True)
    return path


DRAWN = {"periodic_table_diego": periodic_table}


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or list(DRAWN)
    for slug in want:
        p = DRAWN[slug](OUT / f"{slug}.jpg")
        print("art_drawn · %s → %s (%d KB)" % (slug, p.relative_to(REPO.parent), p.stat().st_size // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
