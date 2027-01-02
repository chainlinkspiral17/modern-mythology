# The Roberts house (Major Arcana 6): how its paint was laid on
Draft 1, 2027-01-02. The room is the real 3D set; Andy's 19 paintings of it give every colour and all of its light. Nothing here makes a picture of a wall: each script writes a flat sheet of *material* or a list of settings for `paint_set.py`.

1. `floor.py`, `rug.py`, `wall.py`: clean sheets for the tile floor, the braided rug, two plaster walls and the posts, from his tiles, his braid, his plaster; the light on them is his.
2. `cloths.py`: eight "cloths" (wood, oak, cream, chips, enamel, bronze, butcher, plaster) cut out of his paintings.
3. `wearlist.py`: which piece wears which cloth (`wear` in fix.json; `../wear.py` does it).
4. `python3 tools/splat/paint_set.py --set …/v5_roberts_kitchen/shape --views … --painted RB/orig --fixes RB/fix.json --plates RB/plates.json --things RB/things.npz --hold RB/held.npz --fine 520`
5. What each thing is like close up and how it shines: the `touch` table in the fixes. The bake does it at its end; `python3 tools/splat/touch.py SET.set.bin fix.json who.npz` changes it again in seconds.
6. After every bake: `python3 tools/splat/roberts/radio.py OUT.set.bin` (a yellow scrap of another painting on the radio's left side takes the red from beside it), then OUT in the set's place. `plates/ceil.png` has five strips of other things taken out (a cornice's end, a plant, a door frame).

Andy painted angles 4 and 13 again on Jan 1 (two tries each). In use: angle 4 the newest (`ask/v003.back.png`), angle 13 the 5:27 PM one (`ask/before/v012-2.back.png`), which lines up better than the newest. After a new painting: `thing_fit.py` for that angle alone, `rims.py` from the untouched outlines (`own0`, `H0`), then `hang.py`, which tells by hand where angle 4 hung the three dining photos (the fitter takes one frame for the next), then a fresh bake.

Settings as used: `../fixes/v5_roberts_kitchen.json`, `../fixes/v5_roberts_kitchen.plates.json`. The street: `../real/old_town/run.sh roberts_street`.
Checks: `ways.py` (who walks through whom), `cams.py` (what stands right before the glass), `hands.py` (how far each palm is from its thing), `fight.py` (two faces in one plane, which flicker; "nudge" in the fixes moves them apart), `look.py` (heads the picture's edge cuts off, elbows inside their own body, where a sleeve tears); `../../figure/in_furniture.py` (bodies in furniture).
