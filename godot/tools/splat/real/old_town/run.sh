#!/bin/bash
# run.sh st_jude|armory_park WORKDIR [build|light|pack] : a place of the old town from its set to assets/3d/splats/v5_LOT.real.bin
set -e; H=$(cd "$(dirname "$0")" && pwd); export LOT=$1 PLACE_DIR=$H PYTHONPATH=$H:$H/..:$PYTHONPATH; mkdir -p $2/look; cd $2; say() { echo "$(date +%T) $*"; }; W=${3:-all}; O=$H/../../../../assets/3d/splats
eval $(python3 -c "import build as B; print('export SUN=%s SUNLIGHT=%s'%(','.join(map(str,B.SUN['way'])),','.join(map(str,B.SUN['light']))))")
if [ $W = all -o $W = build ]; then say build; python3 $H/build.py; python3 $H/grow.py; python3 $H/sky.py; fi
if [ $W = all -o $W = light ]; then say light; python3 $H/cover.py & python3 $H/../bake.py sun 6 2 > bk_sun.log 2>&1 & python3 $H/../bake.py lamp 2 2 > bk_lamp.log 2>&1 & wait; python3 $H/../bake.py sky 10 4 > bk_sky.log 2>&1; python3 $H/../bake.py bounce 8 4 > bk_bounce.log 2>&1; fi
if [ $W = all -o $W = pack ]; then say pack; cp -f sky.png v5_$1.sky.png; python3 $H/../pack.py v5_$1.real.bin > pk.log 2>&1; cp v5_$1.real.bin v5_$1.sky.png $O/; fi; say done
