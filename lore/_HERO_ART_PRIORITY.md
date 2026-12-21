# Hero art: which placeholders to generate first

Written by `godot/tools/hero_art_priority.py`; do not hand-edit. The user
generates every picture in Hero Studio; this is the list, ranked by how
much of the story looks at each one (VN lines played in the views it is
laid in, weighted by the square root of its size, capped at 4 m2).

2 roster pictures are not generated yet (not on the Drive, by
tools/drive_manifest.json); 1 of them are laid in views the VN plays.
The cloud renders show a PLACEHOLDER card for every picture, made or not:
only this list is the work left. "next": GENERATE, or INSTALL when a
picture is already made and picked (its front.png is on the Drive) and only
Hero Studio's install button is left. The top 1:

| # | slug | next | size m2 | lines | what it is |
|---|------|------|---------|-------|------------|
| 1 | `ramos_kitchen_school_photo_07` | INSTALL | 0.01 | 206 | A wallet-size school picture from 2019, seen flat and straight-on, filling the frame edge to edge: a 12-year-o… |

Made and picked, not installed yet (1; press install in Hero Studio):

- `ramos_kitchen_school_photo_07`

