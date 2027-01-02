#!/bin/bash
# run.sh WORKDIR [build|light|pack] : Elicia's yard and the river to assets/3d/splats/v5_bayou.real.bin
set -e; H=$(cd "$(dirname "$0")" && pwd); export PLACE_DIR=$H PYTHONPATH=$H:$H/..:$PYTHONPATH; mkdir -p $1/look; cd $1; say() { echo "$(date +%T) $*"; }; W=${2:-all}; O=$H/../../../../assets/3d/splats
eval $(python3 -c "import build as B; print('export SUN=%s SUNLIGHT=%s'%(','.join(map(str,B.SUN['way'])),','.join(map(str,B.SUN['light']))))")
if [ $W = all -o $W = build ]; then say build; python3 $H/build.py; python3 $H/grow.py; python3 $H/sky.py; fi
if [ $W = all -o $W = light ]; then say light; python3 $H/cover.py & python3 $H/../bake.py sun 6 2 > bk_sun.log 2>&1 & python3 $H/../bake.py lamp 1 1 > bk_lamp.log 2>&1 & wait; python3 $H/../bake.py sky 10 4 > bk_sky.log 2>&1; python3 $H/../bake.py bounce 8 4 > bk_bounce.log 2>&1; fi
if [ $W = all -o $W = pack ]; then say pack; cp -f sky.png v5_bayou.sky.png; python3 $H/../pack.py v5_bayou.real.bin > pk.log 2>&1; cp v5_bayou.real.bin v5_bayou.sky.png $O/; fi; say done
