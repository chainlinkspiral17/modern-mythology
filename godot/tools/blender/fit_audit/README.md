# Fit audit (2026-12-20/21)

Three checks that build a locale in Blender (bpy as a module) and print what does not fit.
Run them from anywhere, with the blender tools folder and one or more locale names:

    python3 -I overhang.py   godot/tools/blender <locale> [...]   # OVER: a small prop sticking off the surface it rests on; LAP: two props cutting into each other
    python3 -I figcheck.py   godot/tools/blender <locale> [...]   # FIGX: a person's part in furniture; FIGF: two people in each other; SOFT: a blanket, pillow or clothes sunk into something hard
    python3 -I curtaincheck.py godot/tools/blender <locale> [...] # CURT: curtain folds touching anything (sill, wall, headboard)

Set MM_PACK_ROOT to the POLY packs to check the pack props too.

Known noise: names with different "__tag" suffixes are scenes that never show together, but
figcheck's FIGF compares figures by prefix and still lists them (little_league's Game_Bat / Game_Field,
salty_tome's Vg / Vw / Vv); FEET (shoes over floors) misreads feet that stand flush on a slab and
is not to be trusted; SOFT rows marked FLOAT are mostly things hung on walls and pegs.
