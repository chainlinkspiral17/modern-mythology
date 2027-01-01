#!/bin/bash
# run.sh LOT WORKDIR : a lot from its set to LOT_lot.real.bin
set -e; H=$(cd "$(dirname "$0")" && pwd); export LOT=$1 PLACE_DIR=$H PYTHONPATH=$H:$H/..:$PYTHONPATH SUN=-.42,.74,.52 SUNLIGHT=1,.93,.80; cd $2; say() { echo "$(date +%T) $*"; }
say build; python3 $H/build.py; python3 $H/grow.py; [ -e sky.png ] || python3 $H/sky_day.py; cp -f sky.png $1_lot.sky.png
say light; python3 $H/cover.py & python3 $H/../bake.py sun 6 2 > bk_sun.log 2>&1 & python3 $H/../bake.py lamp 1 1 > bk_lamp.log 2>&1 & wait; python3 $H/../bake.py sky 12 4 > bk_sky.log 2>&1; python3 $H/../bake.py bounce 10 4 > bk_bounce.log 2>&1
say pack; python3 $H/../pack.py $1_lot.real.bin > pk.log 2>&1; cp $1_lot.real.bin $1_lot.sky.png $H/../../../../assets/3d/splats/; cp -n real_surf.png real_slope.png real_panes.png real_band.png real_tones.png $H/../../../../assets/3d/splats/ || true; say done
