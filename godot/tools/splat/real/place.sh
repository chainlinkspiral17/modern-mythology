#!/bin/bash
# place.sh gallatin|morning WORKDIR STREETDIR: a place of its own from the bare model to NAME.real.bin (draft 1, 2026-12-30). STREETDIR is dress.sh's folder: its
# paint sheets (real_*.png, surf.png, slope.png) serve every place. gallatin: Gallatin Avenue and the water tower; morning: Meadowlark Circle half an hour later.
# A sun that is up is baked by itself, with what it throws back: PLACE's plan or build says where it stands (SUN), and the shader lays it on (real_light.gdshaderinc).
set -e
H=$(cd "$(dirname "$0")" && pwd); N=$1; S=$(cd "$3" && pwd); mkdir -p "$2/look"; cd "$2"; export PLACE_DIR=$PWD PYTHONPATH=$H/$N:$H
for f in surf slope panes band tones; do [ -e real_$f.png ] || ln -s "$S/real_$f.png" real_$f.png; done; for f in surf.png slope.png; do [ -e $f ] || ln -s "$S/$f" $f; done
if [ "$N" = gallatin ]; then
	export SUN=.497,.095,.862; OUT=gallatin; DEEP="8 6 10 10"
	python3 "$H/$N/sky_gal.py"; python3 "$H/$N/skyfit_gal.py"; python3 "$H/$N/letters.py"; python3 "$H/$N/build.py"; python3 "$H/$N/grow.py"; COVER="$H/$N/cover.py"
else
	export SUN=.46,.125,.875; OUT=meadowlark_morning; DEEP="8 14 12 10"
	cp -n "$S/leaf.npz" "$S/wood.npz" .; cp -n "$S/../gallatin/gallatin.sky.png" sky.png || true; python3 "$H/$N/build.py"; COVER="$H/cover.py"; cp -n sky.png $OUT.sky.png || true
fi
export SUNLIGHT=1,.62,.30; set -- $DEEP
python3 "$COVER" & (python3 "$H/bake.py" sun $1 2; python3 "$H/bake.py" lamp $2 2) & (python3 "$H/bake.py" sky $3 2; python3 "$H/bake.py" bounce $4 2) & wait
python3 "$H/pack.py" $OUT.real.bin       # then $OUT.real.bin, .sky.png and .tones.png (where there is one) go to assets/3d/splats, never into the repository
