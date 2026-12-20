# Hero art: which placeholders to generate first

Written by `godot/tools/hero_art_priority.py`; do not hand-edit. The user
generates every picture in Hero Studio; this is the list, ranked by how
much of the story looks at each one (VN lines played in the views it is
laid in, weighted by the square root of its size, capped at 4 m2).

40 roster pictures are not generated yet (not on the Drive, by
tools/drive_manifest.json); 35 of them are laid in views the VN plays.
The cloud renders show a PLACEHOLDER card for every picture, made or not:
only this list is the work left. The top 35:

| # | slug | size m2 | lines | what it is |
|---|------|---------|-------|------------|
| 1 | `miller_kitchen_hall_photo_family` | 0.10 | 1015 | A framed studio family portrait from about 2016, seen flat and straight-on, filling the frame edge to edge: a … |
| 2 | `miller_kitchen_hall_photo_chief` | 0.10 | 1015 | A framed official police department portrait, seen flat and straight-on, filling the frame edge to edge: a bar… |
| 3 | `miller_kitchen_hall_photo_sam_school` | 0.10 | 1015 | A framed high-school yearbook portrait, seen flat and straight-on, filling the frame edge to edge: a seventeen… |
| 4 | `miller_kitchen_photo_sam_one` | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 5 | `miller_kitchen_photo_sam_six` | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 6 | `miller_kitchen_photo_sam_ten` | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 7 | `miller_kitchen_photo_sam_fourteen` | 0.06 | 1015 | A framed family snapshot, seen flat and straight-on, filling the frame edge to edge, the print itself and noth… |
| 8 | `cabin_interior_marit_bowl_face` | 0.02 | 1197 | Seen from directly above, looking straight down into a small hand-carved bowl of western red cedar, the round … |
| 9 | `foxhole_bar_flyer_aug22` | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 10 | `foxhole_bar_flyer_open_mic` | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 11 | `foxhole_bar_flyer_dj_saturdays` | 0.48 | 214 | A photocopied gig flyer blown up to poster size and taped to a bar wall, seen flat and straight-on, filling th… |
| 12 | `ramos_kitchen_guadalupe` | 0.21 | 213 | A devotional print of Our Lady of Guadalupe in the traditional composition, seen flat and straight-on, filling… |
| 13 | `ramos_kitchen_sacred_heart` | 0.11 | 213 | A devotional print of the Sacred Heart of Jesus in the traditional composition, seen flat and straight-on, fil… |
| 14 | `ramos_kitchen_wedding_photo` | 0.09 | 206 | A studio wedding portrait from the mid-1970s, seen flat and straight-on, filling the frame edge to edge, print… |
| 15 | `kowalski_kitchen_window_night` | 2.10 | 42 | Exterior view only, at night: the neighbour's side yard in a Harmony Creek planned-community subdivision, Sout… |
| 16 | `ramos_kitchen_hall_photo_communion` | 0.08 | 206 | A framed first-communion portrait from the early 1980s, seen flat and straight-on, filling the frame edge to e… |
| 17 | `ramos_kitchen_hall_photo_beach` | 0.08 | 206 | A framed family snapshot from about 2010, seen flat and straight-on, filling the frame edge to edge: a small u… |
| 18 | `ramos_kitchen_hall_photo_drumline` | 0.08 | 206 | A framed high-school marching band portrait from about 2023, seen flat and straight-on, filling the frame edge… |
| 19 | `kwik_stop_brochure_channel_islands` | 0.02 | 315 | Front cover panel of a national park visitor brochure folded in three, a tall narrow portrait (about 4:9). A d… |
| 20 | `ramos_kitchen_hutch_photo` | 0.03 | 206 | A small framed baby portrait from 2007, seen flat and straight-on, filling the frame edge to edge: a baby boy … |
| 21 | `ramos_kitchen_school_photo_00` | 0.01 | 206 | A wallet-size school picture from 2012, seen flat and straight-on, filling the frame edge to edge: a 5-year-ol… |
| 22 | `ramos_kitchen_school_photo_01` | 0.01 | 206 | A wallet-size school picture from 2013, seen flat and straight-on, filling the frame edge to edge: a 6-year-ol… |
| 23 | `ramos_kitchen_school_photo_02` | 0.01 | 206 | A wallet-size school picture from 2014, seen flat and straight-on, filling the frame edge to edge: a 7-year-ol… |
| 24 | `ramos_kitchen_school_photo_03` | 0.01 | 206 | A wallet-size school picture from 2015, seen flat and straight-on, filling the frame edge to edge: a 8-year-ol… |
| 25 | `ramos_kitchen_school_photo_04` | 0.01 | 206 | A wallet-size school picture from 2016, seen flat and straight-on, filling the frame edge to edge: a 9-year-ol… |
| 26 | `ramos_kitchen_school_photo_05` | 0.01 | 206 | A wallet-size school picture from 2017, seen flat and straight-on, filling the frame edge to edge: a 10-year-o… |
| 27 | `ramos_kitchen_school_photo_06` | 0.01 | 206 | A wallet-size school picture from 2018, seen flat and straight-on, filling the frame edge to edge: a 11-year-o… |
| 28 | `ramos_kitchen_school_photo_07` | 0.01 | 206 | A wallet-size school picture from 2019, seen flat and straight-on, filling the frame edge to edge: a 12-year-o… |
| 29 | `ramos_kitchen_school_photo_08` | 0.01 | 206 | A wallet-size school picture from 2020, seen flat and straight-on, filling the frame edge to edge: a 13-year-o… |
| 30 | `ramos_kitchen_school_photo_09` | 0.01 | 206 | A wallet-size school picture from 2021, seen flat and straight-on, filling the frame edge to edge: a 14-year-o… |
| 31 | `ramos_kitchen_school_photo_10` | 0.01 | 206 | A wallet-size school picture from 2022, seen flat and straight-on, filling the frame edge to edge: a 15-year-o… |
| 32 | `briar_falls_brochure_covered_bridges` | 0.07 | 68 | Front cover of a tri-fold county tourist brochure standing in a rack at an old state-park rest stop in the Ore… |
| 33 | `briar_falls_brochure_smolvud` | 0.07 | 68 | Front cover of a small-town tourist brochure, tall narrow portrait (3:4), printed in one colour only: dark gre… |
| 34 | `briar_falls_brochure_missing_link` | 0.07 | 68 | Front cover of a roadside diner's own brochure, tall narrow portrait (3:4), cheaply printed on cream paper (ab… |
| 35 | `briar_falls_alcove_flyer` | 0.06 | 68 | A missing-person flyer photocopied on plain letter paper, portrait (about 3:4), with no border. At the top in … |

