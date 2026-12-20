# Hero art: which placeholders to generate first

Written by `godot/tools/hero_art_priority.py`; do not hand-edit. The user
generates every picture in Hero Studio; this is the list, ranked by how
much of the story looks at each one (VN lines played in the views it is
laid in, weighted by the square root of its size, capped at 4 m2).

786 roster pictures are placeholders; 697 of them are laid in views the
VN plays. The top 40:

| # | slug | size m2 | lines | what it is |
|---|------|---------|-------|------------|
| 1 | `cabin_interior_forest_band_1` | 433.10 | 2138 | Horizontal forest backdrop band for the edge of a clearing in the Oregon Coast Range above a small coastal tow… |
| 2 | `cabin_interior_forest_band_2` | 433.10 | 2138 | Horizontal forest backdrop band for the edge of a clearing in the Oregon Coast Range above a small coastal tow… |
| 3 | `cabin_interior_forest_band_3` | 390.40 | 2138 | Horizontal forest backdrop band for the edge of a clearing in the Oregon Coast Range above a small coastal tow… |
| 4 | `cabin_interior_forest_band_4` | 390.40 | 2138 | Horizontal forest backdrop band for the edge of a clearing in the Oregon Coast Range above a small coastal tow… |
| 5 | `lena_apartment_nebula_1` | 7.92 | 944 | A thirty-foot outdoor mural painted on an old brick alley wall in Smolvud, Oregon coast, seen flat-on in rainy… |
| 6 | `salty_tome_interior_alley_muralwall` | 5.40 | 844 | The bottom half-metre of an old three-storey brick wall at the end of a narrow alley behind a bookshop on the … |
| 7 | `salty_tome_interior_hemlock_across_facade` | 52.00 | 844 | A horizontal band of the street frontage across Hemlock Street in Smolvud, a small damp town on the central Or… |
| 8 | `salty_tome_interior_nebula_1` | 18.98 | 844 | The Starfish Nebula mural that Lena Vargas painted in spring 2050 on the brick back wall of the alley behind t… |
| 9 | `cabin_interior_south_window_w_night` | 2.78 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 10 | `cabin_interior_south_window_w` | 2.78 | 899 | Exterior only, seen through a window from inside; no window frame, no glass reflections, no people in focus, n… |
| 11 | `cabin_interior_kitchen_window_night` | 2.12 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 12 | `hans_bakery_back_kitchen_hemlock_far` | 184.00 | 695 | A long horizontal band of the forested slope rising behind the small houses across Hemlock Street in Smolvud, … |
| 13 | `cabin_interior_window_night` | 1.96 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 14 | `hans_bakery_front_window` | 3.84 | 695 | Exterior only, seen through a window from inside; no window frame, no glass reflections, no people in focus, n… |
| 15 | `cabin_interior_kitchen_window` | 2.12 | 899 | Exterior only, seen through a window from inside; no window frame, no glass reflections, no people in focus, n… |
| 16 | `aria_alley_face` | 2.66 | 791 | A mural of a young woman's face painted directly on old red brick in an alley, about one metre across: the eye… |
| 17 | `cabin_interior_ebed_win_glass` | 2.04 | 899 | Exterior only. Looking east from beside an off-grid cedar cabin in a clearing in the Oregon Coast Range: the t… |
| 18 | `cabin_interior_window` | 1.96 | 899 | Exterior only. Looking east from an off-grid cabin: the edge of a muddy gravel clearing, a big Sitka spruce tr… |
| 19 | `board_lords_interior_sanderling_mural_1` | 7.80 | 596 | The upper band of a large outdoor mural painted on a brick wall in a small Oregon coast town: a soft overcast … |
| 20 | `board_lords_interior_across_facade` | 79.20 | 596 | A long horizontal band of old commercial brick facade across Main Street in Smolvud, Oregon coast: weathered r… |
| 21 | `board_lords_interior_sanderling_mural_2` | 3.96 | 596 | The bottom band of a large outdoor beach mural on a brick wall: dry, pale tan sand (RGB ~0.74/0.68/0.56) paint… |
| 22 | `salty_tome_front_window` | 4.36 | 589 | Exterior only, seen through a window from inside; no window frame, no glass reflections, no people in focus, n… |
| 23 | `board_lords_interior_sanderling_mural_3` | 3.60 | 596 | The middle band of a large outdoor beach mural on a brick wall: wet sand at low tide, glassy and reflective, p… |
| 24 | `cabin_interior_west_window_night` | 1.29 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 25 | `cabin_interior_north_window_night` | 1.28 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 26 | `cabin_interior_west_window` | 1.29 | 899 | Exterior only, seen through a window from inside; no window frame, no glass reflections, no people in focus, n… |
| 27 | `cabin_interior_north_window` | 1.28 | 899 | Exterior only. Looking north from the back wall of a cedar cabin in the Oregon Coast Range: a mossy stump in t… |
| 28 | `cabin_interior_south_window_e_night` | 1.04 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 29 | `kwik_stop_window_1` | 3.36 | 540 | The view out of the west picture window of a small Kwik Stop on the Gulf Coast plain of Texas, late afternoon … |
| 30 | `kwik_stop_window_2` | 3.36 | 540 | The view out of the east picture window of a small Kwik Stop on the Texas Gulf Coast, late afternoon in mid-Au… |
| 31 | `cabin_interior_gable_w_night` | 1.00 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 32 | `cabin_interior_gable_e_night` | 1.00 | 989 | Exterior only, seen through a window from inside at night; no window frame, no reflections of the room, no peo… |
| 33 | `graustark_boatsign` | 18.24 | 470 | Flat straight-on face of a large rooftop marquee sign mounted above the saloon cabin of a white clapboard rive… |
| 34 | `graustark_devil` | 4.54 | 470 | Seamless flat weathering texture for the front of Daigle's Roadhouse, a one-storey cinderblock bar on the sout… |
| 35 | `graustark_devil_daigle_sign` | 4.50 | 470 | Flat straight-on face of a long hand-painted sign board over the door of Daigle's Roadhouse, a cinderblock bar… |
| 36 | `graustark_exitsign_1` | 6.00 | 470 | Flat straight-on face of an American highway exit guide sign on an overhead gantry above the Highway 90 off-ra… |
| 37 | `graustark_farhill_1` | 420.00 | 470 | Distant horizon band seen across a wide brown Gulf Coast bayou, beyond the opposite shore's cypress fringe: th… |
| 38 | `graustark_farhill_2` | 392.00 | 470 | Distant horizon band seen across a wide brown Gulf Coast bayou, beyond the opposite shore's cypress fringe: th… |
| 39 | `graustark_farhill_3` | 300.00 | 470 | Distant horizon band seen across a wide brown Gulf Coast bayou, beyond the opposite shore's cypress fringe: th… |
| 40 | `graustark_farhill_4` | 256.00 | 470 | Distant horizon band seen across a wide brown Gulf Coast bayou, beyond the opposite shore's cypress fringe: th… |

