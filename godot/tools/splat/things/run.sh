#!/bin/bash
# run.sh NAME SET "sun:16 sky:16 all_round:12": a room's things (NAME.py) built, lit inside the room and packed as assets/3d/splats/SET.things.bin; the game finds them beside SET.set.bin by itself.
# Work in a folder of its own with this one's files, NAME_glb.npz (room.py) and NAME.sheet.png (sheet_NAME.py his paintings …); his paintings and the packs stay out of the repo.
set -e; python3 $1.py; for w in $3; do python3 light.py $1 ${w%%:*} ${w#*:} 3; done; python3 pack.py $1 ${OUT:-../../../assets/3d/splats}/$2.things.bin $([ -f $1.sheet.png ] && echo $1.sheet.png)
