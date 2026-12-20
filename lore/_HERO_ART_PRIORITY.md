# Hero art: which placeholders to generate first

Written by `godot/tools/hero_art_priority.py`; do not hand-edit. The user
generates every picture in Hero Studio; this is the list, ranked by how
much of the story looks at each one (VN lines played in the views it is
laid in, weighted by the square root of its size, capped at 4 m2).

34 roster pictures are not generated yet (not on the Drive, by
tools/drive_manifest.json); 29 of them are laid in views the VN plays.
The cloud renders show a PLACEHOLDER card for every picture, made or not:
only this list is the work left. "next": GENERATE, or INSTALL when a
picture is already made and picked (its front.png is on the Drive) and only
Hero Studio's install button is left. The top 29:

| # | slug | next | size m2 | lines | what it is |
|---|------|------|---------|-------|------------|
| 1 | `miller_kitchen_hall_photo_family` | generate | 0.10 | 1015 | A framed studio family portrait from about 2016, seen flat and straight-on, filling the frame edge to edge: a … |
| 2 | `miller_kitchen_hall_photo_chief` | generate | 0.10 | 1015 | A framed official police department portrait, seen flat and straight-on, filling the frame edge to edge: a bar… |
| 3 | `miller_kitchen_hall_photo_sam_school` | generate | 0.10 | 1015 | A framed high-school yearbook portrait, seen flat and straight-on, filling the frame edge to edge: a seventeen… |
| 4 | `miller_kitchen_photo_sam_one` | INSTALL | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 5 | `miller_kitchen_photo_sam_six` | generate | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 6 | `miller_kitchen_photo_sam_ten` | generate | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 7 | `miller_kitchen_photo_sam_fourteen` | generate | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 8 | `cabin_interior_marit_bowl_face` | INSTALL | 0.02 | 1197 | Seen from directly above, looking straight down into a small hand-carved bowl of western red cedar, the round … |
| 9 | `foxhole_bar_flyer_aug22` | generate | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 10 | `foxhole_bar_flyer_open_mic` | generate | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 11 | `foxhole_bar_flyer_dj_saturdays` | generate | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 12 | `ramos_kitchen_guadalupe` | generate | 0.21 | 213 | A devotional print of Our Lady of Guadalupe in the traditional composition, seen flat and straight-on, filling… |
| 13 | `ramos_kitchen_sacred_heart` | generate | 0.11 | 213 | A devotional print of the Sacred Heart of Jesus in the traditional composition, seen flat and straight-on, fil… |
| 14 | `ramos_kitchen_wedding_photo` | generate | 0.09 | 206 | A studio wedding portrait from the mid-1970s, seen flat and straight-on, filling the frame edge to edge, print… |
| 15 | `ramos_kitchen_hall_photo_communion` | generate | 0.08 | 206 | A framed first-communion portrait from the early 1980s, seen flat and straight-on, filling the frame edge to e… |
| 16 | `ramos_kitchen_hall_photo_beach` | generate | 0.08 | 206 | A framed family snapshot from about 2010, seen flat and straight-on, filling the frame edge to edge: a small u… |
| 17 | `ramos_kitchen_hall_photo_drumline` | generate | 0.08 | 206 | A framed high-school marching band portrait from about 2023, seen flat and straight-on, filling the frame edge… |
| 18 | `ramos_kitchen_hutch_photo` | generate | 0.03 | 206 | A small framed baby portrait from 2007, seen flat and straight-on, filling the frame edge to edge: a baby boy … |
| 19 | `ramos_kitchen_school_photo_00` | generate | 0.01 | 206 | A wallet-size school picture from 2012, seen flat and straight-on, filling the frame edge to edge: a 5-year-ol… |
| 20 | `ramos_kitchen_school_photo_01` | generate | 0.01 | 206 | A wallet-size school picture from 2013, seen flat and straight-on, filling the frame edge to edge: a 6-year-ol… |
| 21 | `ramos_kitchen_school_photo_02` | generate | 0.01 | 206 | A wallet-size school picture from 2014, seen flat and straight-on, filling the frame edge to edge: a 7-year-ol… |
| 22 | `ramos_kitchen_school_photo_03` | generate | 0.01 | 206 | A wallet-size school picture from 2015, seen flat and straight-on, filling the frame edge to edge: a 8-year-ol… |
| 23 | `ramos_kitchen_school_photo_04` | generate | 0.01 | 206 | A wallet-size school picture from 2016, seen flat and straight-on, filling the frame edge to edge: a 9-year-ol… |
| 24 | `ramos_kitchen_school_photo_05` | generate | 0.01 | 206 | A wallet-size school picture from 2017, seen flat and straight-on, filling the frame edge to edge: a 10-year-o… |
| 25 | `ramos_kitchen_school_photo_06` | generate | 0.01 | 206 | A wallet-size school picture from 2018, seen flat and straight-on, filling the frame edge to edge: a 11-year-o… |
| 26 | `ramos_kitchen_school_photo_07` | generate | 0.01 | 206 | A wallet-size school picture from 2019, seen flat and straight-on, filling the frame edge to edge: a 12-year-o… |
| 27 | `ramos_kitchen_school_photo_08` | generate | 0.01 | 206 | A wallet-size school picture from 2020, seen flat and straight-on, filling the frame edge to edge: a 13-year-o… |
| 28 | `ramos_kitchen_school_photo_09` | generate | 0.01 | 206 | A wallet-size school picture from 2021, seen flat and straight-on, filling the frame edge to edge: a 14-year-o… |
| 29 | `ramos_kitchen_school_photo_10` | generate | 0.01 | 206 | A wallet-size school picture from 2022, seen flat and straight-on, filling the frame edge to edge: a 15-year-o… |

Made and picked, not installed yet (6; press install in Hero Studio):

- `cabin_interior_marit_bowl_face`
- `caltech_dabney_spencer_photo_two_girls` (not in a played view yet)
- `caltech_dabney_spencer_sprite_sheet` (not in a played view yet)
- `caltech_dabney_spencer_world_map` (not in a played view yet)
- `miller_kitchen_photo_sam_one`
- `small_wood_high_class_clock` (not in a played view yet)

