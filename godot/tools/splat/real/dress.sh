#!/bin/bash
# dress.sh WORKDIR: Meadowlark Circle from the bare model to street.real.bin (draft 1, 2026-12-28). Every step leaves its file in WORKDIR; run one alone the same way.
# Needs numpy, scipy, opencv, meshoptimizer and Blender's bpy as a Python module. The two bakes take about five minutes each on four cores; the rest a minute or two.
# Nothing it makes belongs in the repository: street.real.bin, street.sky.png, real_surf.png, real_slope.png, real_tones.png, real_band.png and real_panes.png go to assets/3d/splats/ (Drive carries them).
# Draft 2 targets: the place's name, its camera's way and its cars out of the code and into one file a place.
set -e
H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1/look"; cd "$1"
cp -n "$H/meadowlark_move.json" move.json || true
python3 "$H/sky_light.py"; python3 "$H/sky.py"; python3 "$H/skyfit.py"                                                          # his skies side by side as he has them; treetops out, bare places filled from his own cloud
python3 "$H/tex.py"; cp surf.png real_surf.png; cp slope.png real_slope.png; python3 "$H/band.py"    # brick, slate, wood, concrete, asphalt, and his tones for each; the water tower's band
python3 "$H/panes.py"                                                                                # his lit rooms, for behind the glass (needs panes_old.png)
python3 "$H/leaf.py"; python3 "$H/build.py"                                                          # what everything is made of; leaves on their branches
python3 "$H/check_plan.py"; python3 "$H/plan_draw.py" plan.png                                       # every house by the one plan (plan.py), or the build stops here; the street from above, to look at
python3 "$H/bake.py" sky 22 2 & python3 "$H/bake.py" lamp 22 2 & wait                                # the light, once
python3 "$H/cover.py"; python3 "$H/check_way.py"; python3 "$H/pack.py"                              # what is buried; does the way hold; lighter shapes for farther off, and the file
