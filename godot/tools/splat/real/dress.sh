#!/bin/bash
# dress.sh WORKDIR: Meadowlark Circle from the bare model to street.real.bin (draft 1, 2026-12-28). Every step leaves its file in WORKDIR; run one alone the same way.
# Needs numpy, scipy, opencv and Blender's bpy as a Python module. The two bakes take about five minutes each on four cores; the rest a minute or two.
# Nothing it makes belongs in the repository: street.real.bin, street.sky.png, real_surf.png, real_slope.png and real_panes.png go to assets/3d/splats/ (Drive carries them).
# Draft 2 targets: the place's name, its camera's way and its cars out of the code and into one file a place.
set -e
H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1/look"; cd "$1"
cp -n "$H/meadowlark_move.json" move.json || true
python3 "$H/sky.py"; python3 "$H/sky3.py"; python3 "$H/skyclean.py"; python3 "$H/skymend.py"      # his skies, houses and trees taken out, joined into one
python3 "$H/tex.py"; cp surf.png real_surf.png; cp slope.png real_slope.png                          # brick, slate, wood, concrete, asphalt
python3 "$H/panes.py"                                                                                # his lit rooms, for behind the glass (needs panes_old.png)
python3 "$H/build.py"; python3 "$H/leaf.py"                                                          # what everything is made of; leaves on their branches
python3 "$H/bake.py" sky 28 2 & python3 "$H/bake.py" lamp 28 2 & wait                                # the light, once
python3 "$H/cover.py"; python3 "$H/check_way.py"; python3 "$H/pack.py"
