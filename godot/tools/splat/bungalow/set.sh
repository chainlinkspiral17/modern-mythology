#!/bin/bash
# set.sh bung|din|off|day SAMPLES: builds, lights (Cycles, by bpy), cleans and packs one of three rooms (Elicia's bungalow, D'Ambrosio's dining room, Dante's office) and lays it beside the game's others.
# SET_WORK (default ~/set_work) holds pictures and results, outside git; the scripts are laid there first, since they read each other from where they run.
#   day is din on a Sunday morning (brunch, chapter 5): din's pictures first.
#   din needs bung's pictures (tex/) too, off those and din's build.py; omats.py cuts off's materials once. 128 samples: about 20 minutes on four cores.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; export GODOT_DIR="$(cd "$H/../../.." && pwd)"; export SET_WORK="${SET_WORK:-$HOME/set_work}"
mkdir -p "$SET_WORK/bung/out" "$SET_WORK/din/out" "$SET_WORK/off/out"; cp "$H"/*.{py,json} "$SET_WORK/bung/"; cp "$H"/../dambrosios/*.{py,json} "$SET_WORK/din/"; cp "$H"/../dante_office/*.{py,json} "$SET_WORK/off/"
case "$1" in bung) N=v5_bungalow; L=. ;; din) N=v5_dambrosios; L=../bung ;; off) N=v5_dante_office; L=../bung ;; day) N=v5_dambrosios_day; L=../bung; (cd "$SET_WORK/din" && python3 day.py); (cd "$SET_WORK/day" && python3 build.py) ;; *) sed -n 2,4p "$0"; exit 1 ;; esac
cd "$SET_WORK/$1"
case "$1" in din|day) python3 $L/cyc.py around -12.1,1.55,3.3 64 > out/around.log 2>&1 ;; esac      # the room as its brass and glass mirror it
{ python3 $L/cyc.py bake "${2:-128}" && python3 "$([ "$1" = day ] && echo ../bung/den.py || echo den.py)" && { [ "$1" != day ] || python3 ../din/table_tops.py; } && python3 $L/comp.py out/new.set.bin; } > out/bake.log 2>&1
cp out/new.set.bin "$GODOT_DIR/assets/3d/splats/$N.set.bin"
