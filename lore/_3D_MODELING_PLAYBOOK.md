# 3D Modeling Playbook · Modern Mythology

A working record of what we've learned about building this project's
locales in Blender → glTF → Godot. Refresh this file after every
significant modeling session — add the new rules in the
"Recent lessons" section at the bottom, and graduate stable rules up
to the "Core rules" section over time.

## How to use it

Before starting any new 3D modeling work, read the Core rules and the
last two "Recent lessons" entries. They will save you from re-making
mistakes that took specific user feedback to discover.

## STOP RULE — "I'm not seeing improvements" means the pipeline is broken, not the work

**The single most important rule in this file.** If the user says any
form of "I don't see changes," "no improvements visible," "looks the
same," "this isn't working" — and you have committed work that
should be visible — **stop adding features immediately**. The default
hypothesis is NOT "user needs more features." The default hypothesis
IS "the user's GLB is stale because the build silently failed."

Verify in this order, before writing another line of build code:

1. Run a stubbed-bpy smoke test of the full `main()` to surface any
   `UnboundLocalError`, `TypeError`, missing-kwarg, or
   forward-reference bugs. `ast.parse()` does NOT catch these —
   Python only resolves them at runtime. The test below catches them:

   ```python
   class _Anything:
       def __getattr__(self, k): return _Anything()
       def __setattr__(self, k, v): pass
       def __getitem__(self, k): return _Anything()
       def __setitem__(self, k, v): pass
       def __call__(self, *a, **k): return _Anything()
       def __iter__(self): return iter([])
       def __contains__(self, k): return True
       def __bool__(self): return True
       def __float__(self): return 0.0
       def __int__(self): return 0
       def __len__(self): return 0
   class _Bpy:
       def __getattr__(self, k): return _Anything()
   sys.modules['bpy'] = _Bpy()
   # ... load module and call main()
   ```

2. Ask the user to paste the BLENDER OUTPUT of their build, not
   just to rebuild. Blender's `--background --python` prints any
   Python traceback right before "Blender quit" and the wrapper
   script does NOT exit non-zero on this (Blender's exit code is
   0 even with a script error). If the GLB timestamp doesn't
   advance, the build crashed; the traceback is in stdout.

3. Only AFTER 1 and 2 come back clean do you add more features.

This rule exists because I just spent ~30 commits adding per-house
detail / civil-engineering / park furniture / commercial-rooftop
mech that NEVER GOT BUILT — every rebuild crashed in
`_build_kwik_shop_strip` on an `UnboundLocalError` for `sw_y`
(forward reference: the trash bin block referenced a variable
defined 290 lines later in the same function). The user said
"I am not seeing improvements" multiple times in different words
before I finally ran the diagnostic and saw the traceback. That's
the EXACT failure mode the existing river-sink rule warned about,
and I made it anyway.

**Take "I don't see changes" as a hard signal to verify the
pipeline, not as encouragement to keep grinding.**

### Visual evidence is a HARD STOP

When the user provides a screenshot or video, weight that even
higher than verbal feedback. Screenshots are ground truth: they
prove exactly what the build produced at a specific moment.

If the user uploads a screenshot AND says "I'm not seeing
improvements" — that combination is not a request to add more,
it is a bug report against the build pipeline. Do NOT respond
by listing what should be visible or by adding more features.
Respond by:

1. Examining the screenshot carefully — what IS rendered? Is it
   consistent with the OLD GLB (pre-your-changes) or the NEW one?
2. Running the stubbed-bpy smoke test against `main()`.
3. Asking the user for the Blender build output so you can read
   the traceback.

The user is not your QA dept. When they hand you visual proof
of a problem, you owe them a diagnosis, not a longer feature
list.

Smoke-test cadence: run the stubbed-bpy main() at least once per
session, ideally after every commit that touches a `build_*` or
helper that's reached from main(). It's a 2-second check that
catches what `ast.parse()` can't.

## Core rules

### Infrastructure placement — align to a working grid

Every locale's signage, utility, and street furniture follows the
SAME placement discipline a real town planner would use. Players read
"this place is laid out by humans" or "this is a video-game blob"
within the first second — and the difference is almost entirely
this:

**Public right-of-way (roads, sidewalks, intersections):**
- Only the most essential public utilities — stop signs, traffic
  signals, hydrants, manhole covers, mailboxes, public lampposts.
- Streetlights and utility poles sit at the EDGE of the road on
  the buffer strip, NEVER in the road surface itself.
- Sidewalks belong to pedestrians; nothing planted in them except
  saplings and the utility access listed above.

**Private / commercial property:**
- All advertising signs (pole signs, marquees, monument signs)
  live on the owner's land — set back from the sidewalk by the
  buffer strip, but clearly on commercial ground.
- Parking-lot signs sit at the lot's road-facing corner, on
  commercial property, panel facing the road.
- Landscape grove / hedges / planters owned by the business sit
  on the business's lot, often as a buffer between parking and
  the public sidewalk.

**Cross-check rule** when placing anything new in a build script:
- Is `obj_x` between the road centerline and the sidewalk's outer
  edge? → only public infrastructure goes here.
- Is `obj_x` further out than the sidewalk's outer edge? → it's on
  someone's property; pick the right owner and put it there.
- Is `obj_x` in the middle of the road? → never, full stop.

Riverfront-specific anchors (Blender frame; remap to Godot at
runtime):

| Element                       | X            | Y          |
|-------------------------------|--------------|------------|
| Road centerline (FRONTAGE_X)  | -55          | varies     |
| Road surface edge (W/E)       | -55 ± 6      | varies     |
| Sidewalk outer edge           | -55 ± 8      | varies     |
| Commercial property starts    | -55 ± 9      | varies     |
| D'Ambrosio's parking lot      | x ∈ [-41, -19], y ∈ [-18, +18] | |
| D'Ambrosio's pole sign        | lot_cx - lot_x_w/2 + 1.0 | lot_cy - lot_y_l/2 + 2.0 |

Don't relocate a sign onto the road shoulder just because it makes
a composition look good — break the rule visibly enough and the
locale stops feeling like a place.

### Coordinate frame — Blender Z-up vs Godot Y-up (MUST READ)

**Same units (meters), different up-axis.** The build scripts use
Blender's native Z-up convention; the Godot runtime uses Y-up. The
default glTF exporter remaps on the way out:

| Blender axis (build script) | Godot world axis (runtime) |
|------------------------------|----------------------------|
| `+X` (east)                  | `+X` (east)                |
| `+Y` (north / forward)       | `-Z`                       |
| `+Z` (up)                    | `+Y` (up)                  |

A Blender position `(x_b, y_b, z_b)` lands in Godot world at
`(x_b, z_b, -y_b)`. A Blender direction vector remaps the same way.

**Scale is consistent — 1 unit = 1 meter in BOTH runtimes.** Do not
introduce scale factors in either; if something looks the wrong
size, find the bad number, don't compensate via transform.

**Implications for cross-runtime code** (e.g. `LocaleSetup.gd`
positioning Label3D nodes on panel meshes baked from the build
script):

- Mesh AABBs in the imported GLB are in Godot world coordinates.
  `panel.global_transform.origin + panel.get_aabb().get_center()`
  gives the correct world position with no manual remap.
- But ANY hand-written direction or offset vector (face normals,
  push-out offsets) in runtime code MUST be in Godot frame. A panel
  the build script faces toward Blender +Y faces toward Godot -Z at
  runtime — be explicit. (Bug we hit twice: passing Blender-frame
  face normals into Label3D basis builders. Symptom: text rotated
  90° around the panel's face axis. Fix: write face normals in Godot
  frame and use `world_up = Vector3(0, 1, 0)`.)
- For sanity-checks: a 1.7 m player capsule, a 12 m wide boat, a
  2 m tall sign panel — these dimensions read identically in both
  runtimes. If a measurement is off, the bug is in the build, not
  in the conversion.

**If you find yourself doing the remap by hand often**, add a
helper to LocaleSetup like:

```gdscript
func blender_to_godot(v: Vector3) -> Vector3:
    return Vector3(v.x, v.z, -v.y)
```

and document where it's used. **Do not** scale, only remap axes.

### Primitive selection — never reach for `make_box` first

**2026-08-04 — the vocabulary finally exists.** This section used to
name helpers (`make_sphere`…) that `_props/geometry.py` never had —
so every builder fell back to axis-aligned boxes and the whole game
read as Minecraft ("lighting won't fix the minecraft, blender
will"). The real set now, all pure pydata, deterministic, winding
auto-fixed, all accepting `yaw` (Z-rotation about the object's own
center — yaw-only keeps plan-view reasoning intact):

| Helper | Use for |
|---|---|
| `make_chamfer_box(…, chamfer=0.05, yaw=0)` | ANY box a camera gets near — counters, appliances, vehicles, machines. The cut edge catches a highlight; a zero-radius edge reads as CAD. |
| `make_wedge(…, high_end='+Y')` | ramps, hoods, lean-tos, embankments |
| `make_gable(…, ridge_axis='X')` | ROOFS — every flat slab lid should become one |
| `make_taper_cyl(r_bottom, r_top)` | trunks, shades, funnels; `r_top=0` = cone |
| `make_dome(radius, squash)` | tanks, hills, awning crowns |
| `make_blob(radius, noise, seed)` | tree crowns, bushes, rocks, hay — the organic silhouette a box cannot make |
| `_props.trees` | `make_conifer` / `make_broadleaf` / `make_cypress` — assembled trees; cabin_road + louisiana already converted |

Rollout rule: NEW geometry uses this vocabulary from day one.
Existing builders convert opportunistically — hero objects and
anything within ~10m of a camera preset first.

Conversion ledger (2026-08-04, wave 1): cabin_road conifers (were
stacked cubes) · louisiana cypress (layer-cake discs) · skatepark
box crowns · solenade_garden's great oak (disc stack) ·
parish_cemetery oaks · kowalski_backyard canopy — all real
silhouettes now. kowalski_backyard + henderson_porch_front houses
were ROOFLESS BILLBOARDS (a 0.3m siding slab against the sky):
both carry a make_gable roof + eave fascia now. harmony_terrain
and riverfront were already fine — they'd hand-rolled LOCAL sphere
helpers because the shared module lacked one, which was this whole
problem in miniature. Wave 3 (same day)
closed the class COMPLETELY: salty_tome + chillwave street trees,
miller_back_porch crepe myrtle + oak, hierophant_circuit (whose
comment said "3 overlapping spheres" but drew cylinders),
bayou_lighthouse distant cypress (+ its unaudited Sky_Panel
deleted), cabin_road alders, cedar_tower box-crown sitkas,
christian_ice magnolia (comment: "spheres approximated as
cylinders"), henderson's front-yard oak. A residual grep for
box/cyl Crown|Canopy|Foliage now matches ONLY hardware (gas
canopies, lamp canopies, register crowns). THREE builders carried
comments confessing they wanted spheres the module didn't have.
Still to convert: harmony/riverfront local sphere helpers retire
onto _props.geometry in a later pass.

Wave 4 (2026-08-08) — HERO FURNITURE: 118 make_box→make_chamfer_box
swaps across the 14 decked interiors, targeted at exactly the
objects the new insert shots frame from ~1m: every kitchen fridge
(miller/henderson/kowalski + doors), stoves, microwaves,
grandmother's hutch + radio, the missing-link jukebox + pie case +
counters, cosmic's display case/tower/safe/filing/mini-fridge,
centro's meat + deli cases + freezer + produce base, finn's
counter/dresser/kitchen table, board-lords' repair bench + Devon's
desk + wheel bin, caldwell's side table + bike seat/basket, the
bakery oven/proofer/mixer/flour bin, both bedrooms' mattress +
pillow + comforter stacks, dressers, monitor, console, skateboard.
Soft goods went BLOB, not chamfer: finn's nine-month duffel and
the bakery's three flour sacks (noise-displaced, per-sack seeds).
Chamfer default 0.05 self-clamps to 45% of the smallest
half-extent, so a pillow rounds subtly while a fridge takes a
visible edge cut. Verified: all 14 builders re-run through the
audit stub with byte-identical object-name sets.
Deliberately NOT done: retiring harmony/riverfront's local sphere
helpers — they draw correct spheres today; a refactor of two
model-scale builders for zero visual delta is not a drafting pass.



The project's lowpoly aesthetic looks like Atari 2600 if everything is
axis-aligned boxes. Pick the right primitive for the shape:

| Shape                      | Use                          | Don't use                   |
|----------------------------|------------------------------|-----------------------------|
| Cloud, foliage canopy      | `make_sphere` clusters       | stacked `make_box`          |
| Lifebuoy, ring, halo       | `make_torus`                 | 12-segment box loop         |
| Smokestack, pole, column   | `make_cyl` (segments ≥ 8)    | tall thin box               |
| Sloped roof, lamp shade    | `make_prism`                 | stacked boxes               |
| Ramp, gangway, slope       | `make_ramp`                  | rotated box, stacked boxes  |
| Diagonal line, neon stroke | `make_tube_segment`          | axis-aligned box (stair-steps!) |
| Rounded car body           | `make_box` slab tiers OK     | (acceptable here)           |
| Trunk, branch, pipe        | `make_cyl` or `make_tube_segment` | thin box           |

If a shape needs a diagonal, curved, or organic edge, **do not** use
`make_box`. Reach for the right helper.

### Shaders are at screen level only

All visual effects come from the screen-space CanvasLayer post-process
stack. **Do not** assign per-mesh shaders to locale geometry — use
`StandardMaterial3D` with `vertex_color_use_as_albedo = true` and let
the screen shaders carry the look. LocaleSetup defaults to this and
should not be changed.

Active post-process stack (in render order):
1. **`ascii_render.gdshader`** — samples each cell of the screen and
   renders one of 10 ASCII glyphs based on luminance. The substrate
   look. Strength driven by MoodCycler per mood.
2. **`demoscene_post.gdshader`** — palette quantize, Bayer dither,
   scanlines, chromatic aberration.

Old shaders (`ascii_edges`, `glyph_field`) exist on disk but are no
longer wired into scenes. The "edges + drifting glyph field" approach
produces snow, not a working effect — do not bring them back.

### Reference proportions (Mississippi steamboat / dock / river)

Real proportions our build keys off of (Belle of Louisville, Natchez
IX). When you see something looking small or wrong, suspect scale:

| Element            | Real reference  | Our build (current) |
|--------------------|-----------------|---------------------|
| Boat length        | 58–80 m         | 24 m (under)        |
| Boat beam          | 12 m            | 12 m                |
| Boat height        | 12–15 m         | ~14 m               |
| Paddle wheel diam. | 6 m             | 4.8 m               |
| Dock above water   | 0.3–0.5 m       | 0.35 m              |
| Pilings proud      | 0.3–0.6 m       | 0.50 m              |
| River width        | 100–200 m       | ~80 m clear lane    |

### Layout — port vs starboard

Boat bow at +Y (north / upriver), stern at -Y (paddle wheel here).
Port = -X side, faces the dock and parking lot.
Starboard = +X side, faces the open river and the opposite shore.
**Never** put the dock at the same end as the paddle wheel.
**Never** put dock + parking lot on the same side as the open river.

### Dock above the waterline

The dock deck MUST sit visibly above `RIVER_LEVEL_Z` (use `DOCK_Z`
constant). Pilings run from below the riverbed UP THROUGH the deck
and stand 30–60 cm proud with darker caps. Gangway from boat to dock
slopes via `make_ramp` (real gangways are 15–25° pitched, never flat).
Ramp from dock to land at the other end.

### Bayou navigability

Bayou foliage must leave a navigable channel down the center wide
enough for a riverboat or two to pass. With `BAYOU_X = 55`, no cypress
should be placed at `|x - BAYOU_X| < CHANNEL_HALF + jitter`. Tree
placement uses Poisson-style rejection sampling with min-distance,
not a hand-typed grid.

### Tree species diversity

A locale's foliage must use multiple species with **randomized scale
0.7–1.4**. Don't paste the same tree builder 26 times. The bayou uses
5 species (bald cypress, water tupelo, live oak, palmetto, dead snag)
with a weighted random selector. Opposite shore uses 3 (cypress,
pine, oak).

### Sign mirroring for two-sided neon

For a sign that reads correctly from both faces, the mirror function
is `lx(local_x) = -local_x * face_sign`. **Both** the negation and
the face_sign multiplication are required — neither alone gives
correct text on both sides.

### Sign neon halos go BEHIND letters

Halo spheres inset toward the panel face (`face_y_off - offset *
face_sign`), never out in front. Halos in front occlude the letters
themselves and look like floating red dots.

### Underline arc geometry

For a "swoosh" underline below the baseline, use parametric points
with `z = baseline - sin(t * π) * dip` — do NOT use an `add_arc`
with a large radius and theta near π/0, which produces an arc that
peaks ABOVE the letters instead of below.

### Build script structure

- Helpers at top: `clear_scene`, `make_box`, `make_cyl`,
  `make_sphere`, `make_torus`, `make_tube_segment`, `make_prism`,
  `make_ramp`, `_finalize_mesh`.
- Constants below helpers: layout positions (`PARKING_X`, `BAYOU_X`,
  `OPPOSITE_X`, `DOCK_Z`, etc.).
- One `build_<region>()` function per logical area.
- `export_glb()` at the bottom using the version-safe RNA probe
  for `export_colors`/`export_normals`, `export_lights=False`,
  `export_cameras=False`.

### Blender export quirks

- `export_apply=True` bakes rotations into mesh vertex positions
  (important — the GLB doesn't carry Blender object rotations).
- `export_colors` and `export_normals` are flags that may or may not
  exist depending on Blender version. Use the RNA probe pattern.
- Cameras are NEVER exported — they hijack Godot's active camera.
- Lights are NEVER exported — set up real `Light3D` nodes in the
  `.tscn` instead.

### Use references, not memory

When modeling something real (boat, bridge, building, vehicle), cite
the reference in a code comment ("modeled after the Belle of
Louisville's hurricane-deck proportions"). Don't guess at numbers.

## Recent lessons

### 2027-01-01 · a room with its street and sky round it flickers: corners kept exact (chapter 5, Ember & Ash)

Andy, after playing it: "Chapter 5 at Ember and Ash is full of flickering textures."

- **The corners of a packed set were rounded to 65,535 steps across the whole set.** Over a room that is a hair. Antonio's office has
  its street and its painted sky round it, 630 metres, so a step was 9.6 mm. Every sheet of paper, pane, rolled plan and coat of plaster
  sank into what it lay on: it flickered when the camera moved, and broke into shards when it didn't. Three corners in four of the small
  things fell together, and 889,000 of the 1,204,000 triangles were thrown away as having no size. What looked like a badly painted,
  melted room was a good painting on a crushed shape.
- **Now a set whose step would be past .3 mm keeps its corners as they are** (`paint_set.py`, `"exact"` in the head; `set_read.py`
  reads both kinds, and every tool goes through it). `python3 tools/splat/set_read.py FILE…` says how coarse a set is, and fails.
  The diner's counter (2.6 mm), the cathedral (1.3 mm) and D'Ambrosio's by day (1.4 mm) are the same fault, smaller.
- **Why no check caught it:** every check looked at one picture at a time, and one picture can't flicker. It looked at clay, depth and
  swing of the shape before it was packed, not of the file the game opens. So: judge the packed file, in the game, and measure flicker:
  `StageFilm … --stills DIR --at .5 --near 1` takes two pictures a pixel apart with nobody moving, `tools/splat/flicker.py DIR` says what
  flips between them. Run it on every shot of a chapter before it goes in.
- **"It looks melted" is a reason to look at the file before repainting anything.**
- **Once the shape was sound, the rest of it was a room painted double.** Fourteen paintings mixed give two of every sheet of paper. `thing_fit.py`, then
  `paint_set.py --things`, as Sam's room had it. A big thing many others lie on (a desk top, a wall behind a chair) wants one whole picture laid on it
  (`--plates`): here the desk's wood is cut from the window sill, the plaster from the wall beside it, and the floor plan he reads is drawn as a floor plan
  (`fixes/v5_new_orleans_office.plates.py`).
- **A thing's plate is as thin as the thing** (`"deep"`): "Desk" is also part of the names Desk_Things and Desk_Chair, and four centimetres put wood on the folders.
- **Who stands where the chair is?** He stood in the visitor's chair through ten lines. `"move"` in the fixes puts the chair somewhere else with its paint.

### 2027-01-01 · Hands and arms: one good pair, a place to look at them, and the basics before any scene

Andy: "starting nailing basic hand and arm movement. get this right. it's never been fixed and never looked right."
Tried out on Quentin Paul in THE HANDS ROOM (`play.sh hands`); tools and how they fit together: `godot/tools/figure/hands/README.md`.

- **A sculpted hand can't be mended, so stop mending it.** Its fingers are grown together and its skin is tied to the bones by guesses; his right
  hand was even a mirrored copy of the left, pulled over the old one. Every chapter had patches for single pictures. One modeled hand, fitted to each
  person in size, build and skin tone, replaces them all.
- **A joint needs a second bone that turns half as far** (knuckles, wrist, elbow). Without it the inside of a bend collapses, however good the paint.
- **Find a grip by the thing's real surface, not by eye.** `grips.py` turns the finger joints and the thing together until the finger pads touch and
  nothing is inside anything. By eye every fix moves the next finger out of place.
- **The thing leads, the hand follows.** A full glass stays level because the glass has the path and the wrist is worked out from it. What is fixed
  (a door handle) gets the hand and is never dragged by it.
- **From the lap to the table: back first, then up, then out.** A straight path goes through the board; a path only pulled back lifts the elbow like a
  wing. Two corners behind the edge, fingers tipped up while they pass, 1.6 s. Leave 20 cm between belly and table edge, or there is no way round it.
- **The hand starts fast and lands softly, the fingers open wider than the thing on the way and close in the last third,** one after the other.
- **Look from the side and from behind while the elbow is out.** Front views hid the rags an older step had left on the coat under both arms.
  `flank.py` takes that piece out and lays an even one across, led by the coat round it, a hair under its edge.
- Check by numbers (`MoveCheck.gd`: hand off its target, fingers inside the board, quickest turns), then look at strips of pictures 0.15 s apart. The
  numbers were clean on moves that looked like a robot's.
- The small menu buttons had pushed SCENE EDITOR and QUIT off the bottom of the screen. Count them when one is added.

### 2027-01-01 · Frasier's second pair of glasses was a glint pulled out to his neck

Andy, playing chapter 0: "Double glasses on Frasier."

- **One pair in the file, two in the game: turn the head before you judge a model.** At rest every view was right. With his head turned, a second arm
  ran from the right lens to below the ear. Play the shot he saw, then hide the figure's surfaces one by one (`set_surface_override_material` with a
  shader that only says `discard`): the one that takes the fault with it is the cause. Six pictures, no guessing.
- **Small hard things on a head belong to the head by name, not by measuring.** `solid_body.py` tells skin, hair and cloth apart by colour and place. The
  sliver of light on his lens is white and lies in front of a face, so 7 of its 24 points were dealt to the neck (`nk1`, `nk2`). Frames and glints are
  put back on `head` last of all now, for every figure (`mend_glasses.py`, called by `solid_body.py`), and `check_character.py` has a line for it.
- **The thread check never saw it.** 7 points are too few for "drawn out into threads". Ask for what must never bend by itself, however small it is.
- **Floating crumbs of the old sculpt.** Cutting a sculpted pair off a face leaves the hinges that stood out from it, 14 triangles a side. They hang on
  nothing and the brush gives each an outline. The same step takes them away.
- **A light line gets a dark outline from the brush.** A glint in the middle of a lens reads as a scratch across the eye in a three-quarter view. It sits
  up by the rim now.
- Everybody else's glasses (Maya, Rick, Mr. Henderson, the man with the phone) are part of the sculpt and go with the skull: measured, no point off it.

### 2027-01-01 · Planned Community chapter 2: nine scenes, five new people, three rooms that have no painting yet

- **A room without a painting can still be a real room.** Andy's Blender set of it (`tools/blender/locales/build_NAME.py`, or the .glb) gives
  every piece; the stuffs come off the paintings of his other rooms, one rule per kind of piece (wall, oak, leather, cloth, paper), baked light
  on top. It is a `.things.bin` and no `.set.bin`: real from every side, and a painting can still go over it later.
- **Look at the bare model of every room, all four walls.** `PlaceProof` showed Jesse's room without its north wall: the pieces were picked by
  the middle of each, and a wall's middle lies outside the room's box. In the finished picture that wall was black and passed for night.
- **Look at the first moment of every shot, not a picture every few seconds.** `StageFilm --stills DIR --at .03 --only 5,6,7` (one act at a time).
  Seven cameras began inside a sign, a cooler door or somebody's hair, and a play-through with a picture every 7 s had shown none of them.
- **A phone or a print in the hand**: camera 15 to 25 cm off, `near` .13 to .17, and `"fine": .45` on the shot, or the brush smears the writing.
- **Night in a painted room**: a set's `"evening"` (`home` box, `dusk`, `gloom`, `lamps`, `all_over` for the walls as well) turns day paint into
  lamplight in the shader. A lamp is switched with the cue `{"lamp": 0, "level": 0, "over": .4}`. Divide a wall's colour by a neutral cell of the
  sheet, never by a dark one, or it goes blue.
- **Night on a real street**: a wing's `"night"`: `sky`, `bulbs` (place, reach, colour) and the windows that are lit. Only a lamp somebody could see
  gets a bulb.
- **Two rooms on one sky**: an upstairs window gets the street that is really there (`"real"`, `"at"`, `"stand"`), by day and by night. A black
  pane is the first thing one sees.
- **A flat thing on the ground asks how high the ground is.** Three photographs lay 7 cm under the concrete strip and showed a white sliver.
  A print lies flat by itself; `tip` stands it up.
- **Somebody seated measures from the seat.** Hands at a car's wheel: [±.205, .745, .655] with the body at the car's floor and `seat` .37; a cup to
  the mouth is 30 cm lower than for somebody who stands.
- **A close look at a telephone**: aim at the telephone (`["sam_you_up", 0, .02, 0]`), not at where the hand was sent; the wrist turns it. Stand the
  camera half a hand in front of her chin, or her hair and collar are cut open by the near plane. A prop that is taken away mid-shot can't be aimed at.
- **Writing on something upright** goes through `_upright()` in Ch2Things.gd: `_words` lies down by itself.
- **A camera beside a pillar, a pole or a raised hand is in it half the time.** Stills at .12, .35, .6 and .9 of every shot find it; stills at .5 do not.
- A figure's extras that only walk past go through `solid_body.py` too: her collar went 7 cm along with a turned head.

### 2027-01-01 · Major Arcana 6 to 9: the Roberts kitchen round Andy's paintings, the Iron Crow, Douglas's room, one ruined quarter

- **Paintings came first: solve every camera against one room.** Andy painted the old kitchen while the new one was being built. Mark the same ten or
  twenty corners in each painting by hand, solve all cameras and the room's measures together (soft loss, the old camera as a prior), and build the set to
  that room. Each painter's picture stands a little beside its spot, so a wall moved to fit one picture alone breaks the next. In the plan: `at` the solved
  camera, `was` the spot it was asked from, `painted_on` the old set's id.
- **`"inside": true` or the room gets bent.** A room with a street out of its window reaches past 100 m, so `is_room` says no and `take`/`redo` pull the
  paint over the set piece by piece. Every indoor plan with a long view needs the word.
- **"taken" and "skip" in fixes/PLACE.json.** A thing one picture drew in another place (a stool, a chest) is painted from one angle only: give its box and
  that angle under "taken"; give the bad corner of a picture under "skip". Look at it with `AngleLook.tscn` and a plan whose "look" is the painted angles.
- **Test on a copy of the real folder.** shoot, redo, set on a copy, then md5 of the originals. "10 of 10 stand" comes before any new angle.
- **One town, one model.** The chalk wall, the ruins and Joanna's house were corners of a whole county. One quarter for all three presets costs 0.8 million
  triangles and every window, doorway and gap looks out on something real. Keep the old metres: markers, verses and crow props stay where they are.
- **A cut in the ground is a wall too.** `deep_ruin.land` returns the cut; `chains` + `brink` hang the bank under it. Start the bank's first row under the
  ground, or the smoothed line leaves a thread of sky at the lip.
- **Plans can bring their own land.** `"add": "land_..."` lays an older landscape over the set. A set built whole must not carry it.
- **Desks moved up leave their markers looking at the legs.** After a rebuild photograph every `shot_insert_*` and aim it again at the thing itself.

### 2027-01-01 · Major Arcana 5: St. Jude's, the Armory Park, Antonio's office rebuilt solid

- **A borrowed kit carries its own town's words.** `deep_gallatin.water_tower` paints HARMONY CREEK on the tank; two Louisiana sets had it until the
  list of mesh names was read. `deep_graustark.unletter("Water_Tower")` takes it off. Read the names in the .glb for `*_Letters` before a set goes out.
- **Build from a clean copy BEFORE the pictures.** `human_sculpt` sits in `tools/blender/locales`, so a builder that imports it works only when that
  folder happens to be on the path. Put both `_BT` and the builder's own folder on `sys.path`.
- **A building stands in a hole, not on the lawn.** `deep_graustark.Town` lays lawn and asphalt under everything; a floor at street level then shows
  grass or flickers. Snap the nearest grid lines to the walls and delete the faces inside (see `street()` in build_new_orleans_office.py).
- **Outer walls need the same windows as the inner ones.** A plain slab for the outside of the warehouse shut all six windows without a word.
- **Take the old shots too.** The chapter's `shot_*` markers were photographed in the new room: the phone its close-up looks for lay under a curled plan.
- **Coverage: let the angles move.** Starting from angles chosen by hand (92.8 %), nudging each in turn and keeping only what sees more reached 97 % in
  70 seconds with no angle added. Keep angle 1 and the beautiful ones fixed.
- **Plaster fallen off brick** is a skin with ragged holes (marching squares on a noise field) 16 mm before real bricks, not a colour: `skin()`.
- **A painting of an earlier, simpler set rarely fits a richer one**, even when it looks right laid over it: St. Jude's angle 1 has 22 % of its outlines
  in place (40 % is the line), nearly all of the loss in trees. `painted_on` keeps it; say so, and offer the repaint.


### 2026-12-31 · chapter 4 in the same office, relit to match the paintings (Major Arcana)

- **Ask the shader what it was given.** Nothing polished had ever shone in the built rooms, however high the lamps in `shine` were set: this
  renderer hands a shader only the first of the four small numbers of `ARRAY_CUSTOM_RGBA8_UNORM`. Paint the number itself on the screen
  (`ALBEDO = vec3(polish, ...)`) before turning a knob a second time. `SplatScene.gd _felt()` sends them as floats for a pack whose header says
  `whole` (`comp.py` writes it now). The rooms packed before that (Elicia's, D'Ambrosio's, the prologue's) keep the look they were passed with;
  to switch one on, set `whole` in its header, divide its `shine` by about twenty and look at every shot again.
- **Dark wood is dark paint and bright glints.** Dante's office was too light for a week because the light was asked to do the varnish's work.
  Take the base down to what the painting has in its shadows, then let the lamps show in it: long along the grain on a wall, round on brass.
- **A thin bead's glint breaks into dots.** Widen the shine by how fast the surface turns within a pixel (`fwidth` of the way it faces).
- **A tail run twice doubles the picture.** `comp.py` cut a room's `build.py` at one spelling of its last line; the office spelled it the other
  way, ran it all, and the paint lay askew of the light. Check the atlas' height after every pack.
- **A door is a loose piece with a hinge** (`R.leaf`, `SplatScene.swing()`), and there has to be somewhere behind it: a few metres of corridor.
- **What he looks at has to be there.** "Below, Friday night was unfolding" showed an empty restaurant, because the guests sat under the sill.
  Work out the steepest line over a sill before seating anybody, and bring the camera to the glass.
- **One place per thing, written down once.** The tray, the glasses, the card and the lighter each have one constant in the shot script; every
  shot says where they are, and a shot that goes on from the last one says nothing.
- **A small thing in a hand is judged at the size of a fist on an ultrawide screen.** Dante's lighter measured well (no gap to the hand) and sat
  inside the fist, the flame coming out of a knuckle. Put the held thing's middle where the fingers end, not where the palm is, try the hold from
  three cameras close up, and point the fingers the way the forearm already goes: a wrist is straight before it is anything else.
- **A prop that is opaque is painted over by the brush.** `ALPHA = 1.0` and `render_priority 3` draw it with the people (`brass.gdshader`, `_case()`).

### 2026-12-31 · chapter 3 in the same dining room, and Dante's office (Major Arcana)

- **Once the room is real, bring the camera in.** Thirty of Nicola's shots had been taken from across the restaurant, because the old
  pictures broke up close. They now stand in the hall with her and move past her. Look at every shot's first and last moment again after a
  set changes: a dozen cameras stood in a chair, a curtain or a post that wasn't there before.
- **Thin things sink.** A curled bill lies on its lowest line, and that hung half a millimetre under the tablecloth: it read as torn in two.
  Lift paper by its own sag, and look at a table top at full size.
- **Ask a script who walks through the furniture.** Table 14 stood half a metre from where the old picture had it, and eight walks went through
  its corner. Lay every walk of the stage file against the list of tables and chairs; no contact sheet shows that reliably.
- **Lettering in the air faces the camera of its own shot.** Words placed once for one shot stood mirrored in the next.
- **A face that looks up at someone standing close needs a target below their eyes**, or the chin goes up and the collar shows all neck.
- **One room, two chapters, one file on one list.** The dining room stands on chapter 2's list only: every list is fetched each time, and
  the same file on two lists with two versions would be fetched back and forth. After a change, look at the other chapter's shots in it too.
- **Dante's office** (`tools/splat/dante_office`, `set.sh off`) borrows the restaurant's chairs and tables by reading them out of that
  builder. The window onto the dining room below looks at a real two-storey restaurant; only the river outside is a picture.
- **Film a face from inside the room it stands in.** A long lens from across the next room gives a flat face on a flat wall. Put the camera 1.2 to 1.5 m away, let it move, and look at its first AND last picture: a camera that starts well can end inside a door post.
- **Count the lamps in a set file.** The renderer gives each figure 8 lamps at most (32 in all). A build script that adds a lamp to a file it also reads back
  had put the same one in 26 times: guests near it glared, with black jaws, and others went dark when their own lamps fell out. Assert that no lamp stands twice.
- **Compare each recording's real length with its page.** One recording that covers two pages needs `voice_part` on both; without it the voice runs past its picture and the next page is silent. `ffprobe` against the summed shot times finds them all in seconds, long before a film does.

### 2026-12-31 · a whole flat and a dining room built out of paintings (Major Arcana, chapter 2)

- **A room is one mesh of flat and round patches, each with its own piece of one picture.** `tools/splat/bungalow` (Elicia's rooms, with the
  kit in `kit.py`) and `tools/splat/dambrosios`. The paintings give the *materials*: straight pieces are cut out, their light taken off
  and quilted into plaster, boards, cloth, wood. Nothing is thrown from a camera, so no angle can break. `set.sh bung|din` does it all.
- **Light is baked on top** (Cycles by bpy, cleaned, packed as paint times light). The same room can be lit again without new paint.
- **What shines is told apart from what is painted**: the set file's `shine` lamps and the pack's gloss give glass, china and varnish a
  highlight that moves with the camera. That movement is most of what makes a room read as real.
- **A held thing is checked by numbers first**: `tools/HoldCheck.tscn` says how far a cup stands off level in a hand. The wrist can't turn
  everywhere, so turn the *hold* about the handle (`hands.json`), not the arm.
- **A hand that moves a thing's part goes with it**: `"on": ["laptop_opens", "lid", [x,y,z]]` in a hand's order.
- **One place for each thing.** Write a table's things down once and give every shot the same spots; most jumps over cuts came from that.
- **Look at every shot at 21:9, first and last moment.** Three cameras stood inside a curtain, a screen or beside a bare pane, and only
  the ultrawide picture showed it.
- **A test film needs 8 pictures a second or more, and the stage's own brake taken off.** Below 7.5 Godot cuts the step short; below 20 the
  stage does it too (`most_step`, so that a hitch never makes anybody jump): shots then hold twice as long as they do in the game and the
  second shot of a line is hardly seen. `StageFilm.gd` takes that off now. `--every 3` draws one picture in three at the true pace.
- **Through somebody's eyes, give the shot a `near`** (0.17), or their own lips and lashes hang before the lens.
- **AUTO-PLAY used to stop for ever on a line that comes by text** (the box is hidden then). `VnAutoPlayProbe.tscn --click 1` reads a chapter
  to its end in about a minute without a screen: run it before every push.

### 2026-12-30 · what the camera comes close to is a thing, not paint (Volume 6's rooms)

- **Paint on a plain block smears as soon as the camera leaves the painting's own spot.** Shelves, plants, plates, framed pictures, a
  desk's books, boots, pillows and a keyboard are modelled, lit inside their room and packed as `NAME.things.bin` beside the
  room's `NAME.set.bin`; the game finds them by itself (`RealThings.gd`). Kit and rooms: `tools/splat/things`. Walls, floors and
  big furniture can stay painted.
- **When a thing becomes real, its painted twin goes.** The room's fix list ("drop") takes the old block and its paint out, and the room is
  baked again. Look at stills only after the bake says it is done, or the old one stands behind the new one.
- **The game's grade darkens and deepens colour.** A thing that looks right in the bare light comes out nearly black. Lift its darks,
  keep the lamp colour near neutral and the tints muted, and judge it in the game only.
- **A small flaw in a painted room is mended in place** (`things/mset.py`), not by a new bake.
- **A new street of an old place uses that place's own model.** Gallatin Avenue had one already; the paintings give the surfaces.
- **A risen sun is baked by itself.** The dawn's light can't be turned up into morning.
- **3.2 million triangles at the heaviest spot run fine on Andy's Steam Machine** at 3440 x 1440 (he ran it, 2026-12-29). That is the budget.
- **Every test scene joins the group "trip_local"**, or the psychedelic layer lies over it and the test shows colours the set doesn't have.
- **People are judged as moving pictures**, at 20 pictures a second (`StageFilm.gd` caps its step there; fewer gives a wrong pace).

### 2026-12-28 · a painting thrown at a set from a camera is a cut-out with extra steps (Meadowlark Circle)

Andy, on the ultrawide street: "that's not 3D, that's still faking it 2D. … I am being explicit. Don't do this ever again. … You have the mostly built set in 3D. Why isn't that being dressed up with splats and the art?"

- **RULE: no picture is projected from a camera onto a set.** It looks right from one spot, so every shot ends up standing on that spot (the fourteen street shots moved 0.4 to 2.6 m). A place is dressed once, in itself: each wall, roof, lawn and car gets its own surface, and the camera goes where it likes.
- **Look at the bare set first.** The street's model already had porches, windows, mailboxes, cars and the tower; the paint was hiding them.
- **What the paintings give is colour, light and surface.** His greens go into the leaves and the grass, his brick and lit rooms into the surfaces, his skies into the one flat thing there is, the sky. The street picture is what the finished frame is held against.
- **Three proofs before anybody writes "real 3D":** the bare model of the shot, a picture of how far everything is, and one long move (ten meters and forty degrees or more) looked at as moving pictures at full size. They go out with the clip.
- **Light is reckoned once in the real shape** and kept in the corners of the mesh (`tools/splat/real/bake.py`): the dawn and the lamps apart. Small bright lamp glass makes blotches; a true point light in its place does not.
- **Leaves and grass as small solid splats**, 16 bytes each, in blocks. Far blocks show a part of them, each a little larger, shrinking away and never blinking (`grown()`).
- **A wet road is a mirror of the place**, laid at the road's height. A drive that lies higher needs its own shift, or cars hover over their reflections.
- **Water covers, it does not glow.** Drops that add their light to the picture burn like sparks where many lie over each other (`life_spray`); drops in the color of the sky they show stay water (`real_spray`).
- **Water starts at the head.** A sprinkler's stream takes the nozzle from the head in the set by its name; no head, no water. Never type its place in.
- **What the camera passes within three meters is drawn again**, in the same place and outline (`fine_car.py`): cars, pickups, mailboxes. A box is fine at twenty meters and a toy at two.
- **Film a few pictures up close at full size before the whole take.** A first take of 713 pictures was thrown away for water, a pickup and a mailbox that a dozen stills would have shown.
- **Paint goes on by surface, true from every side.** Each brick, slate and board has its own number and takes one of the tones out of his painting by it.
- **No pattern finer than a dot of the screen.** Grain, dew and joints pick their size by how much ground one dot covers, or they crawl as the camera moves. Check it in moving pictures, never in a still.
- **Far off, fewer triangles; numbers and plates stay whole.** Three lists of triangles a block, picked by distance, took a picture from about ten million triangles to three.

### 2026-12-29 · a real place in the game (Volume 6's opening)

Andy: "I would rather they be in the game." and "I want to do my own looking in the game".

- **One place, loaded once, shared by every shot.** A dissolve needs two views, and two copies of a street are too much for any
  machine. The two views take turns drawing one world, each with its own light and water (`PlaceOpening.gd`, shots with `"real": true`).
- **A room can open onto the real place.** A shot's wing says `{"real": "street"}`; it loads while the lines before it are read and is let
  go when the shot is over. A flat view out of a window with the camera close to it is a cut-out, however good the painting.
- **Close both ends of the land.** A shot looks one way; a reader who walks looks every way. Meadowlark ended in a black edge to the
  west until woods stood there. Turn once all round at each end of where one may walk.
- **Let him look around.** J on a line of the opening walks the street (keys and mouse or a gamepad); the story waits, and houses and
  the edges of the walk hold him back. Every later place built this way gets the same.
- **Heavy places come with a lighter setting**, the one already in Settings (3D DETAIL), and a small test that says how fast it runs
  (`play.sh speed`). Only his machine can say; a machine without a graphics card can't.
- **At ultrawide a close shot sees cords, chins and sleeves** that normal widescreen leaves out. Play every close-up at 3440 x 1440.
- **Test from a clean copy**: a fresh clone, with only what the lists fetch from the Drive. A file missing from a list never shows on the
  machine that made it.

### 2026-12-29 · one house plan for a street, and a check that feels every house (Meadowlark Circle)

Andy, on the dressed street: "The biggest issue is that the garages aren't lining up with driveway, sidewalks with front doors and the entry roof isn't covering the front door all the time. They're all irregular."

- **RULE: a street has one house plan, and every house on it is built from that.** Houses may be mirrored, turned and varied inside the plan, never moved about piece by piece. Meadowlark's is `tools/splat/real/plan.py`; the water tower's street and every later one get theirs the same way, before any paint.
- **The plan's lines.** The garage door is as wide as a car needs, on the middle of its own drive. The drive is as wide as the door in its frame, at the door's level, and runs straight through a cut in the curb. Every front door has a walk that comes from the street, and no walk or drive leads to a blank wall. The entry roof covers the door, its slab and its step; its posts are clear of the door, the garage and the car. The slab ends before the drive. A car stands in line with its garage. Mailboxes, lamps, bushes and sprinkler heads stay off drives and walks.
- **The check feels the finished set, not the plan** (`check_plan.py`): rays from the front, from above and from below, house by house, both sides and the far end. One house off stops the build. `check_check.py` makes eight faults on purpose and wants each one named; run it whenever the check changes.
- **Draw the street from above out of the measurements** (`plan_draw.py`) and look at it. The first drawing showed a sidewalk laid straight across the road, which no measurement had asked about. Then look at every house from the front.
- **Fix the cause, not each house.** The first repair moved doors and garages on six houses and left fourteen; the street still read as irregular.
- **Walk and drive are one pour.** Andy: "the strips between sidewalk and driveway are usually just all concrete." From the front step to the garage and out to the street it is concrete, with a joint where the drive begins. No grass strip between them, on any street; the check fails on one.
- **One plan is not one house.** Andy, on the lined-up street: "It's good." Then: "Mirror some houses", "Maybe a few more outdoor props to make them not as copy paste." and "plants add individuality, even in a planned community." So every street gets all three, inside the plan.
- **Mirror the whole house, not its parts.** `FLIPPED` in `plan.py` turns the house's own axis round; garage, drive, curb cut, walk, door, roof, lamps, mailbox and car follow, and the check needs no second set of rules. Lettering, plates and bicycles are drawn after the turn, so nothing reads backwards. Not every other one. Houses his painted angles show stay as painted; a drive never lands on a street lamp, an oak or a sprinkler.
- **A tree the camera passes gets a skeleton, not a bundle of tubes.** Andy paints his oaks with a leaning trunk, a spread foot, a low uneven fork and limbs that bend and part again. `oak()` in `leaf.py` splits the clumps of leaves in two, uneven shares, over and over, and lets each branch start inside the wood it comes from, as thick as it. Look at the bare wood before the leaves go on. Where a branch leaves the trunk, let it begin thinner than the bark over it and reach full width before the trunk draws in; the other way round leaves a ledge or a waist. Corners buried in other wood are lit black, so give them the light of the bark around them that faces the same way, then check that trunk at full size.
- **Look at the take at full size before calling it done.** Small pictures hid bare brick inside lit windows (a house is an empty shell: give the inside of its walls plaster and lamplight), a dark gap beside the window frames (turn painted boards in from the casing to the sash), stepped numbers on a mailbox the camera passes at half a meter (draw them as thin rows, not squares), door lines that sank into a car's side, and cars that seemed to float (the ground net under a parked car has to be fine enough to hold its shadow, and wet concrete in shadow must reflect less).
- **Planting carries most of the difference, things the rest.** `yards.py` says for every house who lives there, what grows, what stands about, how the lawn is kept, the door's color and whether somebody left the light on. Two or three things to a yard, no two neighbors alike, and the check compares them. Real plants of the place and the month (Texas, early June), leaves as splats on real stems.
- **Rooms have a check of their own:** `tools/PlaceProof.tscn` takes the three proofs of any staged room.

### 2026-12-27 · a body that passes on the grey floor can still tear in its room (Graciela, Mr. Henderson, Maya, Ben, Sam)

- **Test the poses the scenes use.** `scene_poses.py` plays every beat of a staged chapter without its set and measures each person in it. Eighteen people had passed 23 made-up poses; five still showed faults in the prologue, all from behind or with the head up.
- **Look from behind, hands out, old and new side by side.** Numbers missed what a page of pictures showed at once: a rule that mended one man's shirt left half a sleeve hanging on six others, and grey patches on a plaid one. Whoever changes `solid_body.py` looks at all of them again.
- **A cardigan over the arms is one sheet, not two sleeves.** With no groove between back and arm it stays whole and only the forearm is cut free (`drape`).
- **Loose sleeve or coat front? No number tells.** `hard_poses.py` finds the cloth ("sheet"), somebody looks, and the answer is written in `SLEEVES`.
- **Hair on a shoulder is hair.** By colour and by what it hangs from, not by how near the shirt is.
- **The shadow painted in the crease of a collar belongs to the collar.** On the neck it turns with the head and reads as torn scraps (`ledges`).
- **A hand sculpted on a thigh leaves its print in the paint** (`handprint`); but beige slacks and a flowered dress are no print.

### 2026-12-27 · one step makes a body solid, and it is judged by what people do (Dante, then seventeen others)

Andy: "when characters lean their heads down to look at something, their jaws/necks collapse", "Fix one character first then apply it
to others. Don't keep solving the same problem over and over."

- **A check that never looks down finds nothing.** Every one of these bodies had passed `check_character.py`: it turned heads left and
  right and asked whether the chin came along. Put the fault itself into the check before mending it. `hard_poses.py` has 23 poses now;
  it fails the old Dante on jaw, collar and seams and passes the new one.
- **The cause was one crease.** `neck` and `head` sit 6 cm apart right under the chin, so all of a look down folded there. A neck
  bends from the collar to between the ears: four small bones (`nk1` to `nk4`), the skin stretched evenly between chest and skull.
  Moving the crease about for each figure (`fix_neck.py`) could never end.
- **Measure the figure, don't type numbers for it.** Chin, throat, collar, hair and arms are found from shape and colour. When a figure
  came out wrong, the rule was wrong for all of them: the man with the phone lost his shirt because pale blue was a small part of his clothes.
- **A sculpt is one skin.** Arms are grown to ribs, hands to hips, trouser legs to each other. Cut along a smooth line, close both
  sides, let the hold change over a hand's breadth. Only what starts at the shoes is two legs; an apron or a coat hem is one cloth.
- **Points on the same spot need the same bones**, or a seam opens where nothing looks wrong at rest. A grid of rounded places misses
  some of them; ask for the neighbours within a hundredth of a millimetre instead.
- **Cloth moves with the chest, hair with the head, and a gap shows a neck.** Collar paint that got onto the neck or onto the wrapped
  face shows as soon as he turns: it gets plain skin. A plain neck under the skin fills what still opens.
- **Look for a second hand on the same body.** The stranger's sleeves were right in the file and wrong in the game, because
  `resources/figures/*.skin.json` laid older weights over them (`Fingers.gd`). Solid bodies skip that part.
- **Judge pictures of the final bodies, all poses, every time the step changes.** Three "small" repairs each broke somebody else.
- **Then watch them move.** A piece of jacket that rises stiffly with a hand is no torn skin, so no number saw it; the clip did. What
  hangs beside an arm (a strap, a hem at the wrist) is the coat's; what runs along the hand is held and stays.
- **Write the file once more at the end.** Every step had laid new lists beside the old ones: 1.3 GB for eighteen people, 244 MB without them.
- **The people have one list on the Drive, `tools/splat/files/people.json`.** They walk through several chapters; a chapter's own list
  leaves them out. A new version goes up under chapter-files/people/ and its line changes there, nowhere else.
  Every file lies at chapter-files/SCENE/ plus its WHOLE place under godot/ (assets/3d/splats/NAME.part1): laid loose in the scene's folder
  they are never found, and the chapter quietly plays the old way. Lay them out in a folder just so and run `chapter_files.py --from DIR` in a fresh copy
  before the push (chapter 6, 2027-01-02).
- New order for a figure: `rig_body.py` or `adopt_rig.py`, `soft_joints.py`, `solid_body.py`, `check_character.py`. The Studio does all of it.

### 2026-12-26 · no cut-outs: the paint goes on the real set, thing by thing (Volume 6's prologue)

Andy, after playing it: "Still disappointed we are not painting the 3d sets with the splats and art. I don't like the cut out on
planes look at all." / "I asked not to." / "Keep the vibe and direction but stop cheating." He had said it on December 23 too.

- **RULE: no painting is cut into layers and stood up behind the actors.** Not as sheets, not as relief, not under another name.
  Every painted angle goes on the shape of the real set (`paint_set.py`), as chapters 0 and 1 do. If a room can't be shown that
  way yet, say what is missing (an angle, a hole in the set).
- **Why the prologue left that road, and why it needn't have.** One bend for a whole painting put each thing back in its place and
  made frames and roofs wavy. A painter shifts the poster ten pixels one way and the lamp eight the other. So each thing is
  lined up by itself now, in every painting, with one flat move (`thing_fit.py`): a straight frame stays straight.
- **One painting leads on each thing.** Four paintings of one quilt are four quilts; mixed they are a patchwork. The one that
  shows most of it gives the paint, and the next only fills what that one doesn't see.
- **A thing's rim takes its paint from just inside the rim**, and a wall takes none from close beside a thing.
- **Find out who painted what.** `paint_set.py --who` gives every painting one flat colour. A smear on a wall is then a green patch in
  a red wall: that painting is told to stay off that thing (`"not"`), or another one is told to lead (`"lead"`).
- **A floor, a rug, a wall is laid flat and made whole first** (`tools/splat/plate.py`). Sixteen paintings of Sam's room had wood on
  some floors and carpet on others, and a chair a hand away from the set's: all their legs lay on the carpet as shreds. One
  painting leads, everything that isn't floor is cut out with room to spare, and what nobody shows grows from the clean part.
  Tiles are moved by whole tiles, so the joints stay straight.
- **Then line up the edges by colour** (`rims.py`). After `thing_fit.py` an outline can still sit ten to forty pixels beside the
  painted lamp, and the lamp wears a pale rim of wall. The outline is laid on what is really painted there, and the last few
  pixels that show wall or floor are given back. Only those: a deeper cut tore the bedding to shreds.
- **Bedding, a poster, a plaid: one clean painting laid on whole**, never the best pixel of several.
- **Check the set for gaps the paint can't hide.** Sam's headboard stood thirty centimetres wider than her bed's rails. No cut-out
  ever showed it; the first camera over the bed did. Look at each joint once before painting (`"move"` in the fixes closes one).
- **Compare with the version before, side by side, full size.** Alone, the new room looked fine; beside the old one the nightstand
  had lost its handles.
- **What no painting shows still needs to be something.** The back of a pillow, the inside of a window frame, a bed's rail under the
  blanket: they wear the room's own cloth or wood, taken from where it is painted well (`"onto"`). Left alone they go black.
- **A close-up on a thing is the thing.** The photograph coming up in its tray was still one painting in layers, its sides mirrored for
  ultrawide. Now it is a sheet in the set's own tray that develops by itself (`StagePrint.gd`), and the camera comes down to it.
- **A window is a real frame with the street behind it.** Leave the glass out of the bake (six paintings show six streets on it),
  and let `StageOutlook` put one street outside, wide enough for the whole screen.
- **Look at ultrawide, full size, off the painters' spots.** "The prologue doesn't work on the steam machine in ultrawide. All
  the seams show." / "I couldn't see it in the small vids." Every check had been at 1280 x 720, from where the painting was made:
  the one size and the one spot where a cut-out looks right. `StageFilm.gd -- --screen ultrawide` films at 3440 x 1440.
- **A picture made wider is carried on, never mirrored.** A mirror shows at once in clouds, driveways and cars. Use another part of
  the same picture, let the kerbs meet, and keep one lamp, one car and one sun.
- **A tree's crown lets the sky through.** The set's crown is rounder than the painted one, so sky was painted on it and drew a pale
  ring round every tree. The game now leaves out the sky on a crown (`"as_painted"` in the street's fixes).
- **(Overruled two days later for every outdoor place: see 2026-12-28 above. No painting is laid on a street from a camera, for one shot
  or for all; the next lines on streets, far rows and skies are kept as the record.)**
- **Outside is the same, laid once for every shot** (`lay_paint.py --shots`, then `pack_place.py`). A shot lists the places its camera
  passes, wide enough for ultrawide, which painting leads and which may fill in. In a scene with people the shot names it as its
  wing: `{"laid": [place, shot]}`. A room, by contrast, is painted once for all its cameras (`paint_set.py`).
- **A camera that isn't where a painter stood gets the cleaned sky** (`"sky_whole": false`). With the whole painting as its sky, the
  water tower stood in the van's windscreen twice: once as a shape, once in the sky.
- **Letters come from one painting only.** Two paintings of a tower write HARMONY CREEEFK where they meet. The others lend everything
  but the tower (`"lends"`).
- **Seat people in the set's own car.** Ackerly's cab stood three metres beside the van that the street shows, and nobody could see it
  while the street was a picture. His cab, his seat and its cameras moved by one step into the real van, its glass taken out.
- **A camera behind a desk's screen** looks through it: `"clear": [[box]]` on the shot lifts it out of the way for that shot.
- **A leg, a hem, a board that no painting shows cleanly wears a material**: a plate with `"onto"` takes a clean stretch of the same
  wood, cloth or wall boards from the painting that sees it straight on and runs it along the grain. Keep its light near what is next
  to it, and stop it where the painted part is good; whole legs in one bright grain look new.
- **What is outside a window comes from the painting that stands at the glass** (`outlook.py`, `--turn 1.5` for a west window; `"turn"`
  and `"cut"` in the set's `"outlook"`). The set's own yard, painted from inside, is slivers.
- **A thing in somebody's hand is not on the counter too**: `"clear"` the set's jug while the prop's jug pours.
- **A far row of houses is the painting's, not the set's.** From one shot's spot the built houses across the street stood a few
  steps beside the painted ones, and both showed in stripes; the ground behind them caught paint at a grazing angle. Name them
  `"gone"` for that shot and let the leading painting, whole on the sky (`"sky_whole": true`), show them. Same for the view out of a
  van's side window. Only for what stays about forty metres off and what the camera never passes.
- **Look at the props when lines are clicked through fast.** A phone swapped five seconds into a line was swapped by nobody when the
  reader went on after two, and Sam had two. The next line says again what is in the hand, at 0 seconds.
- **Quiet dark walls**: 5 and 6 bits a colour round a plain wall into greenish and reddish patches. `bc1()` tries three pairs of ends
  and weighs each little square's mean; rebake a room once to have it.
- **Write down the numbers of a good fit.** Millers' kitchen, Pit Stop and Gallatin Avenue line up within a few pixels as they are,
  because their paintings were made over the set's own pictures. Rooms painted freely need every step above.
- **Take a thin thing out thinly.** A wide hole cut round a streetlamp beside the sun was filled with a second sun (`"thin"`).
- **An ultrawide sees past the paintings outside too.** A shot takes `"wide": {"turn", "lens"}`: a small turn and a slightly
  longer lens that only work on a wide screen. At normal widescreen nothing changes.

### 2026-12-26 · staging: the camera, hands, and what repeats

- **The camera travels.** Andy: "It looks like only still shots often, which I don't like. I like depth and motion and using the
  space." Something near passes in front of something far in most shots, and no two shots in a row stand alike.
- **Hands are looked at full size, in motion, across the cut.** What went wrong most: a thumb over the words on a phone, a pen
  through a thumb, fingers through a jaw, a body sunk into a bed. A still hides all four.
- **Between lines people do something small**: a hand to the forehead, a turn to the window. Turn a head less far than seems
  right, or the neck shows its seam.
- **A second phone, pen or cup** appears when the painting has one and the actor holds another. Take the painted one out.
- **Lines that share one recording** each say their own part of it (`voice_part`).
- **What a chapter needs beside its code goes to the Drive** (paint, figures, small sounds), listed in
  `tools/splat/files/SCENE.json`; a machine without the sounds would have been silent.

### 2026-12-25 · counters and signs

- **A clerk's back is to a wall.** Andy: "clerks never have their backs and the register exposed to the whole of the store". The
  Gas & Go's and The Bindery's counters were turned. Check it before a shop is painted.
- **A sign's panel has its picture's shape.** The game never stretches a picture, so a panel of another shape shows only the middle
  band and cuts letters off. Thirteen signs in six shops had lost some. Compare the two shapes when a sign is built.

### 2026-12-25 · a set that will be painted is judged by its pale shape (Volume 6's prologue)

- **Look at the clay, not the colours.** The painter gets the set as pale shapes with a breath of tint. What only colour told apart
  (a quilt that is an oval cushion, a door drawn on a wall, a window onto a dark strip) comes back as something else each time.
- **Cloth is dropped, not modelled.** Blender's cloth solver runs once on each machine (`deep_ramos_cloth.py`, into `cloth_made/`,
  which git ignores); the build reads the points from there. Whatever lies under a cover must stand clear of it: a fitted sheet 5 cm wider than the solver's mattress cut
  through the blanket. `deep_ramos.bare()` leaves out what a cover hides.
- **Something past every opening.** A door stands ajar on a hall that is there; a window has a yard, a fence, a street and a wood.
- **A part's name picks its surface** (SurfaceKit): `Door_Robe` came out as wood. The last noun of the name is the material's.
- **Once a set is painted, the painting is the target** (Andy: "I've already built the seven or so prologue sets"). A deeper set
  is built round the pictures that exist: keep every painted camera first in the plan, name the earlier set in `"painted_on"`, lay
  the paintings on with `paint_set.py`, and move the furniture to meet the paint, not the paint to meet the furniture. New angles
  go after the painted ones and only fill what those leave open. What one painting got wrong (a second water tower in the sky, a
  branch of no tree) is mended for nothing in `fixes/<place>.json`: `"skip"` (paint used nowhere), `"sky"` (sky from beside it).
- **Measure from where the game looks**, not from the angles: void 0, what no angle saw under 6 %, no patch without a mark wider
  than a sixth of the picture.
- **One thing, one wall, in the words too.** A list of the room's things in a prompt makes every angle paint them all again.

### 2026-12-22 · a round wall is turned slabs, and a door is drawn on the faces people see (round 6 camera pass)

- **A ring of axis-aligned boxes is not a wall.** bayou_lighthouse built its
  round tower from 16 slabs placed round a circle but never turned: N and S
  read as wall, E and W were 20 cm fins edge-on with sky between them, and
  the window sat inside a slab. A curved wall is `make_rot_box` slabs at the
  polygon's apothem, yawed to the tangent (`face_yaw`), each as long as the
  OUTER face's side plus 1 cm, so neighbours overlap inside the wall and the
  spare end hides behind the next slab's room face. Centre side k at
  k * 360/N so the compass sides are flat: things hang on a FACE
  (`on_face(deg, lat, out, z)`), never on an x/y guessed from the old boxes.
- **Turning the wall moves everything hung on it.** The clock, calendar,
  life ring and coats were all placed against the old slabs' faces; each was
  re-seated on a named side. A prop placed against a wall must be re-derived
  when the wall changes, and a closed ring exposes what stood outside it (the
  kerosene heater was at r 2.8, outside the 2.4 m tower).
- **A door inside the wall shows from neither side.** roberts_house's front
  and back doors and ember_ash_office's alley door sat in the wall's
  thickness (the room face coplanar with the wall's, the storm door and the
  knob behind the siding). With no cut opening, a door is a leaf on EACH face
  people see — room side proud of the wall face, street side on the siding's
  outer face — with the storm/screen door, knob and mat outside that. Where
  the wall is cut (lighthouse, mixing glass front), the frame lines the
  reveal and the leaf sits a few cm back from the room face.
- **A hatch painted on a ceiling hides what it opens onto.** The lens hatch
  was a dark square under a solid slab, so the lens above could never be
  seen, and a full-turn spiral stair put a tread right under it. The ceiling
  is four slabs round a real hole, and the stair turns 240 deg so its top
  tread stops beside the hatch with open air beneath it.
- **A thin sign is thin in the axis of the wall's normal.** Neon_Open_Letters
  was (0.005, 0.60, 0.18) on a north wall: a 60 cm plate standing out of
  it. For an X-running wall the size is (width, depth, height).
- **A dark end of a room needs a fixture first.** The mixing glass's south
  end and the ember alley had no lit fixture in view; the light that existed
  (the alley lamp) sat inside the brick. Each got a visible fixture (brass
  sconce; gooseneck over the door) with its practical at the bulb, named
  `<Fixture>_Practical` / `Prac_<Fixture>` so the pair greps together.

### 2026-12-22 · Godot 4.6 cannot read a JPEG with Blender's ICC profile (pass 825)

- The Steam Machine's Blender writes an APP2 "ICC_PROFILE" segment into every
  JPEG (glTF export, save_render). Godot 4.6 refuses those files outright: a
  GLB's colour map it cannot decode is NO colour map, and the model plays white;
  a picture file it cannot decode never imports (`valid=false`). The Hero Studio
  GLB viewer (a browser) reads them fine, so the model looks right everywhere
  but in the game. A PIL JPEG with an sRGB profile decodes — test the files
  Godot actually gets, in Godot, not a stand-in.
- The cloud's Blender (the bpy module) does not write the profile, so every
  test of the slim step here passed. When the user's machine and the test bench
  disagree, compare the bytes the user's machine produced (its commits).
- Dropping the segment is lossless (the scan is untouched): jpeg_clean.py, run
  by slim_model.py, the picture installer and play.sh's `maps`.

### 2026-12-22 · Godot extracts a model's maps ONCE — the pipeline keeps them the model's own (pass 823)

- With `gltf/embedded_image_handling=1` (extract), Godot writes each picture a
  GLB carries beside it as `<stem>_<image name>.jpg` and paints the model with
  THAT file. On a later import it overwrites the file only when the file's
  .import has `generator_parameters={"md5": …}` and the md5 differs. A .import
  with no md5 — every one this pipeline wrote, every one Godot writes for a
  picture that came by drive-pull — means "not from a glTF, do not touch": the
  map is never replaced. Re-cuts, re-makes and pulls all kept their first maps.
- So the model on disk can be right (Hero Studio's GLB viewer shows it right:
  it reads the GLB) while the game is wrong. Check the extracted file's bytes
  against the GLB's embedded bytes (`model_doctor.py`), not the GLB alone.
- The fix lives in the pipeline, not in Godot's md5 logic: `sync_model_maps`
  writes the GLB's own bytes to each map file whenever they differ; the
  pipeline's .import keeps the uid and carries an md5 entry so Godot's own path
  works too. play.sh runs the sync before every game.
- `--import` once is not always enough: a pass that re-imported four maps left
  the GLB for the next pass. Import twice when models changed.

### 2026-12-20 · a budget cut must be bounded by shape, not by triangles (pass 816)

- A decimate asked for a triangle count takes them from wherever it can. With
  the UV seams locked (needed: an unlocked cut of an unwelded Meshy mesh
  tears, a welded one smears the texture across islands), the only places it
  CAN cut on a character are the few big islands — the face. The cut crushed
  every face in the cast while the triangle count read "in budget".
- Cut to an error bound (the deepest cut within a distance of the original,
  measured both ways) and let the budget be a target. Measure what the user
  sees — shape, texture coordinates, normals — on a stand-in model before a
  change to the cut ships (`slim_model_test.py`).
- Any topology change (decimate, remesh) drops custom normals: copy them back
  from the original, or every UV island border shows as a crease.

### 2026-12-20 · read the vendor's new output before adopting it (pass 811)

- Meshy 7.5's "game-ready low-poly copy" came back, for a prop, at 3.6x the
  triangles of the budget remesh and with no colour map. The marketing line
  ("2 % of the faces") is relative to its own multi-million-face full model,
  not to a game budget. The test report (`meshy_tests/<slug>.json`: faces,
  texture slots, bounds of every version) settled it in one read.
- A denser generator breaks the downstream cut: 7.5's 1-3M-triangle
  characters are mostly UV-seam vertices, and the seam-locked cut keeps 17 of
  23 over the hero budget. Budget at generation (remesh) instead of hoping
  the cut copes.

### 2026-12-20 · pin the generator's model; do not trust "latest" (pass 808)

- The Meshy calls sent no `ai_model`, so every model came from whatever the
  server called `latest` that week — and Meshy's own pages disagreed on what
  that was. A pipeline pins the model it means (`defaults.meshy_ai_model` in
  the roster, now `meshy-7.5`) and falls back to the server's choice only when
  the pin is refused, saying so in the log.
- A vendor's new output (7.5's one-pass low-poly copy: UVs + baked normal map,
  no colour texture) gets ONE test model read in Godot before it becomes a
  default. The user makes the test; we read the GLB.

### 2026-12-18 · StaticMerge's material key clamped the colour (pass 767)

- `Color.to_html()` is 8-bit: albedo 2.25 and 1.0 both read "ffffff". Any
  material whose albedo is raised past 1 (a preset recolour, a surface-kit
  compensation) keyed as white and merged into the white parts' chunk, which
  draws with ONE material — the first one's. Key materials by value.
- A thin part (a 2 cm rail, a wire) is inked black by the VN painter whatever
  its colour; size what the text names so it reads (a handrail is 3.4 cm).

### 2026-12-01 · join parts only where the load-time merge cannot (passes 489-492)

**What happened.** The courtroom's twelve seated figures (about 25 parts
each) took the room from 158 to 1,499 draw calls, with pass 487's three
shadowed window suns. Unshadowing the suns gave 862. Joining each figure
into one mesh (`join_prefix`) gave 584. The same join written into
`_props/figures.py` for every set measured NO change in nine other rooms
(Little League, Tulsa, Pasadena, the cab, the gas station, Foxhole …),
so it was reverted. StaticMerge (scripts/StaticMerge.gd) already folds a
figure's parts in with same-material neighbours at load. It cannot do
that where a cell holds more lamps than the renderer lights per object,
and the courtroom's pendants plus window suns are such a cell.

**The rules.**
- Measure (`perf_gate.py <room>`) before and after any join. Join where
  the room is lamp-crowded (the courtroom, Foxhole); elsewhere the merge
  already did it.
- A shadowed light costs a shadow pass over everything in its reach. In a
  furnished room, prefer unshadowed fill unless the shadow is the point
  (the mullions of a sun shaft).
- The baselines drift: today every room measured +28 to +60 over its
  recorded number whether or not it was touched. Compare against a
  measurement taken the same day, and re-baseline only rooms you changed.

### 2026-11-15 · a scale parameter scales every term, including the ones you divide by (pass 408)

**What happened.** The cabin's bowl helper takes `s` (the substrate-bowl
is Marit's at 0.62). The new spiral computed the body's radius at a
height as `(0.058 + 0.057 * h / 0.096) * s`, with `h` already scaled. At
s = 1 that is right. At 0.62 the spiral and its six figures ran inside the
small bowl's wall, and the render showed a plain bowl. No gate fires on a
part buried inside its own assembly.

**The rule.** In a helper with a scale, write every length in the
formula with `* s`, denominators too (`h / (0.096 * s)`). Then read one
scaled copy from the recorder: compare the added part's bbox with the
body's (`Bowl_Substrate_Spiral` h 0.055 against `_Body` 0.071 gave it
away). Detail that must read at any size (a carved line, a relief) gets a
floor (`max(s, 0.85)`), not the full scale.

### 2026-11-15 · name the SURFACE, and measure small things from it (pass 386)
- `top = 0.95`, `desk_top_z`, `TABLE_TOP_Z`, `floor_z=5.02`: in a third
  of the sets the constant a prop is placed from is the slab's centre or
  underside. Define the surface where the slab is made
  (`surf = centre_z + thickness / 2`) and place from that; a helper that
  takes `floor_z` wants the floor's TOP.
- A flat thing's centre is `surf + its_thickness / 2`, plus half a
  millimetre so it does not share the plane. A drop-in sink's rim stands
  1.5 mm proud of its counter.
- A rail round a table, a rim round a pot: a RING (`make_lathe` with a
  four-point profile), never a disc.
- Reusing another builder's kit in a room with a carpet (or a deck, or
  a porch): lift the whole kit by that floor's thickness.

### 2026-11-14 · a cap chosen for rooms was costing the towns five times their draw calls (pass 382)
- StaticMerge's cell grows with the set but was capped at 12 m — set
  when the biggest sets were a block wide. Measure before trusting a
  constant: PerfProbe with `MM_MERGE_CELL_MAX=<m>` at several values,
  draw calls AND triangles. Culling "staying useful" was worth 8 % of the
  triangles; the calls were worth 5×.
- To claim "the picture is the same", render both ways and diff — and
  render the same way TWICE first. The post stack animates (grain,
  water); two runs at one setting differ in 8–12 % of pixels. A diff is
  only evidence against that floor.
- `perf_gate.py --update` records and does not judge: after a change
  meant to lower counts, diff the baseline file and read every room
  that went UP.

### 2026-11-14 · winding is settled at the export, once, for every closed shell (pass 379)
- Do not reason about winding in a helper. `turn_closed_meshes_outward()`
  (`_props.geometry`) runs before every export and before `join_prefix`:
  each closed shell is made to agree with itself and then turned outward
  by its signed volume. A new builder that exports on its own must call
  it (see the eleven that do); the shared `export_glb` already does.
- What it does not touch: open sheets, planes, anything with an edge used
  once or three times. A wall quad or a ground plane is still wound by
  whoever made it — face it at the camera.
- Opt out with the custom property `inward` on the object, for a shell
  that really is meant to be seen from inside. None exists today: rooms
  are slabs, the sky is not a mesh, glass is drawn two-sided.
- `_fix_winding(verts, faces, center)` is still there for open shapes. For
  a closed one it is right only when `center` is inside every face's
  plane — not for an L, an arch, a sagging tube or a fern.
- A count held under a baseline had 841; the real number was 3,963. When a
  gate says "N known, don't add more", list the N and read what the rule
  that counts them cannot see.

### 2026-11-14 · a lofted closed mesh is wound by its basis; measure the volume, don't reason about it (pass 377)
- `human_sculpt` lofts a torso and a skull as rings round an axis from a
  (side, forward) pair that the figure's `facing` picks. Which way the
  quads face depends on that pair's handedness, and for every facing in
  use they faced inward: 75 people across three sets were drawn by the
  inner far side of their own chest and head. Nobody saw it as "inside
  out" — it read as figures that were dark on the sunny side.
- Do not fix this by swapping the index order in the loop (right for one
  facing, wrong for a mirrored one). Finish every closed part through a
  check: `_wound_outward(verts, faces)` sums the signed volume and
  reverses the faces when it is negative. Use it for any new lofted or
  capped mesh.
- `winding_audit` reads the GLBs, so it is only as current as the last
  rebuild, and its baseline had recorded these as normal for months. A
  ceiling that only stops things getting worse is not a statement that
  what is under it is right: `--list <set>` and read the names.

### 2026-11-14 · a crowd is one mesh a person, and its room is measured before it is called built (pass 375)
- `_props.figures` makes a person from thirteen parts. Where few lamps
  reach (the Tome's alley) StaticMerge folds them at load; in a venue with
  twenty lamps it cannot (a chunk may not take more lamps than the
  renderer lights per object), and a hundred people were 2,650 draw calls.
  Join each figure at build: `join_prefix("<prefix>")` after the figure is
  made (it keeps the view tag and the vertex colours; under the audit
  stubs it does nothing, so the gates still see every part).
- Run `perf_gate.py <room>` after any pass that adds hundreds of parts,
  BEFORE `--update`. `--update` records; it does not judge. If the number
  is over the cap, the pass is not built yet.
- Parts for a set's other states carry the letters of the views they are
  in (`_props/view_tags.Views`): `V.tag("st")`, `with V.tagged("s", FIG):`,
  `V.check()` last. The group must be in `Background3D.VIEW_GROUPS`.

### 2026-11-10 · a companion that moves between rooms is TWO props, one per view (Finn's crow, pass 331)

- **What happened.** Finn's crow is on "the back of the chair across from
  him" in the kitchen for two chapters and on "the chair beside the bed"
  for two more. One crow was built, by the bed; `insert crow` on a kitchen
  line cut to the bedroom, bed in frame.
- **Rules.**
  1. For a thing the text MOVES (an animal, a bag, a coat), list where it
     is line by line before building it. Each resting place gets its own
     copy; a view's `"strip"` removes the copies that view's chapters do
     not have (`"strip": ["Kitchen_Crow_", "HP_Kitchen_Crow"]`), and the
     cue's marker is tagged per view (`shot_insert_crow__<view>`).
  2. Two copies may share a view only when no marker and no wide can see
     both (here: the partition between them) — and say so in the builder.
  3. A hero-prop node (`HP_*`) is a copy too: one node per resting place,
     each hiding its own stand-in prefix.
  4. When one view holds chapters that disagree, the view needs a twin; a
     twin also needs the roster rows laid "only in" its sibling. That is a
     pass of its own — record it, do not half-do it.
  5. READ THE ROSTER before re-planning a set's windows: a window with a
     picture row is the user's composition. (The compass re-plan drafted
     for this set would have orphaned four pictures.)

### 2026-11-10 · an opening is SOMEBODY'S doorway, and the room is one room of a house (Henderson kitchen, pass 330)

- **What happened.** The Henderson kitchen's front wall had a 2 m x 2 m
  hole in it, with a lintel over it and the front lawn beyond. Every wide
  that turned south showed the street; "At seven oh-eight the basement door
  opens" framed the hole; three stub treads under the front window were
  "the stairs". The builder's own notes called the hole "the front door".
- **Cause.** A one-room template: four walls, and a gap wherever the room
  was entered from. Nobody had asked what the gap was. The text names two
  different things ("He opens the front door quietly ... Jesse, at the
  kitchen doorway") and a house around them (stairs up, a dining room
  nobody dines in, a living room heard through a wall), and the porch
  build draws the house front flat: the door, the kitchen window east of it.
- **Rules.**
  1. Every opening in a shell is named for what it is — a cased doorway to
     a built room, a door in its frame, a window with a view — before the
     wall is cut. A gap onto the view kit is a missing wall.
  2. Before a room's plan is touched, grep the text for the HOUSE: front
     door, doorway, stairs, hall, the other rooms by name. Then open the
     exterior build of the same house; the two fronts must agree on what is
     left and right of the door.
  3. The rooms next door are built as far as a lens can see into them, and
     one prose-anchored thing is put on the line of sight (here the lamp on
     its small table, 13 m from the camera through two openings). A doorway
     onto a lit room is the cheapest depth a kitchen can have.
  4. A shared wall's far face needs its own paint and baseboard
     (`make_wall` gives one side); a cased opening is cut one casing-bar
     bigger a side and the jambs line the cut (`_cased` in the builder).
  5. A stair is a full flight into a dark well with its ceiling cut for
     headroom — never three treads. A stub is a stump.

### 2026-11-10 · look at the FILE before blaming the renderer (the riverboat in shards, pass 326)

- **What happened.** "riverboat model looks all messed up in the renderer."
  The model was not in the checkout, so the fix was made blind: props got a
  "renderer steps back" treatment, tested on a different model, and it was
  reported as addressed. The user: "riverboat model still broken looking.
  thought this was fixed." The file was the problem: 10,000 triangles in
  2,884 loose pieces, 68 % of its edges open.
- **Cause.** `slim_model.py` cuts a model to its budget with the texture
  seams locked; when that missed the budget its fallback released the seams
  and collapsed anyway. On a generated model whose atlas is thousands of
  tiny islands, the mesh is split at every island's edge — the collapse
  tore each island from its neighbours. The gate afterwards was a triangle
  count, which a pile of shards passes.
- **Rules.**
  1. A model that looks wrong is opened and MEASURED first:
     `python3 godot/tools/meshy_integrity.py <file>` (loose pieces, open
     edges; no Blender). A user's model that is not in the checkout is
     fetched read-only from their Drive before any fix is written — a fix
     tested on a stand-in for a file nobody looked at is a guess.
  2. A reduction never collapses across released seams. Over budget with
     the seams locked → the model KEEPS ITS SHAPE, heavier than its class
     (pass 327: "It used to be a functional model" — it was, at 12 MB, until
     a budget line was enforced on it). THE REBUILD (weld, fuse, cut, new
     texture coordinates, baked maps) makes a different-looking model and is
     only for `slim --rebuild` or a cut that comes out in shards.
  3. A cut is judged by what it IS (in one piece), not by its count. `slim`
     re-cuts a shattered model, refuses a shattered result, and never takes
     a shattered file for an original.
  4. Say what was not tested. The rebuild was proven on a stand-in (every
     triangle its own island) with Blender 4.2 — not on the 106 MB original
     and not on the user's Blender.

### 2026-11-09 · a set has STATES: a story's props belong to the views its text puts them in

- **What happened:** the user, of the prelude's street: "all the cars need
  to be off the street, in their parking lots." Meadowlark Circle had one
  state: chapter 5's rainy-night curb (Ben's truck, the Corolla, the patrol
  vehicle) and chapter 2's vigil sedan stood in the Sunday-dawn opening, and
  in every other view of the street.
- **Rule:** when a builder adds an object FOR A SCENE (a car that arrives, a
  body, a parcel), it goes in a view group at once: its parts under an empty
  named `<Group>__<preset>[__<preset>…]` (`_group_tagged`, VIEW_GROUPS in
  build_meadowlark_circle, PEUGEOT_GROUPS in build_kwik_stop); Background3D
  drops the group in every view not named. Keep the empty's name under 63
  characters. A chapter that needs a different mix gets its own preset (the
  same camera) rather than a compromise state.
- **Rule:** where a thing rests when the story is not using it comes from
  the text too ("the driveway is where Jesse's father parks"); quote the
  line in the builder.
- **A perched bird stands under its torso.** HeroProp `seat_center` used the
  middle of the bounding box, which a tail and a beak pull off the feet: the
  belly sat on the rail. The floor is the lowest vertex under the centroid
  of the model's upper 60 %.
- **Seats face what the room is for.** The Dabney couches formed a U by
  facing each other across 6.6 m; "a U that smile wickedly up at a wall of
  ... televisions" has every seat looking at the wall.

### 2026-11-09 · a lathe's centre must be INSIDE it, never at its tip (pass 311)

- **What happened:** the full suite failed on winding_audit — Meadowlark's
  foundation shrubs inside out, 2 before the lots moved, 6 after. Nothing about
  the shrubs had changed but where their houses stood.
- **Why:** `make_lathe` passes its `center` to `_fix_winding`, which flips a
  face when its normal points toward the centre. The shrub's profile started
  at `(0.0, 0.0)` — the centre was the bottom tip, a vertex of every bottom
  face — so for those faces the test is exactly zero and rounding decides.
- **Rule:** give a lathe (or any helper that winds about a centre) a centre in
  the solid's middle — shift the profile's z down by as much so the shape is
  unchanged. A profile that closes to a point at `dz = 0` is the tell.
- **Gate:** winding_audit (per-set baseline; lower it when a fix removes some).

### 2026-11-09 · a builder part's ORIGIN is the world origin: never place by it (pass 309)

- **The fact.** `_finalize_mesh` writes every part's vertices in world space
  and leaves the object at (0,0,0); the GLB nodes carry no translation. In
  Godot every set part's `position` is zero.
- **What it broke.** HeroArt hid a stand-in's pieces "under the picture" by
  node origin — none ever was, so a row's exact names fell back to "every
  match in the room" and a bare prefix's longer names (Corkboard_Frame,
  Sign_Figure_S_Head) never hid: frames and heads stood in front of their
  pictures ("placeholders obstructing the art", "a black box by the L").
- **The rule.** Anything that asks WHERE a set part is reads the mesh's
  AABB centre (`mesh.get_aabb().get_center()` through the parents' transform),
  as the Python audits read box centres. Origins are only for nodes the
  scene places (markers, lights, hero props).
- **Two more from the same pass.** A picture can face INTO its object and
  every audit passes it (47 did: pump screens on a pump's far side, storefront
  signs turned to their own walls) — check the solid in front of a picture,
  not only behind it. A lawn box that runs over the sidewalk puts its
  sprinkler heads on the walk: size ground covers from the walk's back edge.

### 2026-11-08 · glass is three conditions, and each one failed somewhere (pass 306)

- **A pane is written below alpha 0.98.** LocaleGlass only turns vertex alpha
  under 0.98 into transparency. The monitor room's west wall and the Dabney
  fridge doors were written at 1.0 and rendered as slabs — the whole Pacific
  and a fridge full of drinks were never visible.
- **Something is modelled behind it, and is not inside a solid.** The fridge
  stock sat INSIDE the fridge body box; even glass could not show it. Stop
  the body short of the door (cheeks and a cap round the gap).
- **Nothing overrides it later.** LocaleSetup.gd laid one opaque
  material_override over every mesh after the glass pass, so in the diner,
  riverfront and the harmony sets no pane was ever glass (the pie case hid
  its pies). A setup pass that assigns materials must skip a surface that
  already carries a transparent override.
- `tools/audit/glass_alpha_audit.py` lists parts named as glass but written
  opaque. Read each by render: a mirror or a painted night window may be
  meant opaque, and a pane with nothing behind it opens onto the void.

### 2026-11-02 · a stand-in named in the roster is a slot: never remove or rename it (pass 266)

**Context:** pass 263 replaced Hollywood's flat 80 m far wall (`Hw_Far_N`) with
3D blocks and hills, and deleted the box. `godot/tools/meshy_roster.json`
had a backlot card for exactly that box (`pasadena_1945_hollywood_far_n`),
written for the user to generate. HeroArt places a picture by its `apply`
row and hides the stand-in BY NAME. With the name gone, the card would land
with nothing hidden, and none of the full suite's gates noticed.

**Rule:** before removing or renaming any part of a set, grep
meshy_roster.json for the name (its `apply[].label` and `hide` lists).
- If a row names it, keep the node at the recorded place. If the 3D
  replacement should show until the picture exists, make the stand-in
  clear (vertex alpha 0: LocaleGlass draws it transparent).
- Never move a slot's recorded `center` or `size` yourself: the picture
  was framed for it.

### 2026-11-02 · a foliage mass is leaf clusters over a core, not one blob (pass 262)

**Context:** the crumpled barn's bramble and its hedge were single faceted
blobs (noise 0.3, r 0.5–2 m). Under an overcast key and the post stack,
the big facets read as grey boulders. The barn read as a clean shed in a
rock garden, not something "Foliage consuming much of the exterior".

**Rule:** build a foliage mass as a dark core blob, with 10 + 26·r small
leaf clusters (r 0.16–0.30, three greens, a yellow-green at the crown)
packed over its dome, each INSIDE the old blob's radius so nothing the
mound cleared it now touches. Name them all `<mass>_Stock_*` and call
`join_stock()`, so a mound costs one draw call (`_bramble` /
`_ivy` in build_crumpled_barn.py).
- Seat the core on the mound's own floor: an inset core hangs off the
  ground, and support_audit stops the whole suite on it.
- Arching canes (thin tubes out of the flank) read from 15 m as
  lollipops on sticks. Leave them out.

### 2026-11-01 · wind faces outward by construction, not by guessing from a centre (pass 254)

**Context:** a scan of every closed mesh's signed volume found 4,309 inside
out (of 150,394). `make_cyl(axis='Y')` and `_gen_tube` built their rings
turning the wrong way round their axis, and `_fix_winding` (flip any face
whose normal points toward a reference centre) misjudged any shape whose
reference sat outside it: a prism's caller-given centre, a sagging wire's
path centroid. The visible symptom is rarely a missing face: double-sided
or not, the far inner faces draw and the part reads dark or wrongly lit
(the roofless car, black wheels).

**Rule:** a new generator winds its faces outward by construction (check the
ring's direction against its axis by hand: u × v must equal +t). Use
`_fix_winding` only for convex shapes, about the solid's OWN centroid.
After touching a helper, rebuild and run the closed-mesh scan (signed
volume < 0 on a closed mesh = inside out).

### 2026-11-01 · a leaning ring's tops lean IN: pitch is negative (pass 252)

**Context:** the user: "Logs look like they are exploding out instead of
leaning against each other stacked up." The grunion beach bonfire placed each
log at angle `a` round the fire with `make_rot_box(..., yaw=a, pitch=+0.55)`.
`_rot3` applies roll (local X), then pitch (local Y), then yaw (Z), and a
positive pitch moves a box's TOP toward local +X, which yaw then turns to
(cos a, sin a): outward. A scan found the same splay in the New Orleans work
light's tripod, and two tripods built with roll/pitch and no yaw whose tops
leaned round the circle or half outward (Elicia's camera tripod, the lake
house's barbecue).

**Rule:** for a part at angle `a` around a centre whose top must lean IN
(teepee, tripod, kettle legs): `yaw=a, pitch=-tilt`; or, with no yaw,
`pitch=-tilt*cos(a), roll=tilt*sin(a)`. Check one leg on paper: its top
should end nearer the centre than its foot.

### 2026-10-31 · a view tag goes at the END of a name, or on an empty (passes 244–245)

**Context:** the Little Switzerland day layer on the farmhouse named its cows
`LS_Cow_4__little_switzerland`, and `make_cow` appended `_Tail`, `_Leg_0`… to
that prefix. Background3D reads every `__` part of a name and keeps a node
unless one part IS a preset id; `little_switzerland_Tail` is not, so every
cow, tree and alder would have stood in every view of the house (the porch
at night included). Two more traps the same pass: the audits model
`make_chamfer_box` UNTURNED (a cow yawed 69° floated off its own legs in
support_audit), and `make_car`'s body prism took its winding reference from
the centre passed in (z 0), so a car set 3.2 m below the origin drew
roofless from above.

**Rule:** tag single meshes at the end of the name. Build multi-part props
(`make_cow`, `make_conifer`, `make_broadleaf`, `make_car`, figures) under a
plain stem and parent them to ONE empty named `Group__<preset>[__<preset>]`.
Use `make_rot_box` for anything turned that the audits must seat. A prism's
centre must lie inside the solid it describes. Parts set on a sloped roof
are named `Roof_…` (the overlap audit excuses roof members against each other;
a gable's AABB swallows anything on it).

### 2026-10-27 · seat an animal on its feet, not its lowest point (pass 202)

**Context:** every crow in vol 7 read as hovering. HeroProp seats a model on
its lowest vertex, and a bird's lowest vertex is its tail tip, which hangs
below the feet.

**Rule:** for anything that stands on legs (birds, figures with a trailing
cape), set `seat_center = true`. It seats the model on the lowest vertex of
the middle half of its footprint. Size it by height (`upright`), not by
length.

### 2026-10-27 · another year at the same place is a preset, not a new set (pass 198)

**Context:** vol 3's early-2000s night stop had borrowed vol 6's 2026 NexCorp
station: right shape, wrong year. It carried the brand's logos, a story's
van and cars, and a morning sun.

**Rule:** when a scene needs a place that exists in another era, give the
same set an era preset:
- `strip` the other year's things by prefix: vehicles, story props, its sun;
- skip that year's pictures with `not_presets` on their roster rows;
- add the era's own lights, tagged to the preset.

Build a new set only when the place itself differs.

### 2026-10-27 · the lens sees 200 m unless the preset says otherwise (pass 195)

**Context:** the Utah mesas, 500–900 m out, never drew, and the Small Wood
ridges came out faint. Background3D.tscn's Camera3D has `far = 200`. It was
the right default for rooms and streets and silently cut every horizon past it.

**Rule:** an open landscape sets `"far"` on its preset: 600 for a field ringed
by hills, 2000 for desert distance. Leave interiors at the default. When
distant geometry won't render, check the far plane before the fog or the mesh.

### 2026-10-27 · a picture laid in a set has a back (pass 190)

**Context:** the circus's carved sign read mirrored from behind. HeroArt's
quads were double-sided, so the picture showed through.

**Rule:** a HeroArt quad is one-sided (cull back). Its back is a plain panel
in the picture's darkened average colour. Use `two_sided: true` only for
something truly seen from both sides, like a hanging banner.

### 2026-10-27 · a decimate that cannot cut is not a slim — check the result against the budget (pass 187)

**Context:** The riverboat installed at 12.4 MB, ~24x its budget, after slim
"succeeded". slim locked every UV-seam vertex, and a Meshy model cut into
thousands of UV islands is mostly seams, so the decimate barely ran (a hero
asked for 30k gave 55,844). Nothing compared the output with the budget.

**Rule:** after any reduction step, measure the result against its target
and fall back when it misses: slim locks seams first, then frees them when
the locked pass misses by more than 10 %, and names the model so a person
looks it over. Lock weights between 1000 and 1 behave the same; the lock is
all or nothing. Calibrate size estimates on the first real files: the guesses
were off ~2x on mesh bytes and ~4x on the Drive originals.

### 2026-10-27 · make a prop light; don't cut it light afterwards (pass 185)

**Context:** Every Meshy model was asked for the same way (standard, 4k, PBR),
and slim cut it afterwards to one budget per kind. A 7 cm figure cost the
same as a car, the Drive kept ~40 MB originals of each, and the multi-image
route sent no polycount at all (Meshy 6/7 return the full-precision mesh).

**Rule:** a model's budget is decided before generation, by its CLASS
(`meshy_roster.json` → `budgets`; a prop's `tier` small / medium / large, by
the size it stands at and how close the camera gets). Ask Meshy for the
class: smart-topology with `target_polycount` for one image, and
`should_remesh` + triangle topology + `target_polycount` for front, side and
back. Don't ask for PBR on a prop HeroProp will matte. Video memory is paid
per LOADED set, each model once however often it is placed, so judge a set's
props together (`meshy_pipeline.py budget`) against one character's ~13 MB.

### 2026-10-27 · state by state: tag the GROUP, not the parts (pass 184)

**Context:** The Peugeot's morning is four states (arrival, hood up,
tow truck backed up, car on the deck). The car on the ground belongs to
three of them. `Car_Peugeot_Door_Handle_L_0__kwik_stop_peugeot__kwik_stop_hood__kwik_stop_tow`
is past Blender's 63-character object names, and a silently truncated
tag strips the part in the wrong preset.

**Rule:** parent a state's parts under an empty named
`<Group>__<preset>[__<preset>…]` (`_group_tagged` in build_kwik_stop.py;
first matching prefix wins, so list the narrow group first). Lay the
states out so no two groups occupy the same space. The audits' recorder
sees every group at once, and a hood overlay inside the car body's box
reads as a clip unless it shares the car's assembly name
(`Car_Peugeot_HoodUp_*`). Strip before any pass that builds materials.

### 2026-10-27 · a story vehicle needs a lot at real scale, and only its own scene (pass 183)

**Context:** "The Peugeot needs a model." The Kwik Stop's forecourt had
been built to fill the window, not to hold a car: pumps 2.5 m out, a
1.8 m sedan, a 2.3 m pickup. A real 4.58 m 505 had nowhere the windows
could see it. The car also exists for two hours of one chapter.

**Rule:** before placing a real-size vehicle, measure what is outside
the glass. A forecourt, a lot or a street is built at the size such a
place really is: stalls 5.5 x 2.8 m, a canopy 4.6 m clear, the street
past it, a field and a treeline past that. A vehicle that belongs to
one stretch of one chapter is the kit car renamed `<part>__<preset>` after
it builds (Blender rename, guarded for the audits' recorder). Its
HeroProp is named `HP_<Name>__<preset>`, and Background3D strips both for
every other preset. The chapter switches presets at the line that
brings the car and the line that takes it away.

### 2026-10-27 · a HeroProp's stand-in root is `../Interior`, and its spot comes from the built GLB (pass 182)

**Context:** The first wave of HeroProp placements (33 in 13 sets: the
comic-shop figures, sixteen crows, Petra's cat, the Speak & Spells, the
Caldwell shortwave). The one HeroProp placed before it, the cathedral's
steamboat, had `stand_in_root = NodePath("Interior")`. A locale scene
instances its GLB as a SIBLING named `Interior`, so that path resolved to
nothing and the box steamboat never hid: it would have stood inside the
model the day the model arrived.

**Rule:** a HeroProp in a locale scene points `stand_in_root` at
`NodePath("../Interior")` and names its stand-ins by prefix in
`hide_prefixes`. Take its position, size and facing from the built GLB's
stand-in bounds (`glbscan.nodes`), not the builder's arguments and not
`hero_art_candidates`' rows (they ignore `plan.zoned` shifts). Test it in
the engine with a stand-in GLB copied under the prop's file name: the
model loads, fits, and the parts hide. Delete the copy afterwards. The
same goes for a window-view picture's `apply` row: measure the pane in the
GLB, and write one picture per pane shape, because HeroArt crops a
picture to its middle band rather than stretch it.

### 2026-10-25 · a hero prop dressed from a guessed height is inside the fixture; use the return value (pass 176)

**Context:** The Centro aisle's `insert five` cue (five chapters) rendered
a bare checkout belt. The audits were clean — aim found the bill by name,
obstruction saw nothing in the lens. The bill was placed at
`0.90 + 0.032` (the counter's nominal height plus the belt) while
`make_counter` returns a top of `base + height + 0.06` = 0.96: the bill
sat 3 cm inside the counter top, under the belt. The overlap gate's
resting allowance hid it, as it hid the 22 builders of 2026-09-23.

**Rule:** a prop set on a kit fixture takes its z from the fixture's
RETURN VALUE (`top_z = make_counter(...)`, `make_table` top at `h`), never
from the height argument. When a montage shows the fixture's surface
where the prop should be and both audits pass, read the GLB's bounds for
the prop (`accessors[...].min/max`) before touching the camera: a
re-aim cannot find a buried object. The cure for "it's dark" is also to
check the object is there first; only then a practical.


### 2026-10-24 · a wood floor is `make_floor(..., style="plank")`; the grid is for vinyl and tile

**Context:** Pass 167, after the Chau house (pass 164) showed the kit's
1 m seam grid reading as terracotta tile. A survey found 53 of the 136
`make_floor` calls carried a wood-brown palette on that grid: every house,
apartment and office meant to be hardwood read as tile.

**Rule:** choose the floor's style with its palette. Boards →
`style="plank"` (seams every 0.16 m, staggered ends, along the long side;
set `plank_axis` when the room's run is not the pad's long side, e.g. a
hall). Sheet vinyl, VCT, big tile → the default grid. Carpet → a plain slab
(no seams; a carpet pass is on the N+1 list). Judge a floor on the sheet
from eye height: if you can count the squares, it is tile; if you can
count the boards, it is wood. The two kinds of seam sit at the same
height (+5 mm), so a prop that rested on a grid seam still rests on a
plank seam — but a cord or rug laid at +1 cm "to clear the seams" floats
over a slab; lay floor things ON the slab (z 0.005 for a 1 cm cord).


### 2026-10-24 · a translucent pane is not a shell: fix a handle to the frame, not the glass

**Context:** Amanda's glass door (pass 166). A handle 2.5 cm off a
translucent sliding panel (alpha 0.35) came back from `support_audit` as
floating with "nearest shell 0.73 m".

**What happened:** the audits' shell set skips alpha geometry (it skips
water, glass and mist on purpose, so a bottle in a pool or a frame around a
pane is not "inside" them). A handle, a sticker, a sign on glass therefore
has nothing to stand on in the audit's eyes.

**Rule:** anything mounted on glass is mounted on the glass's FRAME in the
build — the mullion, a jamb, the sash bar — touching it; the pane is set
dressing behind. The same holds for the pool-water skins (a bottle on a
hot-tub rim sits on the rim, not the water).


### 2026-10-24 · "luxury" is finish, not volume — and the kit floor's seam grid reads as tile

**Context:** The Chau house (vol 3). The user's note "tall ceilings and wide
tall windows, it's a luxury home" was met in pass 146 with H 3.9 and big
glass. The pass-164 sheet showed a warehouse: a 22 x 14 m box, one couch, a
flat ceiling, flat walls, an orange floor.

**What happened:** `make_floor` lays plank seams every 1 m and tile seams
every 1 m — a 1 m grid, which at room scale reads as large tile, and under
warm light the oak palette read as terracotta. Volume without finish reads
as an empty commercial space, not an expensive house.

**Rule:** a luxury or new-build interior needs, in this order: a floor
pattern at the right scale (planks at 0.16 m with staggered ends, laid as
`_Stock_` seams over a plain slab — not the kit's 1 m grid), the ceiling
articulated (beams, coffers, recessed cans, a chandelier over the one
table), window treatment (drapes — `make_curtains` — not bare casings), a
hearth or one architectural focal piece, and art on every long wall. Only
then does the furniture count. Judge it on the sheet from the room's longest
sightline; a sofa alone in the frame means the finish is missing, not that
the room needs more furniture.


### 2026-10-23 · a sweep sheet shows the repo's GLB, not the builder; and sky planes are walls (pass 156)

- **What happened:** the lake house looked like a roofless box with a grey slab behind it. The
  roof was in the builder; the GLB in the repo predated it. The slab was the end of one of four
  200 m "sky" planes the first draft built per hour.
- **Rules:** (1) before judging a set from a contact sheet, rebuild its GLB — `batch.sh` takes the
  builders as its second argument, and the repo's GLB may be a draft old. (2) Never build sky as
  geometry: a plane has an end, and the camera finds it. The preset's `env` (sky_top, sky_horizon,
  ground_*) is the sky; `make_far_bands` and real trees are the horizon.
- **Kit:** lap siding is `make_lap_siding` in `_props/structure.py` (openings, casings, sills,
  belts, shutters). Don't write another one in a builder.

### 2026-10-23 · the draw-call lever is the shadowed sun, not the mesh count (pass 154)

- **What happened:** the Link house's exterior climbed from 398 to 1,346 draw calls across the
  grounds passes, and two sessions chased the mesh count (join_stock on the trim, the balusters,
  the fence) without moving it. Adding a night preset with a shadowed moon sent it to 3,054.
  Turning the moon's shadow off: 1,374. Turning the day sun's shadow off as well: 462.
- **Why:** perf_gate's probe instantiates the .tscn with EVERY preset's lights on at once, and
  each shadowed DirectionalLight re-draws the view per shadow split. A second shadowed sun is a
  second whole scene. Mesh merging (StaticMerge at load) already holds the mesh side.
- **Rule:** one shadowed sun per locale at most, and never a shadowed moon or a shadowed
  per-preset key beside it. When a room's count jumps, check `shadow_enabled` on its
  DirectionalLights before touching geometry. A preset-suffixed lamp that two presets share is
  one node with both suffixes.

### 2026-10-22 · an interior window needs the volume the prose puts behind it (pass 143)

- **What happened:** the riverboat helm's leaded window is the vol 5 Emperor chapter's view: "surveyed
  the dining room from the upper deck, through the small leaded window". The builder's own comment said
  "the dining room shows through". It did not, because the main ceiling and the upper deck were one slab
  across the whole hull, so the window looked onto planking at its own level. Pass 142 found a related
  fault in the Oneironautics office: the street glass was alpha 1.0, so the whole front was an opaque
  blue panel.
- **Rule:** when a window looks INTO another room rather than outside, cut the volume it overlooks: a
  light well through every slab between, edged (a cased beam under the cut, a balustrade on the upper
  side), and the walls round it carried up. Then render a test frame through the glass before trusting
  any comment about what shows through. When reading an old builder, grep its glass colours for alpha
  1.0.
- **Also:** check chairs' yaw against what they serve. `make_chair`'s sitter faces (−sin yaw, cos yaw);
  all three office desk chairs had yaw π and sat with their backs to the work from draft 1.

### 2026-10-21 · a window is only as good as what it looks at (pass 133)

**Context:** the window pass reached the Cedar Tower, whose four floors stack in one GLB with
the exterior set 45 m east of them.

**Rules:**
- Before cutting a window, ask what is OUTSIDE it in this GLB. An east window in the tower's
  floors would have framed the exterior model of the same tower. Face windows away from other
  sets, and build the view (`make_view`, or bespoke ground, trees, a bluff and the sea).
- A window you want seen through is `see_through=True`. Two tinted glass layers over a bright
  sky render as a flat cream pane; the frame, mullions and glints alone read as glass.
- Horizon bands (`make_far_bands`) are measured from `cx, cy`. A GLB holding two sets needs
  them centred on the set each side serves: the tower's east band sat 13 m off the exterior
  lens because it was measured from the floors at x 0.
- Ground that ends (a bluff, a shore) has to end for the bands too: run N/S bands only over
  the land, so nothing hangs over the sea.
- Re-check the canon's numbers on every pass. "Seventy feet on a side" had been an 8 m
  column for months.
- Replacing to the end of a file with `s[s.index(x):]` also drops its `if __name__ ==
  "__main__": main()`. The builder then exits silently with no GLB. Check that the build log
  says "exporting".


### 2026-10-20 · "too boxy" is shape, not bevel; a window is its trim

**Context:** the Deck, after many draft-1 sets: "still in the too boxy phase" / "interiors need
more windows, as do exteriors". The kit already chamfered every prop-sized box — by ~2% of its
smallest side, a few millimetres the post erases.

**Rules:**
- Round what is soft by a SHARE of itself: `make_soft_box(round=…, puff=…)` for mattresses,
  pillows, cushions, upholstery, drapes. A bevel never reads as softness.
- A window is not a frame in a flat wall: casing, a stool that stands out, an apron
  (`make_window` trim, default on), and often curtains (`make_curtains`). Shopfronts, booth
  windows and anything carrying its own trim pass `trim=False` — run the overlap gate after.
- Break the room's rectangle with something the building would have (a chimney breast, a bay,
  a soffit, a beam) before adding props.
- Count windows: `window_count_audit.py` ranks sets by lines per window; a played room with
  one window or none is next in the queue.
### 2026-10-18 · extending a hand-tuned set, and the last stand-ins (pass 122)

- **A set's .tscn may be hand-tuned past its generator.** wagner_home.tscn was rewritten by
  hand in draft 2 (a procedural dusk sky, a shadowed Sun_Front, practicals). Regenerating it from
  its August config script threw all of that away (52 lines in, 90 out). Check `git diff --stat`
  after writing any tscn; for a set that has moved past its script, add the new light nodes by
  hand and leave the script alone.
- **A step up to a porch is not a doorway block.** A porch deck above the house floor puts its
  edge across the front door's swing. The doorway gate skips `porch_slab` and `step` by name, and
  a raised porch you step up onto is a real house. Name the deck `Porch_Slab_*`; keep furniture
  out of the door's 0.9 m.
- **A mirror is a mirrored room.** Our materials are opaque, so vol 4's mirror is an opening onto
  the same room built again, flipped about the mirror's plane. It shows "the world behind her"
  with real parallax. One light at the mirror's plane lights both sides, because unshadowed
  lights pass through the wall.

### 2026-10-18 · five sets from the text (the coast, Nick's house, the lake house, Tulsa)

- **A preset suffix must END the name.** `make_chair("Print_Stool" + "__nick_print_shop", …)`
  names its parts `Print_Stool__nick_print_shop_Seat`, so Background3D read the preset as
  `nick_print_shop_Seat`, matched nothing, and showed the years-later stool in the Halloween
  garage. Furniture helpers append part names, so a per-preset piece is built from primitives
  whose names end in the suffix (or joined and renamed afterwards).
- **Dress one room per time instead of building two rooms.** Nick's garage is Mark's workshop on
  Halloween and Nick's print shop years later: one shell, the shared bench and shelves unsuffixed,
  each era's things under its own preset. The lake house does the same with the sky (day, dawn,
  night cards) and Chris's sleeping bag (rolled by day, open at night).
- **Read the compass from the prose.** "Watching the sun crawl over the horizon" from the kitchen
  table, with Terry "outside the window fishing off the dock", puts the lake EAST of the house.
  The Oregon coast faces west, so dawn there cannot be "the sun still under the ocean" (fixed in
  ch9 as "behind the hills").
- **A gable, not a slab.** Two houses read as flat-roofed boxes from the street until
  `make_gable` replaced the roof slab. Seat the gable on the ceiling's top (H + 0.08).
- **The VN camera sees 200 m and no farther** (`scenes/vn/Background3D.tscn`: `far = 200.0`). A sky
  card, a sun or a far band set at 300–900 m is clipped, and the view shows the environment's bare
  background instead. Sky cards sit at 170–190 m; everything that has to read stands inside that.
  The gates can't see this. Measure from the farthest camera that looks that way.
- **Blender names stop at 63 characters.** `Far_Balloon_0_Basket__lake_house_day__lake_dock_day__
  chris_room_day` lost its tail (`chris_room`), so that preset no longer owns it. Keep preset
  lists short on long names, or name the piece shorter.

### 2026-10-17 · four sets in one pass (sleep lab, Caltech, airport, Dean's offices)

- **A Transform3D's nine basis numbers are ROWS** (`x.x, y.x, z.x, x.y, …`), not the three
  axis vectors one after another. A symmetric matrix (B_KEY_FROM_N) hides the difference; the
  sleep lab's SpotLight3D pointed at the ceiling until the basis was transposed. Build a spot's
  basis from where it should point (`-Z` = the beam), then write it out row by row.
- **Unshadowed lights shine through walls.** Several areas in one GLB means every light, the
  directional foundation included, gets the presets of its own area (`Key_Sun__a__b__c`), or the
  courtyard's sun lights the basement and the dark beam view shows the four-screen room's walls.
- **`join_stock` drops a `__<preset>` suffix** (its key is the name before `_Stock_`), and
  furniture_grammar ignores `_Stock_` meshes as merchandise, so a bag on a `_Stock_` seat
  "floats". Join per-preset groups and furniture with a builder-local `join_named(prefix, name)`
  instead (build_caltech_dabney, build_airport_cabin).
- **The wall helpers build from z 0.** `make_wall` and `make_wall_with_openings` take an
  anchor but ignore its z, while `make_floor` honours it. An upstairs room (the Parsonage)
  built at z 3.4 got its floor upstairs and its walls on the street. Build the storey at z 0
  and put the street and the house below it at negative z.
- **Chain link is its wires.** Our materials are opaque, so a backstop or dugout front built
  as a panel reads as a wall and hides the field behind it. Build the frame, then a few
  horizontal and vertical wires, and join them into one mesh (build_little_league).
- **Swivel chairs turned at random need room to face each other.** At 1.2 m pitch a chair spun
  round sat 0.4 m from the one behind it (seat_clearance_audit: 0.75 m). 1.6 m clears it.

### 2026-10-17 · a door is in the shot before it is in the plan (the Link house)

- **Decide where a door swings from the camera that looks through it.** The bathroom door,
  hinged on the near jamb and swung 60 degrees in, filled a third of the frame and hid the
  toilet. Hinge it on the side away from the subject, open it flat against that side, and put
  the camera on the other half of the doorway. Render before tuning anything else.
- **A sofa built from a cushion box plus arms floats.** The base has to reach the floor (or
  stand on legs); support_audit groups the whole sofa and reports it as one 9 cm float.
- **Run the three geometry gates on one builder while you build:**
  `prop_overlap_audit.py`, `support_audit.py` and `furniture_grammar_audit.py` with the locale
  name. Minutes, against an hour for the full suite.
- **Don't write a new builder into `locales/` while a gate run is going.** The gates scan the
  folder. Write in the scratchpad, install after the run.

### 2026-10-17 · what the image model reads is the prompt, not the label

- **Every string `build_prompt` touches goes to the generator.** The display `name` was
  substituted into the preamble and the canon head, so "Ron (L. Ron Hubbard, 1945)" was
  sent as is. A real person the text fictionalises gets a `prompt_name`, and their prompt
  says "Jack", not the surname. Check with `run <slug> --dry-run`, which prints the prompt.
- **A preamble that names a place is wrong for every volume but one.** "Set in the American
  South" went out with every vol 7 Oregon character. Use `{setting}` from the entry's volumes.
- **Account for a volume from its scenes, not from memory.** `vol_assets.py` resolves each
  speaker the way CharLayer does, including the volume filter. That found Aud, Faust, Jacob and
  Wagner modelled but filtered out of the volumes they speak in.
- **Quotes drift when another branch owns the text.** Re-check the roster's quotes against the
  branch head before a generation run. On 2026-10-17, three of 629 had been reworded.
- To test a Blender fallback without Blender, write a stand-in that takes the same arguments
  (`--python-expr`, not just `--python`). Otherwise the stand-in loops forever waiting for a
  flag that never comes.

### 2026-10-16 · a new set, built and seen in one session (vols 1–4)

- **The builders run under the `bpy` module** (pip `bpy==4.2.0` in a
  Python 3.11 venv): `runpy.run_path('build_x.py', run_name='__main__')`.
  A session can build a GLB, import it, and look at it before the Deck
  does. The Deck's Blender (5.x) stays the build of record.
- **`tools/PresetShot.gd OUT_DIR preset …`** renders any camera preset
  through Background3D. The contact sheet only knows presets a chapter on
  this branch plays.
- **`B_KEY` in the 2026-08-03 tscn generator aims 45° UP** by
  light_direction_audit's row-major reading. New sets use explicit,
  checked matrices (`B_KEY_FROM_N`, `B_SUN_FROM_S` in
  make_vol1_4_tscns_2026_10_16.py).
- **A wire or string is `make_tube` along `catenary`, never a rotated
  `make_box`.** The box's vertices are baked at world position, so a
  rotation swings it about the world origin and off the board.
- Light names `<name>__<preset>` are matched exactly, so a light can belong
  to `writers_desk` without also lighting `writers_desk_board`. A night-only
  light needs one copy per night preset.

### 2026-10-16 · draw calls, not triangles — merge the still parts at load

- **Every builder part is its own object, and Compatibility draws each one
  separately, again per shadow split.** graustark was 14,316 draw calls,
  the pharmacy 12,464 from only 1,666 parts (the sun's four splits).
  `scripts/StaticMerge.gd` (attached by MoodCycler, so every locale gets
  it) builds the still parts into chunks two frames after load; the parts
  keep their nodes, names and colliders, only their render instances are
  switched off, and a chunk splits back if anything hides or frees a
  member. See the roadmap's pass 106 for the before/after table.
- **`SurfaceTool.append_from` turns normals by the plain basis**, not the
  inverse transpose — wrong for a part both scaled and rotated. Redo the
  normals per part (`Transform3D * PackedVector3Array` is native).
- **The glTF importer gives each material-less primitive its own default
  material**, so nothing shared a material and nothing merged until the
  merge keyed on what the material looks like.
- **A chunk may be reached by no more lamps than the renderer lights per
  object (8).** Past that, Godot picks a subset per object and a chunk's
  pick differs from its parts' — the diner's counter came out brighter.
  Crowded cells split to 2 m, then 1 m, then stay separate.
- **A lamp that casts shadows changed the picture once anything merged**
  (Faust's dark foreground shelf vanished; pixel-identical with the lamps'
  shadows off, still wrong with only the lamps' reach left out). A scene
  with a shadowed lamp merges nothing — only Faust so far; draft 3 finds
  the cause.
- **Shadowed suns: two splits within 60 m** (`StaticMerge.shadow_budget`)
  — no visible change, thousands fewer calls.
- **Character models: decimate with the UV seams locked.** A collapse
  across a seam drags an island corner into the black gutter beside it
  (dark specks on elicia's cheek at 120k). `tools/blender/slim_model.py`
  puts seam vertices in a protected vertex group; 1.13M → 120k triangles
  and 56 → 5.7 MB with no visible change at ECU. Downscaling the maps to
  2048 was clean on its own.
- **Never write a texture's `.import` before Godot extracted the image**:
  Godot then skips the extraction and loads the map uncompressed. The
  hero maps were loading UNCOMPRESSED anyway (175.7 MB for one character;
  25 MB once VRAM-compressed) — `meshy_pipeline.model_texture_settings`
  sets them after the first import.
- Measure with `tools/PerfProbe.gd` (MM_STATIC_MERGE / MM_MERGE /
  MM_SHADOW_BUDGET=0 for A/B, PROBE_SHOTS for pictures); diff one room per
  process — in a multi-room run the animated layers drift between rooms.

### 2026-10-12 · a picture on a wall is a texture, not more boxes

- **The alley mural was nineteen coloured boxes** (face bands, eyes, a
  mouth, hair sheets) standing in for a painted face — the honest ceiling
  of a vertex-colour pipeline. A picture the prose dwells on (the mural,
  a photo, a poster, a calendar) is now an `art` roster entry: a
  generated image, installed as a PNG, laid on the surface by
  `scripts/vn/HeroArt.gd` as a matte quad, the box stand-in hidden.
- **Keep the stand-in in the builder.** It is the fallback when the
  picture is not installed and it is the size and position reference for
  the `apply` row (centre and size read straight off the builder's box).
- **`facing` is the viewer's side**, in Blender axes; put the quad 1-2 mm
  proud of the surface. Test with a labelled placeholder that says TOP
  LEFT and has an arrow pointing up: a mirrored or upside-down quad is
  obvious at once.
- **Check what already lives in a folder before ignoring it.** The first
  draft ignored `godot/assets/art/*` and would have hidden the slowsticks'
  tracked art in its subfolders; hero art has its own `art/hero/`.

### 2026-10-12 · a failed load must clear the screen, or the last room lies

**What happened.** The user, after a fresh pull: "maya and sam's room have
the same decorations, diego's room is missing all the items the narration
calls out." Both builders were correct. The Deck lacked the GLBs, and
`Background3D.load_location` returned on the missing file BEFORE tearing
down the previous location — so the last room that loaded kept playing
under the next chapter. A missing asset looked like a wrong asset, and a
correct builder looked like a broken one.

**Rules.**
- **Every early return from a loader unloads what it replaces.** A
  fallback that leaves the previous state on screen is worse than a blank
  frame: it hides the failure inside a plausible picture.
- **Name the fix on screen.** The notice prints the preset and the
  builder to run; it lives in a CanvasLayer in the "ui" group so F4 hides
  it, and a successful load clears it.
- **Locale GLBs are build outputs.** They are gitignored and never on the
  Drive (SAVE uploads heroes, demons, props, concepts, video, voice and
  audio only). After a pull on a new or old checkout,
  `godot/tools/blender/build_scenes.sh` (everything) or
  `list_stale_builds.sh` (what changed) is the only way to have them.
- **When a user reports a room "missing what the prose says", check the
  builder against the prose first.** If the builder has the objects, the
  picture is not this room.

### 2026-10-11 · a post that stands NEAR furniture reads as a post THROUGH it

**What happened.** The loft's two turned posts were placed "clear of the
table's chair ring and the counter" — 0.35 m off the counter's corner, in
the recorder a clean miss. The user, three times: "Loft pillars going
through furniture … Still not fixing the pillar through the furniture.
The island." From every camera in the room the post and the counter's
corner overlapped in the frame; the audit's zero-overlap was not the
picture's. The fix was not a bigger gap: the posts are gone and the loft
hangs from the roof on steel rods.

**Rules.**
- **Judge a post by the frame, not the plan.** A column within ~0.6 m of
  a counter, a table or a bed will read as standing in it from most of
  the room's cameras. Either put it in open floor with air on every side
  in the renders, or do not put it on the floor at all.
- **A mezzanine can hang.** Ledgers on its walls + rods from a strongback
  across the rafters (or from a rafter line) carry a loft with nothing
  on the floor beneath. The rods hang from RAFTER LINES or a strongback,
  never from a bare plank, and never through a collar tie (check x
  against the tie positions before placing one).
- **When furniture is "arranged strangely around" a structural member,
  move the member.** The furniture is the prose's; the structure is ours.
- **Solar on a gable roof:** prisms along the slope with the slab's own
  `top(y)` function, ROOFISH names (`Roof_Solar_*`) so the stacking on the
  slab passes the overlap gate, rails on standoffs so the panels stand
  off the shakes. Keep the skylight's cut clear.

### 2026-10-11 · Meshy props land through a runtime fitter, never a transform

**What happened.** The first Hero Studio PROP (the steamboat model, 106 MB
on the Drive) had to sit on Frasier's workbench. The GLBs are gitignored
(the Drive holds them; `meshy_pipeline.py drive-pull` fetches them), so a
session without the files cannot measure one, and Meshy's frame and
scale are its own — the heroes already auto-orient and scale to 1.80 m
in Portrait3D for that reason.

**Rules.**
- **Place a prop with `scripts/HeroProp.gd`, not an ext_resource.** The
  node sits where the prop stands (y = the surface); the script loads
  the GLB if it exists, lays the longest extent along `length_axis` (or
  stands it up with `upright`), scales it to `size_m`, centres and seats
  it, mattes the materials, and hides the procedural stand-in by name
  prefix under the locale GLB instance. No file = a warning and the
  stand-in stays, so a fresh clone renders as before.
- **Load deferred in any scene with a setup pass.** CathedralSetup puts a
  flat vertex-colour `material_override` on EVERY MeshInstance3D it finds
  on `_ready`; a textured prop added by a child's `_ready` is walked too
  and comes out white. `call_deferred` lands the model after the pass.
- **Keep the stand-in in the builder.** The procedural fragment is the
  fallback and the size reference (the steamboat's 0.90 m hull along
  blender Y told the fitter `length_axis = "z"`, 0.9 m). Name the
  stand-in's parts with one prefix so the fitter can hide them all.
- **Heroes need no scene work.** CharLayer resolves speakers through the
  roster's keys and volumes; a new hero GLB named by its roster `file`
  is in the game the moment it is pulled. Check coverage by scanning the
  scripts' `char` keys against the roster + Drive manifest (pass 83's
  roadmap entry has the list) — the gaps are roster entries to write,
  not code.

### 2026-10-11 · opening a room to its roof (the cabin, interior drafts 10–11)

**What happened.** The user: "Cabin needs more windows, more consideration
to the space, a better architecture. Not a box." / "The cabin exists in
nature but lets it in through windows, lighting, art and wood sculpture in
the build itself." The flat `make_ceiling` went; the room is open to the
gable's underside with exposed rafters, a ridge beam, collar ties, three
tie beams at the eave height, knee braces, a mezzanine loft on carved
posts, windows in both gables, two more windows, and the carving in the
frame. Rules that came out of it:
- **A roof slab's underside is already there.** The exterior `slab()`
  prisms are closed solids: drop the ceiling and you see their undersides.
  Add a 3 cm "plank" prism a hair under them (`under(y) - 0.035 ..
  under(y) - 0.005`) in a planed tone so the inside reads as cedar, not
  shakes, and never coplanar (z-fight).
- **The eave walls need a plate.** A wall box stops at `CEIL`; the roof's
  underside at the wall's INNER face is `CEIL + pitch * thickness`
  higher — a visible slit the exterior frieze does not cover. One box
  `(ROOM_W, 0.22, 0.26)` at `CEIL + 0.13` on each eave wall.
- **Name every member that touches the roof as a roof member.**
  `prop_overlap_audit` reads a prism as its bounding box, so sloped
  rafters "clip" the slab they sit under by metres. ROOFISH names
  (`eave|ridge|roof|gable|chimney|awning`) JOIN each other:
  `Roof_Rafter_*`, `Roof_Plank_*`, `Roof_Collar_Tie_*`, `Wall_S_Eave_Plate`.
  Rafters must still stop at the eave walls' inner faces (`y 0.12 ..
  ROOM_D - 0.12`), or they clip the wall tops for real.
- **A gable with a window is four prisms.** `make_wall_with_openings`
  only cuts rectangles; a triangle round an opening is a bottom
  trapezoid, two side trapezoids and the peak, every slanted edge on the
  roof line `y_lo(z) = (z - CEIL) / pitch - 0.2`, `y_hi(z) = ROOM_D + 0.2
  - (z - CEIL) / pitch`. Frame + glass + muntins go on the room face.
- **A mezzanine is a ceiling for what is under it** (the pot rack's
  straps reached `CEIL` through the deck) and a floor for what is on it
  (a knee brace under the beam over the loft hung 6 cm above the
  mattress — skip braces over a sleeping deck). Posts must clear the
  table's chair ring (r 1.22 + a chair's half-width); check the closeup
  markers afterwards — a post at a frame's edge is not an obstruction
  the audit sees.
- **A scene's `default_style_pack` overrides a preset's `env`.** The
  cabin's `kitchen_clean` pack (lighting `dawn_diner`: dir_mult 3, warm
  tint, sun re-aimed to pitch −10, a dusk sky, ambient 0.78) rewrote the
  day twin's env at load. A preset may now name `"style_pack"`
  (Background3D sets the PostProcess `default_style_pack` before
  add_child); `raw_observation` (mood raw, lighting scene_default) keeps
  the preset's own light.
- **A scene variant shares the GLB and copies the markers.**
  `cabin_interior_bed.tscn` loads the same cabin GLB with its own copy
  of the markers. Widening the kitchen window put a mullion across the
  crow insert's line; the fix in `cabin_interior.tscn` passed the
  per-locale gate, and the repo-wide suite failed on the variant's copy.
  When a builder change moves a sightline, grep every `.tscn` that
  references the GLB and fix the marker in each.
- **Carving is geometry the kit already has.** The cedar face is a
  chamfered oval + a brow box + a nose box + two dark eye slots; a crow is
  a blob, a small lathe head, a tapered beak; a knee brace is one concave
  prism; a salmon in relief is a 9-point prism 2.4 cm proud of its panel.

### 2026-10-10 · a raised floor, a stocked store, and helpers that guess the wall

**What happened.** The drugstore (draft 2, 26 x 22 m) put its pharmacy
on a 45 cm platform with an office on it, and stocked seven gondolas.
- **The office walls clipped the platform.** `make_wall` and
  `make_wall_with_openings` ignore the anchor's z and always build from
  the slab. A wall that crosses the platform's edge counts as a join; one
  wholly inside its footprint is a CLIP.
- **The first export was 31 MB.** The packages used `geometry.make_box`,
  which auto-chamfers.
- **The office calendar printed its grid into the wall.** `make_calendar`
  decides which way the room is from the sign of x (or y): `x > 0` means
  an east wall.

**Rules.**
1. Walls standing on a platform are boxes from `PLAT` to the ceiling:
   piers, a lintel over the door, and a baseboard on the room face.
2. Stock packages are always sharp-edged (`chamfer=0.0`, ≤ 8-segment
   cylinders, named `<fixture>_Stock_…` so `join_stock` merges them).
   Budget about two parts per facing item. Cosmetics at four boxes per
   7 cm was a third of the store. With those, 10k parts export to 15 MB.
3. Before hanging decor with a position-guessing helper, check its
   heuristic against where the wall really is. Otherwise put it on a wall
   where the guess holds: an N wall at y > 1, or an E wall at x > 0.

### 2026-09-30 · a hole is four boxes per layer; a bowl is seen from inside

**What happened.** The skatepark's pool had been "suggested without
booleans" since draft 1 — a darker patch and a coping ring on a flat
slab — and read on the sheet as a painted outline. A pit needs a hole
through EVERY horizontal layer under it: the slab, the grass base and
the far ground plane all covered the opening.

**Rules.** (1) Cut a rectangular hole with one helper applied to every
ground layer (`holed_box` in build_skatepark: S and N full width, W and
E between); the pit's walls are boxes OUTSIDE the hole whose inner
faces are its sides, topped just under the lowest ground layer so
nothing clips. (2) Do not lathe a bowl you look INTO: `make_lathe`
fixes winding outward from its centre, so the inside of a bowl is back
faces, and its top ring gets a cap — a lid. Curves inside a pit are
quarter-round `make_prism` fillets along each wall base, corner at the
prism origin, stopping R short of the corners so they never cross.
(3) A far shore is not a box: at 260 m an 8 m box is 1.8° tall and the
fog takes it. Bring the shore to the width the prose gives (a cove,
~150 m) and line it with the locale's own tree primitive.

### 2026-09-25 · rings, rakes and the thing you cannot see through glass

- **A rim is a RING, not a disc.** The cabin's turned bowls had a
  solid "rim" cylinder over a "hollow" disc that sat under it, inside
  the body — flat-topped cylinders on the sheet, the water buried.
  `make_lathe` takes a closed profile with an inner radius (the
  Wheel precedent): `[(0.104, 0), (0.122, 0), (0.122, 0.02),
  (0.104, 0.02), (0.104, 0)]` is a lip; the hollow is a thin dark
  disc on the body's top INSIDE it, the water a thinner disc on
  that. Same for the Roberts sink: the chrome "rim" was a plate over
  the basin — four strips on the basin's top edge now.
- **A sheen on a sloped surface is a rotated box.** Ben's truck hood
  rises 4 cm over 1.47 m (vehicles.py profile); a flat 1 mm sheet at
  one height lies inside the body for most of its length.
  `make_rot_box(..., pitch=atan(rise/run))` — positive pitch drops
  the +x end; positive roll raises the +y end (`_rot3`). The same for
  glows on windshield rakes: for a hatch nosed north the rake runs
  from (nose-1.10, 0.99) up to (nose-1.85, 1.47); roll =
  -atan2(0.48, 0.75), the patch's centre 1 mm along the normal.
- **Nothing in this pipeline is transparent — do not build what only
  glass would show.** The Civic's lit phone "between the dash and the
  windshield" was 1.2 m inside the body's box: invisible, and the
  buried-detail audit's biggest hit. What a lit phone in a dark car
  looks like from outside is a glow on the glass, so that is the
  object: one patch on the rake. Ask what the camera sees, then
  build that.
- **A detail keyed to an old draft's anchor stays behind when the
  anchor moves.** The asylum votive went from the corridor wall to
  the counter (09-22); its wax runs and pool stayed at the S wall,
  1.1 m inside it. Keep a detail's coordinates on the anchor's
  variables (`votive_x, votive_y, votive_z`) so it travels.

### 2026-09-24 · the exporter update that made 30 rooms white

- **Vertex colours are not exported by default any more.** Newer
  glTF exporters dropped `export_colors` for `export_vertex_color`
  (default 'MATERIAL': colours only for meshes whose material reads
  them). This pipeline has NO materials, so a rebuilt GLB came out
  colourless and Godot drew it white. Every export path now asks for
  'ACTIVE' and for colours on material-less meshes
  (`_props.geometry.gltf_color_kwargs`); `glb_color_check.py` proves a
  built GLB carries COLOR_0. Any NEW export path must use the helper.
- **…and then the colours came back WASHED (same day).** COLOR_0 is
  linear by the glTF spec; after the update the chain wrote our
  colours unconverted, so everything rendered lifted toward white
  (0.5 → 0.73). Measure, don't guess the version: every export now
  goes through `_props.glb_colorfix.postfix(path, bpy)`, which reads
  the file back and linearises COLOR_0 only when it is unconverted.
- **Correction (same day): the files were right.** Blender 5.2's
  exporter writes COLOR_0 correctly (normalised u16, linear). What
  changed is Godot's import DEFAULT material for a material-less
  primitive: it no longer uses the vertex colours. Every locale now
  runs `scripts/VertexColorGuard.gd` (from MoodCycler) to switch
  vertex_color_use_as_albedo on for surfaces that carry colours. A
  locale scene without a MoodCycler must call it itself.

### 2026-09-24 · the glass cases were solid blocks with the product inside

- **The picture-window rule applies to every case.** A (r,g,b,0.35)
  "glass" slab renders opaque — and most glass-front fixtures were
  worse: a SOLID body with the product modelled inside it. The kwik
  stop's four cooler doors hid 95 objects each; the kits' hot-food
  case, pizza warmer and donut case (15 rooms), the Board Lords deck
  wall (28 decks behind a lavender wall), Jiggles in the crumpled
  barn's cabinet, the proofer, the vending machine, the file cabinet.
- **Build the shell, seat the product, leave the glass out.**
  `_props.structure.make_case_shell(prefix, center, size, color,
  open_face=…)` builds five panels with the same outer extents as the
  old solid box (top/bottom full, sides between them, back between
  the sides — faces touch, nothing overlaps). Shelves span side to
  side (and to the back panel) so they are supported; the product
  sits ON them (six-packs had hung 4 cm over their shelves, pizzas
  overlapped, pies overlapped — all hidden while the body was solid).
  The glass is two thin pale GLINT strips running frame to frame.
- **What hung on the glass goes with it.** Emile's photograph and its
  plaque were on the ice freezer's glass; the fog overlay and the
  wiped streak were decals on it. A centre mullion now carries the
  photo; the decals are gone (the support audit exempts decals — grep
  for "on the glass" when a pane goes).
- `make_window(see_through=True)` — frame + mullions + glints, no
  glass, no warm pane — for a window something must be SEEN through
  (the cabin's crow on the outside sill).

### 2026-09-19 · THE BAKERY, DRAFT 4 — the helper that drew slabs, and the clips the recorder waves through

The thirteenth room of the backgrounds pass (lore/_VISUAL_PROGRAM.md
§3): hans_bakery_back_kitchen, THE TABLE of vol 7.

- **A helper's output is geometry; read it before trusting it.**
  `make_cord_run` built each of its two segments as an axis-aligned
  box sized (|dx|, |dy|, |dz|) — a cord from a desk to an outlet was
  a SLAB on the wall, and its midpoint sat at half the lower end's
  height, so a counter-to-outlet run was a 0.4 m plank behind the
  counter. Eleven rooms shipped that way this week. The recorder
  boxes a straight tube by the same bbox, so no audit could tell the
  difference: the audit sees envelopes, not shapes. Fixed in the
  helper (two straight `make_tube` runs meeting `sag` below the
  lower end; sag 0 → one run), which fixed every room at once — the
  kit is the place to fix a kit defect, never the call sites.
- **"clean (403 objects)" is not "no clips."** The overlap gate has a
  threshold, and this room passed it with the counter's corner inside
  the table's north end, the prep table's edge inside the side chairs,
  the speed rack under the window chair and a floor plant standing in
  the counter. Before a draft pass, walk the footprints by hand for
  the big pieces (table · counter · racks · chairs) — extents on a
  line each, the way the counter comment does — and move what shares
  floor. The gate catches props into props; it does not catch a room
  that was laid out twice.
- **Cut the wall for the window that reads through.** The pass window
  was a steel frame on a solid wall. Cutting the segment (two piers,
  a spandrel, a lintel) and building the closed front of house behind
  it — the display case, one table, the street pane's pre-dawn grey,
  a floor and a ceiling of its own — gives shot_establish_b (down the
  table to the door) a second room in depth for the price of ten
  boxes. The FOH floor and ceiling start where the room's slabs end
  (y -0.2), or the recorder reports the seam.
- **Chairs at a long table need their own spacing pass.** Ten box
  seats 0.40 wide at 0.65 spacing with the fifth pair 0.40 from the
  fourth; the kit chair is 0.42. Space by the seat width the KIT
  emits, not the width the boxes had; and Roy's chair is w=0.44 in
  the dark wood so the head of the table reads at a glance.
- **A grade is a sloped top, not a staircase (cabin_road, same day).**
  Four gravel slabs at four heights had 20–40 cm risers between
  them, and every flat wear disc on them floated at one edge. A road
  section is a `make_prism` along X whose (y, z) polygon slopes from
  the last section's edge height to the next (`road_prism`), and a
  wear sheet on it is a thin parallelogram prism riding the same
  slope (`road_sheet`). Yawed sections are laid END TO END along
  the heading (centre = last end + half-length · (sin, cos)), never
  at eyeballed centres — the first try left the bend and the upper
  run 1.6 m apart laterally and a Sitka standing in the road. The
  recorder boxes a yawed prism unyawed, so its envelope is loose:
  read the printed boxes, don't trust a "clean" for the joints.
- **Anything lying on the road gets buried when the road rises.**
  The tire-line boxes (z 0.033) ran 2.7 m into the new fill. When a
  surface moves, grep for every object that sat on it.
- **A road box ends at the curb (board_lords, same day).** Main ran
  under both sidewalks (y -8.7..-0.2), so the LANE rule — a car's
  centre within 1.4 m of the road's long edge — could not be met by
  any car that was not on the sidewalk, and the 09-07 "move it to the
  curb" had put Finn's truck ON the sidewalk to satisfy it. The road
  is the strip between the curbs; sidewalks and curbs are their own
  slabs beside it.
- **A squashed blob is a full sphere to the recorder.** `make_blob`
  with squash 0.22 on a floor is a 0.15 m clip in the gate. A shallow
  mound is a lathe (`[(0,0),(r,0),(0.9r,h/3),(0.6r,0.75h),(0,h)]`).
- **Props are placed against furniture by COORDINATE, and furniture
  moves (finn_apartment, same day).** The desk moved to the east
  wall on 09-07, the bed north on 09-10; the phone, the notebook,
  the reader and the headset stayed at the old numbers — two beside
  the desk in the air, two hovering 10 cm over the perch chair — and
  the desk-lamp practical stayed at the old lamp. Nothing gated it:
  a floating prop overlaps nothing, and the orphan gate's 1.5 m
  drift is wider than a desk. When a piece of furniture moves, grep
  the builder AND the tscn for everything that was set against it;
  better, anchor props to the furniture's variables (`DESK_X`,
  `BED_Y`) so they move with it.
- **Two builders of one building must share a plan (the Missing
  Link, same day).** The interior's door is centred in a 7 m front;
  the exterior's door is at the east end of an 8 m front; the
  interior's east pump stood in front of its own entrance while the
  exterior's pumps sit west of the door. Each scene passed every
  gate alone. When a place has an inside and an outside builder,
  write the plan once (front width, door x, window x's, the pump
  island) as shared constants and let both read it — recorded as
  both rooms' draft-4 target.
- **The arcana sets were dressed by coordinate and never walked
  (six rooms, one afternoon).** Natalie's sofa in the door's swing;
  the New Orleans office's modesty panel at the sitter's knees and
  its cabinet across the back door; the Tower apartment's whole
  window wall inside the wall; Houston's glass office drawn inside
  out; the bungalow's laptop inside a CRT and its two floor lamps
  sharing names. None of it gated: a thing inside a wall overlaps
  only the wall (exempt), a thing in the air overlaps nothing, a
  chair facing the wrong way is geometry like any other. Before a
  primitive pass on a template room, walk the plan on paper: each
  big piece's extents on a line, the door swing, which way every
  chair faces, what each practical sits on. Ten minutes; it found
  more than the pass itself in every room today.
- **A vendored builder can still use the kit.** build_bungalow
  carries its own make_box/make_cyl so the recorder can rebind
  them; `from _props.geometry import make_lathe, make_tube` beside
  them works, and the stubs record the kit's meshes as usual.
- **TETHER EVERYTHING (2026-09-22, the user's sentence: "lots of
  objects floating, not tethered to walls or tables or floors").**
  A cord reaches the ceiling PLANE (z = ceil_z, not ceil_z − 0.05).
  A wall-hung thing's back face is at the wall's FACE (wall plane
  ± 0.10 − its own half-depth), not at the wall plane. A shelf has
  uprights or brackets; a hanging pot has a hook that reaches the
  bar; a stool seat has a post and a foot; a sign on a roof has
  posts. Before committing a room, run `support_audit.py <locale>`
  — it lists what hangs on nothing, lowest member first.
- Cue-word discipline, again: `matches_for` splits names on `_` and
  CamelCase and matches PARTS whole — Wear_Grip, Wear_Kick, Wear_Edge,
  Hemlock_*, FOH_* carry none of box/bag/bowl/crow/hands/mixer/window/
  light/coffee/brioche/brotchen/chapbook, and the marker gate stayed
  at 0 misaims across 18 markers.

### 2026-09-17 · THE CABIN, DRAFT 5 — the primitive upgrade on the most-seen room

The visual program's first background pass (lore/_VISUAL_PROGRAM.md
§3): cabin_interior, 31 placements, one locale deep.

- **A fixture is a PROFILE, not a stack.** The stove was three
  cylinders (a water heater); it is one `make_lathe` — ash lip, the
  belly's swell, the waist, the plate — on four turned legs, with a
  pipe that rises, elbows (`make_tube`) and enters the wall through
  a thimble. The same move for the kettle (shoulder, knob, spout and
  bail as tubes), the oil lamp (font, flared chimney, a tin shade on
  three chains), the hurricane lantern (globe, vented cap, bail), the
  basin and pitcher, the firewood basket, the mason jars (with
  contents at four levels). Ten profiles replaced twenty-two boxes
  and cylinders and the room's silhouettes changed more than any
  prop pass did.
- **Use the kit before building the thing again.** The east bed and
  the desk came from `_props/furniture` (`make_bed`, `make_table`) —
  turned legs, aprons, a stretcher, a made bed — and the vigil chair
  from `make_chair`. Upholstery is chamfered boxes with rolled arms
  (`make_cyl` along X) on turned feet.
- **A kit piece can stand in a marker's line.** `make_bed`'s default
  headboard rose at the head of the east bed and stood between
  `shot_insert_chest` and the chest (vantage_obstruction --markers
  caught it: OCCLUDED by EBed_Headboard). `headboard=False`; the
  marker gate is the reason a rebuild is safe.
- **Same-assembly parts share the prefix, or the clip hunt flags
  them.** `Kettle_Bail` × `Copper_Kettle` was the pass's one clip;
  `Copper_Kettle_Bail` is not. Name the parts after the assembly
  before running the audit, not after.
- **A narrow table found the kit's stretcher floating.** `make_table`'s
  single centre rail ran between no legs — it hung at 16 cm and passed
  in four kitchens because their tables were wide enough for the
  grammar's nearest-support search to find something. The cabin desk
  (d 0.60) failed it. The kit has an H-stretcher now (two side rails
  leg-to-leg, a cross rail between them); five locales re-audited at
  FLOAT 0. A gate that trips on the fifth use of a helper is telling
  you about the helper.
- **D3 for a room with no wires is what it burns.** The kerosene can
  and funnel inside the door, the match tin and wick scissors on the
  side table, the spare chimney in its paper, the lamp's shade, the
  stovepipe thimble. The infrastructure pass is the same question in
  every room: what is this plugged into.
- **Lena's apartment, draft 4, same day, same method.** Kettle,
  faucet (a gooseneck tube), coffee cone, grinder hopper and crank,
  stove knobs and oven bar, the seventies pedestal, the side-table
  post, the nightstand pull — lathes and tubes; couch and window
  chair chamfered with rolled arms on turned feet; the fridge's seam,
  pull, and a photo under a magnet. D3 here is WIRES: a switch by the
  door, outlets at 0.30, and a cord from every electric thing (the
  heater, the fairy string, the fridge, the floor lamp the dressing
  pass had named and never built). Bedroom wear is one side of a
  shared bed. The switch first landed in the door opening (x 0.65;
  the opening runs −1..1) — a plate belongs on a wall segment, and the
  shell's own numbers say where those are.
- **The Millers' porch, draft 3 (2026-09-18): a draft-2 set has props
  and no history.** Turned balusters on a bottom rail, the rocker on
  curved runners (a `make_tube` arc, legs down to it), the wicker's
  weave as alternating bands, a globe lamp on its canopy, the pickup
  from the vehicle kit. Then the three passes the set had never had:
  WEAR (three worn paths to the porch's three destinations, the
  runners' pale arcs, cup rings, the mat's scuff, bark litter), D3
  (the porch light's switch, the fan's pull chain, a hose bib with
  its coil — a 25-point `make_tube` spiral), D5 (wire fences down
  both property lines, a treeline past the yard so the screens look
  at something). A rocker's cross-stretcher between no legs floated
  the same way the table's did: rails go leg to leg.
- **Cosmic Comics, draft 4 (2026-09-18): density is not history.** The
  shop had 700 objects and no wear, no wires, no street. The spinner
  pockets are U-wires now, the grail dome a dome, the bell a bell, the
  stool and the new-arrivals table from the kit; the first wear pass
  (door→bins→register worn into the checkerboard, the counter's elbow
  strip, bin-base scuffs, the stool's ring, tape ghosts on the glass);
  the switch, the register's cord, and the corner CRT that the scene's
  blue fill light had been standing in for since the rig pass — built,
  plugged in, glowing; sidewalk, curb, a parked car, a streetlamp and
  the storefronts across, so the window looks at a street.
- **The back office, draft 4, same day.** Turned desk legs and an
  apron, the monitor on a foot and neck, drawer pulls and labels, the
  bulb as a bulb on its socket with a chain and a pull, the carafe and
  the chair seat as profiles; the first wear (entry paths, the casters'
  oval, the forearm patch, coffee rings, ink, pin holes); a power strip
  under the desk and a cord from everything that plugs in. A handle
  added to the safe's door stood behind the longbox stack from the
  `insert safe` lens and became the insert's subject — dropped; a new
  part on a cued object is a new subject for the cue's marker.
- **Maya's and Sam's bedrooms, draft 4 (2026-09-18), the same day.**
  Turned desk legs and aprons, real lamps (weighted base, neck, cone
  head, bulb), pulls on every drawer, Maya's perfume bottles as
  bottles and her record player with a record and a tonearm, her
  hamper a lidded basket, HER DOOR (the shell had an opening and no
  leaf — stickers on it); Sam's kit chair, one sat-in beanbag, the
  skateboard leaning on trucks and wheels, the fan's pull chain.
  First wear in both; a switch, outlets and five cords each; and the
  backyard through both north windows from one new helper
  (`detail.make_backyard_view`: lawn, board fence, a tree, a
  roofline) — the vol 6 bedrooms all look at the same yard.
- **Centro Grocery and the school field, draft 4 (2026-09-18).** The
  store: wire shopping carts (a local helper; the class goes to
  `_props` on its third room), a cone that is a cone, round fruit, the
  produce scale with dial, pan and chains, lathed queue posts, wheels
  on the hand truck; the first wear (entry path, both aisle lanes,
  endcap scuffs, the belt's centre, the wet spot, cart lines, the
  cooler door's arc); cords to a floor box, the EXIT sign, the
  compressor grille, a floor drain; the lot outside the storefront.
  The field: tapered light poles on base plates with conduit and a
  transformer box, hooded lamps, chain-link that reads, four kit
  vehicles, Eileen's chair a folding chair; an exterior's wear is
  where the grass is gone (the band between the hashes, the goal
  mouths, the dirt under the benches, the sideline path, the gate's
  tread); the field house's door light, so the corkboard is read
  under it.
- **The Kowalski kitchen, the Caldwell porch and the vehicle cab
  (2026-09-18).** The kitchen: a gooseneck faucet, burners and knobs
  and an oven bar, the pendant as canopy + cord + shade + bulb, a
  pull and a photo on the fridge, shakers; Daisy's spot and her hair
  on the couch; two switches and three cords; the backyard through
  the sink window and the neighbour's mower through the east one —
  and the scene's "overhead fluorescent" practical, in a kitchen with
  no tubes, became the pendant's bulb, with the under-cabinet light
  Anita sits by (the only light in ch19) lit at last. The porch: the
  same rocker and baluster grammar as the Millers', the carriage lamp
  caged, spokes on Maya's bike, the slow car from the kit, a hedge
  and a streetlamp. The cab: treads and lugs, the sedan from the kit,
  a planked picnic table with initials, the heel-worn mat, the
  bolster's shine, the dust line, a door ding, the charger cord.
- **Things outside stand on the ground they were given.** A mower set
  at a cabin-floor height floated over a lawn at −0.03; FLOAT caught
  it. Exterior props take their z from the slab under them.
- **The recorder boxes a `make_tube` by its whole path.** An L-shaped
  cord over a counter's edge and down its back has a bounding box
  that swallows the counter, and the clip hunt says so. Cords and
  pipes that turn are several straight tubes, one per leg.
- **A kit vehicle is longer than the boxes it replaces.** Dale's truck
  from the kit put `shot_insert_truck`'s lens inside the body, and the
  Tacoma's nose reached into the field house; both moved. Re-run the
  marker gate after every kit swap — the kit's silhouette is the
  point, and it is bigger.
- **The cue-word rule is general, and it is about every SECONDARY
  object.** `Cord_Laptop` joined the laptop's cluster and dragged its
  centre to the floor, so the desk top stood between the lens and the
  laptop; a kit chair's back rail stood between the lens and the
  monitor after the chair got taller. Cords, outlets, switches, wear,
  stickers and patches are now named `Cord_1`, `Outlet_N_1`,
  `Wear_Forearm`, `Sticker_0` — never for the thing they serve — in
  all seven rooms this week; and a chair that stands in a cue's line
  gets pushed out and turned, the way a chair is left.
- **A wear object must not carry a cue word.** `Wear_Path_Door_Bins`
  made `[shot:insert door]` resolve to a floor stain, and the marker
  gate reported the door insert OCCLUDED by a comic. Wear, stains and
  bands are named for the wear (`Wear_Path_Entry_Bins`), never for
  the object they lead to.
- **Draft 6 is in the builder's docstring** (the loft, the counter's
  face, the seven chairs told apart) and the contact sheet decides
  what draft 7 is.

### 2026-09-05 · DETAIL DRAFT 1 — the primitive layer was the ceiling

User: "3d scenes are still feeling real primitive. basic cubes and
rectangles when the objects and environments need far more detail
and complexity." Diagnosis: `_props/geometry.py` offered a box, a
cylinder, a chamfer box, a wedge, a gable, a taper and a blob. Every
locale — model chapters included — is a pile of those. The diner is
910 calls of the same two shapes; it reads because of DENSITY, not
because anything in it has a silhouette.

- **Five primitives now exist. Use them before reaching for a box.**
  `make_lathe(name, center, [(r, z)...])` for anything round in
  plan (bottles, basins, posts with caps, insulators, balusters,
  shrubs, tires); `make_prism(name, center, polygon, length, axis=)`
  for anything with a PROFILE (a car body from the side, a W-beam,
  a roof with eaves, an L-plan, a stair stringer) — the profile
  plane is perpendicular to the axis (Z→xy, X→yz, Y→xz);
  `make_tube(name, path, r)` + `catenary(a, b, sag)` for lines with
  thickness (wires that sag, pipes, rails, limbs, chains, hoses);
  `make_rot_box(..., yaw, pitch, roll)` for anything not square to
  the world (leaning posts, slumped planks, a door standing open);
  `make_heightfield(name, origin, cell, heights)` + `rolling_heights`
  for ground that is not a plane.
- **A primitive that is not in `_RECORDERS` does not exist.** The
  audit recorder maps helper names to bbox recorders; an
  unregistered `make_*` resolves to a no-op stub and the object is
  invisible to overlap, aim, vantage and obstruction. Same for a new
  `_props` module: it must be on the recorder's composite whitelist
  (vehicles and buildings were added this pass). Register first,
  model second.
- **Composites are where the detail multiplies.** One car helper
  rebuilt (`vehicles.make_car`: profile body, lathed wheels, seams,
  handles, mirrors, lights, grille, wipers) upgraded eleven vehicles
  across five sets in one commit. `buildings.make_ranch_house`
  (gable prism with eaves and shingle courses, siding courses,
  trimmed windows with sills and shutters, paneled door, turned
  porch posts, chimney, gutters, downspouts, garage) upgraded
  fourteen houses. When a class of object appears in three locales,
  it belongs in `_props`, and the pass is made there.
- **Same-assembly parts are exempt from the overlap gate; name them
  so.** A prism body's bbox is the whole car, so a phone "on the
  dash" clips unless it shares the car's prefix (`Civic_Phone`).
  The grammar forgives parts that share a name prefix; a detail that
  lives inside an assembly's bbox takes the assembly's prefix.
- **Detail draft 2 targets** (recorded in the roadmap): the cab's
  interior (lathe the wheel as a loop, the cup, the knobs; chamfer
  the seats and dash), a furniture kit (chair with turned legs,
  table with apron, lamp with shade) for the nine new interiors, the
  Meadowlark water tower and streetlamps lathed, road bends as
  yawed prisms, ground as heightfields under the road sets, and a
  chamfer pass on every interior's furniture boxes.

### 2026-08-12 · SHARED-HELPER AXIS CONVENTIONS — twelve counters and six windows were built rotated 90°

- **`make_counter(prefix, anchor, length=, depth=)` puts `depth` on
  X and `length` on Y.** Read casually, "length 2.40, depth 0.70"
  sounds like a 2.4m run against the wall — it builds the opposite:
  0.7m along the wall and 2.4m jutting into the room. **Twelve
  counters across the game were authored that way**, including the
  New Orleans bar (7m of it running north-south, 1.65m through the
  wall, all five stools embedded in its flank), the Pit Stop's
  lunch counter (through the pass-through partition AND the prep
  table) and the shared kitchen template replicated in eight
  houses.
- **`make_window` spans X — it is built for a NORTH or SOUTH wall.**
  Six locales put windows on east/west walls, where the glass laid
  itself across the room and 0.6m into the plaster. Both helpers
  now take `axis=` ('X'/'Y'), defaulting to the old behavior, and
  `make_counter_bullnose` matches.
- **How to not repeat it:** when calling a shared helper that takes
  two horizontal dimensions, work out which is X and which is Y
  from the SOURCE, then sanity-check against the fixture's own
  satellites — if the stools/sink/register spread along X, the
  counter runs along X. The overlap audit catches the collision
  cases, and a geometric check (a counter against a wall must run
  PARALLEL to it) catches the rest in one pass.
- Related, same day: eleven `make_window` calls passed `center_z=0`
  — the anchor is a CENTER, so those windows sat half-buried in the
  floor. Helper docstrings now say so explicitly.



### 2026-08-11 · ROTATING MACHINERY — the circle must be perpendicular to the axle

- **Three distinct paddlewheel bugs shipped in three builders.**
  Riverfront: axle along X but the blade circle built in the XZ
  plane (rotating about Y) — a quarter of every revolution swung
  blades 1.1m through the stern into the dining room. Diner: the
  fore-aft circle offset (`rx`) was computed and NEVER USED — all
  8 blades stacked in a vertical column through the hub, diving
  under River Road. Graustark: the paddlebox named outside the
  hull's assembly prefix. **Rule: for any wheel/fan/turbine, write
  the axle axis in a comment, then place every blade at
  `center + r*cos(ang)` and `r*sin(ang)` on the two axes
  PERPENDICULAR to it — and check that both offsets are actually
  used.** The overlap audit catches the failure as blades in
  walls/roads.
- Corollary: name every part of a machine into ONE assembly prefix
  (PW_*, Carousel_*, Wagon_*) — the audit excuses same-assembly
  contact, and a machine split across prefixes drowns real finds
  in its own construction.

### 2026-08-11 · AUDIT STUBS — a recorded object must survive being USED

- **The overlap/geometry audit's recorder returns stood in for real
  Blender objects with a bare `SimpleNamespace(name=...)` — and any
  builder that then TOUCHED the return (`obj.data`, `obj[i] = x`,
  `palette[helper_return]`) crashed out of main(), silently dropping
  the rest of that builder's geometry from the audit.** Graustark,
  riverfront and the DINER all measured through the crash-fallback
  path for the audit's whole life — riverfront was recording 141 of
  its 4639 objects. Fix: `_obj_stub()` returns a `_StubVal` (the
  universal float-subclass stub) with `.name` pinned; `_StubVal`
  grew `__setitem__` and `__index__`. All 110 builders now complete
  main() with zero partials — treat any future "partial:" line as a
  stub-fidelity bug to fix THAT DAY, not noise to read around.
- **Corollary: coverage jumps cost O(n²).** 4639 objects = ~10M
  pairs; the per-pair regex battery ran minutes per locale. Classify
  each NAME once (hoisted flag tuple), then sweep-and-prune on
  sorted min-x with early break. --all over 110 builders ≈ 1 min.
- **Calibrate grammar against the model chapter, then trust it
  elsewhere.** The diner (best-verified space in the game) reporting
  130 clips meant the grammar was missing construction classes, not
  that the diner was broken: funnels pass through decks, tubs sit in
  sinks, partitions join stall walls, seats tuck under counters,
  ruins are rubble. Each excuse is BOUNDED (tuck ≤0.30, wall-join
  ≤0.30) so waist-deep burial still reports.

### 2026-08-09 · RECOGNIZABLE OBJECTS — a bottle is a silhouette, not a tube

- **User: "the bar, all the bottles are cubes. make bottles, make
  cans, make recognizable objects for all the scenes."** The bars'
  bottles were single fat cylinders (r 0.05 × h 0.30 — a 10cm-wide
  tube) — under the dither they read as extruded blocks. The new
  `_props/objects.py` vocabulary: make_bottle / make_liquor_bottle /
  make_wine_bottle (body + shoulder taper + neck + cap),
  make_can (body + chamfered rims + lid), make_drinking_glass /
  make_pint_glass (tapered walls), make_mug (+ handle), make_jar,
  make_plate, make_bowl. Real-world sizes; callers pass the surface
  z the object STANDS on.
- **Converted this pass**: new_orleans_bar (60 shelf bottles),
  foxhole_bar (42), daigles_roadhouse, el_rancho table bottles,
  foxhole dressing-room vanity, carnival lot Roy's bottle, faust's
  vitamin bottle, kwik_stop's soda pyramid (2-liter silhouettes),
  and the DINER's three bar shelves inline (vendored builder — no
  _props import; body/neck/cap stacks with its local make_cyl).
- **Already good, left alone**: bungalow wine bottles, ember_ash
  bourbon, darkroom chemistry jugs — they had real silhouettes.
  Pill bottles and spray bottles ARE plain cylinders; don't "fix"
  them into liquor bottles.
- **The rule going forward: any object a hand can hold gets a
  silhouette with at least one diameter change.** A tube is a pipe;
  a box is a carton. If the name says bottle/can/glass/mug/jar, it
  comes from _props.objects.



### 2026-08-04 · de-Minecraft vocabulary + the view-direction sign bug

- **The playbook demanded shapes the module didn't have.** The
  primitive-selection table named `make_sphere` for years while
  geometry.py shipped exactly two axis-aligned prims — so every
  "wrong" column in that table was what actually got built. When a
  doc says never-do-X and the tooling only offers X, the tooling is
  the bug. Six new prims + `_props/trees.py` close it.
- **Winding is computed, not hand-tracked.** Every new prim runs
  `_fix_winding` (face normal vs outward-from-center) — validated
  headlessly: 9 prims, all closed manifolds, 0 inward faces, 0 open
  edges, without opening Blender once.
- **The audit's camera forward had a sign error** (`-cos` for
  `+cos`): every preset except yaw-180 was measured looking
  BACKWARD. Fixed and validated two independent ways (a preset
  comment naming its subject NW; the louisiana screenshot's void
  matching the true south view). Consequence found immediately:
  **14 'fixed' exteriors still had their old Sky wall standing
  9-36m out IN FRONT of the new far bands** — deleted in all of
  them, plus two paper-thin cardboard ridges. Occluder detection
  (thin horizon slab WITH geometry behind it) is now a permanent
  audit check.
- **louisiana's preset faces SOUTH** — the 1200m extension went
  north, behind the camera. The highway now runs -1200..+1200 with
  poles, guardrail and treelines both ways: cuts in either
  direction read.



### 2026-08-03 · tail wave · wholesale re-themes and the stale-preset class

**What happened.** The closing tail of the hero-prop arc (final 40
low-traffic locales) surfaced two failure classes ABOVE the prop
level:

1. **Wholesale wrong building.** `pit_stop_interior` was a
   convenience store while every scene in it is a diner (grill,
   pass-through, back booth, waitress). `chillwave_interior` was a
   synthwave cocktail lounge while the scenes are a cedar slowstick
   shop. A generated template can be internally rich and still be
   the WRONG BUILDING — prop-level patching can't fix it; re-theme
   the whole build from the prose and re-light the tscn to match
   (the lounge's neon practicals + purple ambient would have made
   the cedar shop look haunted).
2. **Preset aimed at a disabled builder.** `dambrosios_formal`
   framed the NE formal-dining annex — whose builder had been
   commented out of `main()` weeks earlier when formal dining moved
   to the west extension. The camera was pointing at an empty room
   and nothing warned. When a builder is disabled, grep
   `Background3D.gd` for presets that reference its coordinates in
   their comments; when adding a preset, note WHICH build function
   dresses the framed zone.

**Also proven again:** scenes that move between rooms of one build
want per-room presets (`pit_stop_kitchen`, `salty_tome_kitchenette`,
`chillwave_backroom`) + per-node bg retags, not one wide default.
Cheap: annex zones (Salty Tome's kitchenette/office/alley) can be
appended to an existing build beyond its N wall — split the wall
for a doorway, extend floor/ceiling, and the single GLB carries
front + back + exterior exactly like the multi-floor towers.

### 2026-08-03 · vols 5-7 hero-prop sweep · parallel agents, every locale failed

- **The audit scales as a fan-out.** Four parallel read-only agents
  each took 4-5 locales with the same brief: grep the volume dirs
  for `3d:<preset>`, read every matching scene's FULL text, list
  named physical props, read the build script, report ONLY what's
  missing (with canon quote + suggested blender coords) plus
  contradictions. All sixteen top-traffic locales failed — three
  were the wrong ROOM entirely (Lena's "apartment" was a dorm cell,
  Board Lords was a board-game store instead of Kai's skate shop,
  vol7's Oregon road played over the Louisiana swamp set). Traffic
  rank is the right priority order; the next tier gets the same
  sweep.
- **Recurring failure classes to check first on any locale:**
  (1) office fluorescent tubes in homes/porches/cabins — the
  generated-script boilerplate leaks `build_ceiling_infra()`
  everywhere; the prose almost always names the real light (lamp,
  under-cabinet, oil lamp, pull-chain bulb, ceiling fan).
  (2) Round pedestal tables where the prose stages seating
  positions ("Mike's chair on the short side near the window") —
  a seating motif needs a RECTANGULAR table.
  (3) Props floated outside the walls or buried in them — comment
  says "room y 0..6.4" while ROOM_D=6.0; re-derive, don't trust.
  (4) The named hero object simply absent (Speak & Spell, Morse
  key, loose floorboard, clicking fan, communal table).
- **Wire the orphan twin before patching the wrong one.** The Gas &
  Go had a rich 21 KB build with NO tscn while its three scenes
  played over the FM-3411 fueling station. Same lesson as
  carnival_lot/parish_cemetery: check for unwired builds/tscn
  before adding geometry to a mismatched set.

### 2026-08-03 · hero-prop pass · the prose is the set dressing spec

- **Before calling a locale done, dump the FULL text of every scene
  that plays over it and list the named props.** The user's "polish:
  make sure hero props and scene details are in the scenes" pass
  found the prose specifies sets to a degree the build headers
  guessed at: the Missing Link canon names "two gas pumps, one of
  them retired in place," a WET ASPHALT apron, and the bench "under
  a metal awning" attached to the diner (I'd built a freestanding
  municipal shelter on gravel). Briar Falls names the brown-brick
  building, the vending machine, the dangling pay-phone receiver,
  the trailhead sign-in box THE DOG IS STARING AT, the three-table
  shelter with one table off-square, the falls "in two stages" right
  below the rail with a red ribbon + 707 key tied to it, and the
  blue minivan with faux wood trim. None of that is optional — the
  camera line and the prose line land in the same frame.
- **Set-reuse has a canon ceiling.** carnival_lot (sun-bleached
  midwest lot) served the Cliffside Circus refs structurally but the
  prose says "more like a bordello or gaming parlor… built up along
  the edge of a cliff" with the mermaid pool + rail — a bespoke
  build_cliffside_circus.py replaced the reuse. Same with Sapo
  Falls: the dream is CANAIMA (tepuis, dense dark green), not a
  temperate gorge — the backdrop is now a flat-topped tepui. Reuse
  by room type is the right first pass; upgrade to bespoke when the
  prose names features the borrowed set contradicts.
- **Interior hero props deserve their own vantage.** The crumpled
  barn's marionette cabinet (Jiggles the Juggler) + carved mermaid
  sign are the origin of vol2's whole Delores thread and were
  invisible in the exterior shot — crumpled_barn_int now frames them
  against the gable's inner face, and the interior ref dropped its
  equipment_shed reuse. When one location carries both an establish
  and a relic, that's two presets, not one.
- **Moving a hero prop moves the camera.** Every relocation above
  came with its preset re-derived in the same commit (bench →
  shuttle_bench origin/yaw; minivan parked on the old rest_stop
  camera spot → camera moved east; falls under the rail → pitch
  down). Geometry edits and CAMERA_PRESETS edits are one atomic
  change.

### 2026-08-03 · vols 1-2 3D migration · "VN backgrounds are 3d scenes"

- **The 2D-plate direction was rejected by the user** ("visual novel
  backgrounds are 3d scenes"). Never author a flat background image
  for a VN scene again — every bg is a `3d:` preset. If a locale
  doesn't exist, that's a build script to write, not a JPEG to
  generate. `vn_asset_audit.py` now prints every remaining 2D bg
  src as a per-ref migration-debt line so the estate is visible.
- **Set-reuse by room type is the cheap half of a migration.** 17 of
  28 refs landed on EXISTING locales (bar → new_orleans_bar, roads →
  louisiana_road, football → school_field_evening…) — instant wins
  on the Deck since those GLBs are already built. Match on room
  TYPE, not name; note the reuse in the audit doc.
- **One build, many presets.** New builders were chosen by cluster
  traffic and every one carries multiple CAMERA_PRESETS vantages:
  missing_link_exterior serves the diner front AND the shuttle
  bench (vol1's ×8 hottest bg); briar_falls serves five presets
  (lot/building/trail/overlook/picnic). An outdoor set with distinct
  zones is five backgrounds for one build's cost — design the zone
  layout around the shots before placing geometry.
- **make_locale_tscn.py had rotted while unused** — it referenced
  `PDPRiffmaster.gd` (doesn't exist; real script is PDRiffrocker.gd)
  and serialized mood_strata via `str(list)` (single quotes, invalid
  in .tscn). Fixed + extended with per-light `omni_range` overrides.
  Lesson: a generator no shipped file exercises is a generator that
  drifts — smoke-run it against a known-good donor before trusting.
- **Second wave closed the estate (same day): debt zero.** Nine more
  builds covered the last 12 refs; the whole vols 1-2 estate now
  runs on 24 new presets over 12 new builds + reuse. Two transfer
  rules that held: (a) an unreachable tscn is free coverage — check
  the unwired list (carnival_lot, parish_cemetery both got wired
  before any new geometry was considered); (b) "no bg node" legacy
  scenes split cleanly into inherits-by-accident (give them the
  obvious home: the six link_* diner sub-scenes) and black-on-
  purpose (montage/finale codas — leave them; the audit carries
  them as the known baseline, now 10).

### 2026-07-19 · wrong-room sweep CLOSED · seven builds + eight repoints

- **The sweep is done.** vol6's cosmic_comics_back_office reuse went
  29 → 10, and the surviving 10 (ch12/ch21/ch3_back_room/ch4) are
  scenes genuinely SET in Rick's back office. Verified by narrate-
  dump, not by grep. Any future "same room again" complaint in vol6
  starts from a clean slate.
- **A multi-segment scene can need FOUR different rooms.** ch19
  "The Chains" cut drive→porch→Ben's bed→Coach K's bed, all on the
  comic shop. Repoint scripts must assign per-SEGMENT in order, not
  per-file — a single find/replace would have put Coach K in a
  Civic. Sequence-list assignment (seq[i] on each match) is the
  pattern.
- **Dream rooms get dream proportions.** nightmare_cell ships a 3.4m
  ceiling on a 3.4×4.2 floor, a door slightly too small with NO
  inside handle, and a low camera angled UP (+0.183 pitch) — the
  wrongness is composed, not shaded. One caged-tube practical, a
  fill at 0.06, saturation 0.75. Single-source dread needs the pack
  fully clean (nightmare_hum = raw, neon OFF).
- **Emotional-center lighting: build the story's light first.** The
  Henderson porch's entire design brief was "the kitchen light left
  on" — one LITGLASS window among dark ones, with the Omni sitting
  in it at 2.2 while the porch lamp is OFF geometry. When a chapter
  names a light source, that fixture is the hero prop.
- **Deterministic scatter without RNG:** the red-dot wall uses a
  golden-angle spiral (i*2.39996, r=0.085√i) — organic clustering,
  reproducible builds, no random module (which would break the
  rebuild-equality check).
- **Batch donor-transform scales to 7.** One python pass generated
  all seven tscns from five donors (bedrooms←jesse, yard←school
  field, porch←caldwell, gym+cell←stockroom, shed←garage), with the
  same assert suite (1 Environment, exact light count, no donor
  string leaks, fresh uid). Keep picking donors by LOOK.

### 2026-07-19 · wrong-room sweep round 2 · three locales in one pass

- **The audit names lie; the scene text doesn't.** The reuse list
  said "Substation Nine" and "Ben's room" — the actual rooms behind
  those segments were the HENDERSON GARAGE (band practice, 6 segments
  across ch5/ch14/ch20 — Substation Nine is the bill they're playing)
  and the Kowalski BACKYARD. Always dump the narrate lines under each
  reused bg before designing the replacement locale, or you'll build
  the wrong room with full confidence.
- **One GLB, two presets is the cheap win for inside/outside pairs.**
  centro_stockroom carries both the ch18 2AM interior AND the ch10/
  ch16 dock-break exterior: build the apron + bumpers + dock face
  outside the open roll-up, then add a second CAMERA_PRESETS entry
  (`centro_dock`) on the apron looking back at the light spilling
  out. Two rooms of story coverage for one Deck rebuild slot.
- **Generate sibling tscns by transforming an existing one, not by
  hand.** The post-process stack is ~200 lines of boilerplate that
  must stay in exact BackBufferCopy order. A python transform of
  miller_garage.tscn (swap uid / glb path / node name / Environment
  block / light blocks / strata+pack via regex) produced all three
  scenes; assert-check count of Environment blocks, light count, and
  that no donor-name string survives. Pick the DONOR by look: the
  dusk garage donated to a dusk garage (accent colors carry over
  sensibly); darkroom's red-accent shader params would have leaked
  red into every mood of the bookshop.
- **Reuse an existing style pack when the recipe matches.**
  henderson_garage ships `garage_dusk` (built for miller_garage) —
  same dusk-through-open-door recipe, zero new MoodCycler surface.
  Only bindery_day and stockroom_fluorescent were genuinely new.
- **Open-door locales need the outside built.** The garage's
  establishing shot is FROM the driveway; the dock preset is FROM the
  apron. Budget geometry beyond the doorway (driveway + lawn +
  hoop; apron + lane stripes + waiting pallets) or the framing
  vantage stares at void.

### 2026-07-16 · Anny full-body base under the GNM heads

- **naver/anny is the licensed realistic-body answer** (Apache 2.0
  code, CC0 MakeHuman-derived assets in the native topology; PyTorch,
  runs CPU). `gnm_portrait.py` now forwards MakeHuman-style phenotypes
  (gender/age/height/weight/muscle/cupsize — needs
  `all_phenotypes=True`; gender axis: 0=male, 1=female) and welds the
  GNM head on. 13.7k verts, metric, A-pose, height along +Z in its
  native frame → godot (x, z, -y).
- **Its bone names lie about position** — the "head" bone origin sits
  at EYE level, neck03 at the chin. Never cut/anchor by bone position;
  find the neck GEOMETRICALLY (narrowest cross-section band between
  0.80H and 0.93H) and take anchors as fixed drops below that cut.
  A widest-band "shoulder" scan also fails: the spread A-pose arms
  win. Fixed offsets below the neck cut are the reliable anchors.
- **Skinning weights are the garment segmentation** — ARGMAX over
  summed zone-bone weights (torso/upperarm/forearm/hand/legs/feet/
  neck+head) gives every vertex exactly one zone; independent >0.5
  thresholds spike. Then cut CLEAN HORIZONTAL lines (hem/ankle/crew)
  in BOTH directions after decimation, snap nearby verts onto each
  line (real edge loops), and give every triangle ONE color at
  flat-shade time — per-corner colors fringe every boundary.
- **Weld = geometric cut + skin bridge loft**, not radius-matching:
  cut GNM at chin-0.032, cut anny just above its narrowest neck, seat
  with 12mm overlap, and loft a tapered skin tube from the anny neck
  up into the hollow GNM head. Auto-scaling the head to match neck
  radii distorts it — the bridge absorbs the mismatch instead.

### 2026-07-16 · GNM parametric heads → stylized hero portraits

- **Google GNM (github.com/google/GNM, Apache 2.0) works as an
  OFFLINE portrait-face generator for the Portrait3D GLB tier.**
  `godot/tools/portraits/gnm_portrait.py` samples its statistical
  head model with a crc32-seeded identity per character (same
  character = same face, forever), strips interior anatomy, paints
  flat vertex-color zones from GNM's SEMANTIC VERTEX GROUPS (skin /
  lips / scleras / irises / pupils / brow cores / a computed scalp
  mask + offset hair shell), then vertex-cluster-decimates and
  flat-shades. Decimation IS the stylization step — full-res smooth
  GNM is photoreal-adjacent and clashes; 6 mm clustering + flat
  shading lands it in the faceted diorama look.
- **The head rides a procedural anatomical body.** Portrait3D's
  auto-scale expects a ~1.8 m Y-up figure framed thigh-to-head, so a
  bare head won't frame. v1 hex-prism slabs read "too primitive" —
  v2 is LOFTED octagonal cross-sections on real anthropometry:
  sloped trapezius shoulders, chest→waist→hip taper (separate female
  measurement table: narrower shoulders, waist, hip flare), visible
  neck, tapered limbs with elbows/wrists, thigh-thicker-than-calf
  legs. Garment boundaries are crisp because each loft band is its
  own vertex group colored by the LOWER ring — no gradient bleed.
  Wardrobe is data: outfit tables ("waiter" shirt/tie/half-apron,
  "kwikstop" short-sleeve polo + name tag, "bomber" ribbed jacket +
  patches incl. a boxed alien-head) with a front_z(y) interpolator
  so chest dressing follows the torso taper instead of floating.
- **Software-raster previews catch winding bugs before Godot does.**
  The first pass shipped a black-fronted torso (hex prism side quads
  wound inward → lambert 0). The tool's --preview PNG made it obvious
  in seconds. Never write preview PNGs into assets/ — Godot imports
  any PNG it sees; previews default to system temp.
- **Hero GLBs are COMMITTED (not gitignored like locale GLBs),** so
  generated portraits ship on pull with no Deck rebuild. New files go
  in as `<name>_gnm.glb` beside the old art; the CharLayer mapping is
  the switch, so rollback is a two-line revert.
- **GNM is a build-time dep only** — clone it anywhere, pass
  --gnm-path (weights are bundled in its repo, ~53 MB; deps: numpy,
  absl-py, etils[enp], pillow for previews). Nothing of it is
  vendored here and the runtime never sees Python.
- **Lighting rigs key on GLB basename** — Portrait3D now strips a
  `_gnm` suffix before the CHARACTER_LIGHTING lookup so variants
  inherit their character's rig (Sam's sodium Kwik-Stop key).

### 2026-07-15 · killing shared-bed clones + the verify-before-repoint rule

- **One bed model copy-pasted across N rooms reads as one room
  reskinned.** An audit found the exact bed (frame+mattress+pillow+
  headboard at `-ROOM_W/4, ROOM_D/2`, headboard N) byte-identical
  across finn / kai / diego / lena, with maya on the same footprint —
  finn and kai were line-for-line clones. Palette + dressing had been
  varied in an earlier pass; that is NOT enough. Re-arrange the
  SILHOUETTE: change the WALL, the ORIENTATION (rotate 90°), the
  MODEL (platform vs floor futon vs queen-with-footboard vs
  captain's), and the HEIGHT. finn→raised platform on posts w/ under-
  bed crates; kai→floor futon (lowest); diego→NW-corner E–W; lena→
  queen+footboard; maya→under the N window. The ex-clone pair must
  become the two most-different beds, not two shades of the same one.
- **Move the bed → move its satellites.** Each room re-declared
  `bx, by` in `build_dressing` to hang a nightstand/clock off the
  bed; a bed move that forgets this strands the nightstand at the old
  spot. Grep every `bx`/`by`/`nsx` reference, not just `build_bed`.
- **Fixed VN cameras: check the new bed is still in frame.** These
  rooms use a fixed SE-corner cam looking NW. Beds pushed to the N/
  centre land centre-back (good); a floor bed in the SW corner reads
  as foreground (acceptable). If you shove furniture to a wall the cam
  can't see, you've hidden it — reason the vantage before committing.
- **A multi-bg scene on `louisiana_road` is usually a LEGIT exterior→
  interior transition, not a wrong-room bug.** The audit flagged
  ch22_foxhole / ch16_el_rancho as "road standing in for an interior";
  inspection showed they cut road→`foxhole_bar`→stage, road→
  `el_rancho_taqueria` — the road IS the arrival beat. Read the FULL
  bg list of a scene before repointing. The real reuse bugs are
  SINGLE-bg scenes sitting on a generic fallback (the whole beat is
  the wrong room, it never cuts away).
- **Repoint to an EXISTING correct preset before building new.**
  Graciela's ch1 kitchen (892 Ashberry = the Ramos house) sat on
  `cosmic_comics_back_office`; `ramos_kitchen_morning` already exists
  with a built GLB and is the same household. One-line bg swap, right
  room, and — because the GLB ships — it's live on pull with no Deck
  rebuild. Always check the preset table for a real match before
  authoring a whole locale.

### 2026-07-15 · the darkroom — a bespoke locale to kill a shared-bg bug

- **One `3d:` bg reused for two different rooms is a bug the player
  WILL name.** `cosmic_comics_back_office` had become the catch-all
  small-interior fallback for 29 vol6 scenes. Two of them sit
  back-to-back in the ch0 prelude: "Graciela's Bedroom" (892
  Ashberry) and "The Darkroom" (3017 Verbena). Same bg → the user's
  exact words: "the darkroom is the same as graciela's bedroom."
  Fix: build ONE of the confused pair as a bespoke locale and
  repoint just that segment's bg node — they become distinct and the
  complaint dissolves. You don't have to re-home all 29 reuses; you
  have to break the specific collision the player saw.
- **Find the real bg the JSON uses, not the text that MENTIONS it.**
  `grep "darkroom"` matched a dozen scenes that only TALK about the
  darkroom. The scene that's SET there is the one whose `interlude`
  label is "The Darkroom" and whose next `{"t":"bg"}` node names the
  reused preset. Scan `nodes[]` for `t==interlude` (setting label) +
  the following `t==bg` (`src`), not raw substring hits.
- **Red-and-black comes from the tscn, NOT the geometry vertex
  colors.** Give the GLB believable albedo (white enamel trays,
  steel enlarger, amber chemistry, near-white prints, matte-black
  walls) and let darkroom.tscn do the tint: Environment bg near-black
  + deep-red ambient (0.56,0.10,0.08 @0.5) + red fog, and a single
  red practical `OmniLight3D` (1,0.16,0.12 @3.0, range 5.2) sitting
  exactly on the visible `Safelight_Dome` mesh. Paint the walls red
  in vertex color and the red light has nothing left to do; keep them
  black and the safelight reads.
- **Bloom the fixture, don't brighten the room.** Set the safelight
  dome/lens and the enlarger red filter to near-pure red
  (0.90,0.11,0.09) and lean on the env glow (hdr_threshold 0.85,
  intensity 0.85) so those small parts halo. That sells "the only
  light in here is red" without raising the ambient floor.
- **Small room ⇒ mood must be clean, never a heavy filter.** The
  darkroom ships `default_style_pack = "darkroom_safelight"` (mood
  `raw`, lighting `scene_default`, blend_mode 0 = neon fully OFF) and
  a `mood_strata` of safe moods only. A neon/linework mood over a dim
  red set is the wireframe-nightmare failure again — the post-process
  must stay out of the way and let the practical carry it.
- **Cross-runtime camera math held.** SE-corner vantage: cam blender
  (1.05, 0.5) inside the light-tight door, target the enlarger at
  blender (-0.3, 3.4); godot yaw = atan2(cam_x-tgt_x, cam_z-tgt_z) ≈
  24.5°, pitch ~-6°. Wet trays land frame-left, enlarger centre-back,
  drying line overhead — all in one 64° frame in a 2.6×3.4 room.
- **New `.py` locale = Deck rebuild before it shows.** darkroom.glb
  is gitignored; until `build_scenes.sh` runs on the Deck the bg3d
  preset's `requires_glb` misses and the scene falls back to 2D
  black — WORSE than the reuse it replaced. Always ship the repoint
  and the rebuild command together.

### 2026-07-11 · compound-silhouette detail passes, headless-verified

- **"Not just boxes" is achievable in this pipeline.** A prop reads
  as a THING when it's 4-10 primitives with silhouette variety and
  per-part color: tripod = splayed leg cylinders + hub + body box +
  lens cylinder + glass disc; kudzu = wandering stem-cylinder chain
  + leaf-cluster spheres; gantry hoist = beam + trolley + chain of
  alternating-axis small cylinders + three-box hook. Single-box
  props are placeholders, not set dressing.
- **Author blind, verify headless.** godot/tools/blender/survey.py
  executes any build script with a stubbed bpy (AABB dump, top-down
  maps, spatial queries) and the scratchpad check_shots.py
  ray-marches every VN camera through the result. New dressing is
  only committed after the checker shows no camera-inside-object
  and no blocked hero shot. This is how detail passes ship without
  a Blender render loop.
- **A window is a wall segment, rebuilt in bands.** The booth row's
  river view (pass 5): replace the one solid segment box with lower
  band + glass band in mullioned bays + upper band + sill/header
  trim. The tscn collision wall stays untouched — you still can't
  walk through glass, and no collider edit means no gauntlet risk.
- **Two builders can silently share a footprint.** The regional
  dioramas land on plinth pads that the arcana-station sweep later
  built props on top of (Graustark city under the Chariot's truck).
  Before placing anything, query the ASSEMBLED scene (all GLB
  builders merged), not just the one script you're editing.

### 2026-07-02 · hero-pass wave 2 (diner / Gas & Go / Cosmic Comics)

- **Old scaffolds hide geometry bugs that only a polish pass finds.**
  The Gas & Go pass surfaced: a brand sign buried inside wall
  thickness, "windows" that were solid wall with glass panels buried
  inside them (no actual openings), a beer fridge interpenetrating
  lockers, and shelf "product" floating off non-horizontal shelves.
  When hero-passing an old script, audit openings and intersections
  FIRST — don't just add props on top.
- **Codegen scaffolds can carry the wrong fixture vocabulary.** The
  Cosmic Comics scaffold had a snack aisle and a donut display (Kwik
  Stop imports) in a comic shop. Check a scaffold's imports against
  the locale's actual retail vocabulary before extending it.
- **Canon prose is the best prop list.** All three passes pulled
  their densest details straight from the chapter JSONs (the grease
  clock at 3:47, the phone-ledger firebox, the manila envelope
  behind the slushie machine, the pickup + van hidden behind the
  car wash). Read the scenes before inventing dressing.
- **Contrast is a design axis at the geometry level.** Gas & Go's
  corporate register (one tint per planogram run, six cameras,
  queue rail, zero stains) vs the Kwik Stop's personal clutter —
  the same prop library expresses both. Decide the register before
  placing props.
- **Canon-negatives are props too (wave-5 addendum).** What the
  prose says is NOT there matters as much as what is: the Foxhole
  dressing room has ONE buzzing fluorescent (scaffold had two), the
  Miller porch has no ceiling fan and no second wicker chair, Lena's
  apartment has no radio ("the room's music is rain"), and the
  Gallatin Band does NOT play the Foxhole — they practice at Cosmic
  Comics, so zero Gallatin artifacts there. Check attribution and
  absences in the scenes before dressing a set.
- **Multi-room venues share a byte-identical palette block.** The
  Miller house and the Foxhole trio each declare the same constants
  in every file with a KEEP IN SYNC comment (verify with md5). One
  venue, N GLBs, zero drift.
- **A preset's NAME is not its volume or its room (wave-9/10).**
  `missing_link_interior` sounds like vol1's Missing Link bus-depot
  diner — it's actually Aud's vol7 Smolvud diner (vol1's is 2D-only).
  `bianca_kitchen_morning` / `ramos_kitchen_morning` /
  `grandmother_kitchen_morning` are three preset names for two rooms
  (the Miller kitchen and Graciela's kitchen), each a second camera
  on an already-built room — adapt the sibling byte-identically, don't
  rebuild. Grep the bindings; the name lies, the binding doesn't.
- **Rooms defined by absence are built as the negative of another
  room (wave-9/10).** The safehouse bedroom is the deliberate inverse
  of the Phase III captivity room (care not restraint, open door not
  locked); the hospital room's power is its loud absences (no flowers
  yet, Sunday morning). Don't invent a hidden Philip's-box object
  where canon supplies none — in an anti-captivity room a secret would
  betray the openness that defines it. The withheld list is the design.
- **Salvage an interrupted agent instead of re-running it.** When an
  agent dies (spend limit, server error) after writing but before
  reporting, check the working tree: if the file `py_compile`s, ends
  in a proper `main()`, and passes the stubbed-bpy smoke test with no
  duplicate names, commit it as-is rather than paying to regenerate.
- **Check the actual bg bindings before assuming rooms are shared
  (wave-8 addendum).** Grep the scene JSONs for `3d:<preset>` before
  planning a pass: "Temperance and Tower share the Montreal
  apartment" was wrong (Tower binds elicia_apartment, forty-five
  minutes away by metro), and the "three Hendersons at the table"
  dinner turned out to be two different scenes in two different
  yards. The binding is the ground truth; the catalog/manifest prose
  can conflate. Same-city sets that AREN'T one venue may still share
  a small city-register block — repeated by intent, documented as
  such (NOLA bar/room/office; the two Montreal apartments' narwhal
  decals).

### 2026-06-14 · world needs ground + roads BEFORE features

- **A locale is not a set of isolated detail patches.** Every locale
  build should start with TWO foundational functions before any
  buildings, vehicles, or props go in:
    1. `build_ground()` — a continuous ground covering the entire
       world area (~340m × 340m for the riverfront).
    2. `build_road_network()` — driveways, sidewalks, crosswalks,
       access ramps connecting every developed patch to every other
       developed patch.
- **Without these two**, the world reads as floating asphalt islands
  in a gray Godot-void no matter how much detail you pack into each
  individual feature. The user explicitly called this out: "roads
  don't look functional, look at all this null space."
- **Order in main()**: ground first, road network second, THEN every
  feature build overlays on top.

#### Topography per locale (vol5–7 canon)

CORRECTION on previous note: "flat" was wrong. The bayou locales are
**RELATIVELY** flat — they have geology and topography. They are not
perfectly-level planes. The `build_ground()` implementation MUST
respect each locale's canon topography:

- **D'Ambrosio's riverfront** (vol5) — relatively flat bayou bottom-
  land with raised road berms, drainage ditches at lower-than-grade,
  ground that varies a few inches between developed lots / scrub /
  river edge. Not perfectly level.
- **Harmony Creek Estates** (vol5/6) — relatively flat suburban
  lawns with some rolling terrain. Has a CREEK (per the name) which
  means a lower drainage channel running through. Each lawn rises
  slightly off the street to its house.
- **Graustark, TX/LA** (vol5) — relatively flat small-town main
  street, BUT canon: **half of the town sinks into a sinkhole**
  during the story. The sinkhole geometry must be supported by
  build_ground from the start — a tilted / collapsed crater section
  through the town centre, dropping perhaps 8-15m below grade.
  Adjacent buildings lean into the void. Plan terrain accordingly.
- **Smolvud, central OR coast** (vol5/6) — emphatically NOT flat.
  Cold rain forest with dramatic cliffs and structures built on
  wildly varied geology. `build_ground()` for Smolvud needs:
    · Heightmap-style terrain (varied Z), NOT a flat plane.
    · Cliff faces as stacked angled prism walls.
    · Coastal rocky outcrops (sphere clusters + angled boxes).
    · Switchback roads zigzagging up/down elevation.
    · Houses on stilts / perched on cliff edges (the dramatic
      vertical builds the canon calls for).
    · Dense evergreen forest with multi-sphere conifer canopies.
    · A coastline (water at the lowest elevation tier).
  Don't reuse the flat `build_ground` straight from riverfront — it
  will produce the wrong character entirely. Plan a Smolvud-specific
  ground module: `build_terrain_heightmap()` or similar, that
  samples a hand-defined Z(x, y) function and tessellates it.

#### Tools likely needed for Smolvud

- A height-sampling helper: `terrain_z_at(x, y)` returning the
  ground Z at any world coordinate, so every prop (tree, house,
  road segment) snaps to the right elevation.
- A make_cliff() helper: stacked angled prism walls that fake a
  vertical rock face.
- A make_stilt_foundation() helper: 4 cylinders descending from
  a house's footprint down to wherever terrain_z lands.
- A make_switchback_road() helper: zigzag asphalt with painted
  guardrails on the outside edge.

These don't exist yet — call them out when Smolvud begins, and
add to the helper library at the top of the build script.

#### Bayou-city features that are EXPECTED (vol5 Graustark + riverfront)

The user explicitly called out these as required to read as a bayou
city. Build them or it doesn't feel right:

- **Raised roads on low berms** — the road sits a few inches above
  grade so it stays drivable through rain/flood. Suggested visually
  by drainage ditches sitting LOWER alongside, not necessarily by a
  dramatic earthen mound.
- **Drainage ditches** on both sides of every road, with a muddy
  floor and patches of standing tannin water (the bayou water table
  is high, the ditches stay damp).
- **Sewer grates** at curb-line intervals (every 28-30m), steel
  frames with parallel slats.
- **Wear and tear on asphalt** — darker splotches, patches, cracks.
  Real bayou roads are not pristine.
- **Public parks and green spaces** — lawn, picnic tables, swing
  sets, benches, shade trees with Spanish moss, winding concrete
  paths, signage, trash cans.
- **Houses with porches and yards** (for HCE and Graustark).
- **Telephone poles** with crossbars + ceramic insulators + sagging
  power cables strung between them, repeated every ~25m.
- **Streetlights** along the road every ~22m, with arms and lenses
  glowing warm.
- **Mailboxes** on posts along the road shoulder.
- **Fire hydrants** at intersections.
- **Trees lining the road** (cypress / live oak / pine, alternating).
- **Sidewalks** with seam-line concrete texture.

These items move a scene from "scattered objects on a flat plane"
to "actual block in a working town." Skip any of them and the
scene reads as empty.

### 2026-06-14 · the mood-cycler shader system is reusable

- The screen-space mood library (lunch / dusk / chillwave / sunset /
  lithograph / noir / ice / night / 3:47 am / precipice / substrate /
  raw) is locale-agnostic. Any new scene just adds the same three
  ColorRects (NeonQuad → AsciiQuad → Quad) with the same shaders;
  MoodCycler.gd drives them identically. Don't re-invent per locale.
- The HUD MoodLabel pattern (Label node at NodePath("../HUD/MoodLabel"))
  is also reusable — MoodCycler picks it up automatically if it exists.

### 2026-06-14 · cursive_type.py is the type tool for any signage

- The Bezier-based cursive type tool (`godot/tools/blender/locales/
  cursive_type.py`) defines D ' A m b r o s i in cubic Beziers
  with proper kerning and an explicit text_width() helper.
- For future signage (HCE realtor signs, Smolvud roadside markers,
  Graustark storefront names, the diner's interior "WELCOME"), extend
  the GLYPHS dict with the additional letters and call
  `make_neon_dambrosios`-style wrappers for each font face axis.
- A two-face sign (readable from both sides) requires:
    · 'Y' face: lx(x) = -x * face_sign
    · 'X' face: lx(x) =  x * face_sign
  The formulas differ — using one for both produces a correctly
  mirrored panel and an inverted panel. Don't unify them.

### 2026-06-14 · every feature needs a TRANSITION to its neighbours

Recurring failure mode I keep making: I build a feature (parking
lot, dock, gas station, strip mall, riverbank, quay wall, river
basin) as an isolated unit, and forget that **the player needs to
ARRIVE at this feature from another one**. The transitions are
where the world reads as functional vs. dropped-in-from-the-sky:

| Feature pair | Transition needed |
|--------------|-------------------|
| road → parking lot | driveway apron + curb cut, painted lines guiding the turn-in |
| parking lot → dock | stairs (if elevation drop) or ramp; the curb edge isn't a transition |
| highway → frontage road | proper off-ramp with deceleration lane + signage |
| land → river | quay wall OR sloped bank with vegetation, not a hard right-angle drop |
| dock → boat | gangway sloped to span the deck-to-dock height difference |
| sidewalk → building | a step or entrance landing, doesn't just abut the wall |
| commercial strip → residential | something between (a vacant lot, a small park, a fence line); they don't share a property line |

Durable rule:

- **After building any feature, draw an arrow on a mental map FROM
  every other feature TO this one.** If any of those arrows
  doesn't have a transition feature, build the transition before
  calling the feature done.
- **The transition is part of the feature, not optional polish.**
  A parking lot without a road entry is not a parking lot, it's
  a slab of asphalt floating in the world.
- **For the bayou-city locales specifically**, transitions that
  must exist:
    · Every developed lot needs a curb cut + apron to the road
      it sits on (NOT just a sidewalk edge).
    · Every building needs an entry path from the road (walkway,
      stairs, ramp).
    · Every elevation change needs a stair or ramp (the user can
      flag the same "the river is level / there's no transition"
      complaint for any feature, not just the river).

### 2026-06-14 · when a fix doesn't appear, the bug is somewhere ELSE

The "river-sink invisible 6+ times" disaster. User kept asking why
the river still looked level with the land. I kept iterating on
RIVER_LEVEL_Z, bank slopes, dock height — none of which addressed
the actual cause. The actual cause: `build_ground()` was a single
340m × 340m flat box at z=-0.10 covering the ENTIRE world including
the river area. The water surface WAS at z=-2.5 the whole time. It
was just hidden under an opaque ground plane.

Durable rules:

- **When a code change you believe is correct produces no visible
  result, the BUG IS NOT IN THE CHANGE.** Stop iterating on that
  layer. Investigate what's CONTAINING / OBSCURING / OVERRIDING
  the change. Common culprits:
    · An older layer is still rendered on top (this one — ground
      box hiding water below it)
    · The GLB cache hasn't refreshed in the editor (close + reopen
      Godot, or right-click → Reimport)
    · A `material_override` somewhere downstream is replacing the
      material I just set
    · Z-fighting between two coplanar surfaces
- **When you add a new lower / smaller / hole-in-the-world feature,
  REMOVE THE PIECE OF THE OLDER FEATURE THAT'S NOW IN THE WAY.**
  Adding a river basin = split the old ground plane around it.
  Adding a sinkhole = cut the affected ground geometry. Don't
  just stack new geometry on top of conflicting old geometry.
- **If the user has asked for the same fix 3+ times, STOP CODING
  ON THE OBVIOUS LAYER.** Take a step back and look for what
  could be HIDING the change you've already made.

### 2026-06-14 · use Godot Label3D for sign text, not procedural geometry

Procedural tube-letter approaches (cursive bezier sampling, block-
letter strokes, axis-aligned box approximations) ALL smear into
unreadable shapes at the screen post-process resolution at typical
viewing distance. I burned several commits iterating cursive vs
block vs Bezier-resolution vs stroke-thickness on the diner signs.
None worked.

**The right tool**: `Label3D` in Godot. It renders proper font
glyphs at native font resolution, then those pixels go through the
screen post-process at the screen's native resolution — strokes
stay crisp.

Pattern (see `LocaleSetup.gd` for the riverfront implementation):

1. In the GLB, build the sign as a dark BACKING PANEL mesh with
   a recognizable name (e.g. `Sign_Panel_N`, `BoatSign_Panel`).
2. In `LocaleSetup.gd` (or any scene-load script), walk
   MeshInstance3Ds, find the panel meshes by name, attach a
   `Label3D` child with:
   - `text = "D'Ambrosio's"`
   - `font_size = 96`, `pixel_size = 0.008` for ~77cm-tall letters
   - `modulate = Color(0.98, 0.18, 0.20)` (saturated booth red)
   - `outline_size = 6`, `outline_modulate` dark
   - `shaded = false` so it reads as self-lit neon
   - `double_sided = true`
   - Orient via `rotation` for the right face direction
3. Leave the procedural tube-letter library (`cursive_type.py`)
   alone — it's still useful for STYLIZED signage where exact
   legibility isn't the goal (a fragmented "D'A" mark, a glow
   pattern). Just don't use it where the user needs to actually
   read the text.

**Why I missed this for so long**: I treated text as a modeling
problem because the rest of the locale is modeling. It's actually
a font-rendering problem, and Godot has a font system. Use the
right tool instead of bending the wrong one.

### 2026-06-14 · screenshots are how I see the work

- **Always ask the user for a screenshot when debugging visuals.** I
  cannot run the editor or the game. The user's screenshot is the
  only window I have into what the work actually looks like. Concept-
  art references they share are equally valuable — they tell me what
  the target IS, not just what the current state isn't.
- **Specific complaints from a screenshot beat vague complaints by
  10x.** "The D'A is cramped" + screenshot showing exactly that = I
  find and fix the spacing in one round. "Sign looks bad" alone = I
  guess at five possible issues and ship four wrong fixes.
- **Verify cursive / fine detail BY THE SCREENSHOT, not by reading
  the code.** A bug like the missing 's' arc (`theta_start ==
  theta_end` ⇒ no geometry) was invisible in code review but obvious
  the moment the screenshot landed.
- **When the user says "it's not working," ask for a screenshot
  before iterating.** Diagnose visually first, code-edit second.
- **If a build won't show changes, the GLB cache is probably the
  culprit.** Godot caches imported GLBs while the editor is open —
  close the editor, rebuild, reopen. The user's report of "I'm not
  seeing improvements" can mean "the GLB never updated," not "your
  code change was wrong."

### 2026-06-14 · the riverfront pass

- **Boxes everywhere reads as Atari 2600.** The user said "feels
  Atari 2600 aesthetic as a primitive 3D game." The fix isn't more
  polygons — it's using the right primitive for the shape (spheres
  for clouds, torus for rings, tube segments for neon).
- **Without textures, MGS2 is out of reach.** Be honest about the
  ceiling. Procedural cubes with vertex colors caps at "stylized
  lowpoly diorama." If the user wants MGS2-level, they need to
  commission texture assets or accept a different aesthetic.
- **A true ASCII renderer beats overlay tricks.** The `ascii_render`
  shader (sample-per-cell, choose glyph by luminance) gives the
  "substrate" feel of code rendering. The previous approach (edge
  detection + drifting glyph field) produced uniform snow.
- **Cursive neon at lowpoly is hard.** Even with `make_tube_segment`,
  cursive letters at the screen post-process resolution barely read.
  Either accept that the sign is iconographic rather than legible,
  or use block letters for clarity.
- **River width matters for the picture.** Foliage too close to the
  boat makes the river look like a canal. Leave 30+ m of clear
  water beside the boat.
- **Set up lesson-capture as a recurring practice.** The user
  explicitly requested this — see CLAUDE.md cadence note.

### 2026-06-14 · angular hull via custom hex mesh + V-prow

The riverboat hull had three rebuilds in one session:
1. Three stacked boxes → "blocky, Atari-aesthetic" complaint.
2. Add cylinder chines + corner spheres → "poofy, fluffy lil clouds"
   complaint (the same critique that killed the round car-corner
   experiment).
3. Replaced with **ONE hexagonal-cross-section mesh** for the body +
   **ONE V-prow** wedge tapering to a vertical knife edge + a shallow
   `make_v_stern` rake at the back.

The hex hull has 12 vertices (6 per station × 2 stations) and 8
faces: deck top, port upper, port chamfer, keel, starboard chamfer,
starboard upper, plus stern and bow hexagon end-caps. The V-prow is
8 verts → 5 faces (rear hex + top triangle + bottom triangle + port
pentagon + starboard pentagon).

Key insight: **"angular" means flat facets meeting at sharp edges,
NOT smooth curves.** When the user says "PS2 era, not shovelware,"
the goal is faceted-but-purposeful geometry — think the Phantasy
Star Online style or low-poly Twisted Metal. Spheres and high-segment
cylinders are the WRONG tool for hull/car body forms.

Reusable rule for organic-looking objects without textures:
- **For a hull/body/fuselage shape** → custom mesh with hexagonal
  cross-section + tapered ends. ~14-20 verts gets you "stylized
  ship" silhouette at zero polycount cost.
- **For a corner round-off** → a single chamfer face (one prism per
  edge), NOT spheres or rounded cylinders.
- **For a wedge/prow** → custom mesh with one face collapsed to a
  line (V-prow pattern: 6 rear verts → 2 apex verts).

### 2026-06-14 · 3D models will become physical miniatures

The user clarified the long-term goal: **the 3D maps of Graustark,
Harmony Creek Estate, and the surrounding areas are the SOURCE OF
TRUTH for FT's physical miniatures**. Small Wood (a Smolvud
sub-area) will be designed fresh in this same pipeline and carries
forward to future Smolvud planning.

Implications for how we build:
- **Topology choices need to print well.** Thin overhangs, isolated
  floating geometry, and one-vertex-wide protrusions all break in
  a miniature workflow even if they look fine in Godot. When
  modelling something the user might miniaturize, prefer closed
  manifolds and minimum feature sizes ≥ 0.5mm at the print scale.
- **Vertex-color materials translate to paint masks.** The current
  vertex-color-as-albedo pipeline doubles as paint guides — each
  distinct color → one paint pass on the miniature. Use clearly
  distinguishable colors for masks (red booths, white columns,
  brass railings) rather than gradients/blends.
- **Locale-scale models are mini terrain, not heroic minis.** The
  riverboat at hull-scale ≈ 200mm if printed at 1:120 scale (matches
  N-scale gauge). Granularity choices (8-segment cyls, 14-vert
  hulls) read fine at that scale.
- **Maps need to tile or fit on standard footprints.** Graustark
  laid out as a 340m × 340m world maps to ~280mm × 280mm at 1:1200
  (board-game scale) or 700mm × 700mm at 1:500 (terrain-table
  scale). Future locale builds should respect these snapping points.

This is a long-term constraint — don't optimize for miniaturization
prematurely (the game look comes first), but when faced with a
between-equally-OK-options choice, pick the printable one.

### 2026-06-14 · vol5 Graustark riverfront wrap — what stuck

- **Vertex-colour material zones held up.** No textures, every
  surface coloured at build time, lighting from real Light3Ds.
  The lithograph / ink-press filter family READS the scene
  perfectly when the geometry has clean material zones — vertex
  red on the sign letters and life rings is what lets the
  shader's `red_only` bleed gate fire. If the sign letters had
  been textured, the lithograph effect would have been mush.
  Rule: keep vertex-colour zoning as the primary material
  language for HCE.
- **Three-light + practicals scales gracefully to time-of-day.**
  The night-rated keys (Moon_Key 0.32 energy) and the practicals
  (sodium 1.6, bollards 0.55) sit at sensible *night base* values
  that the runtime can multiply UP for day or DOWN for moon. If
  base energies are tuned for night, the dir_mult / practical_mult
  framework lets a single scene cover every hour. Rule for HCE:
  tune base lighting for the scene's *primary* hour (HCE will be
  midday Texas), then let the runtime cycle pull other hours.
- **Naming conventions matter for runtime introspection.** The
  `_Key` suffix on `Moon_Key` is what lets MoodCycler identify
  which directional gets the sun rotation. In HCE name the key
  directional `Sun_Key`. Fill / Back stay generic.
- **Comments referencing geometry that doesn't exist accumulate.**
  Riverfront's scene file has a `; DockLamp_Pole + DockLamp_Glow
  mesh pair` comment, but there's no actual `_Glow` mesh in the
  tree — the lamp emission was meant to be a visible bulb mesh
  that was never built. For HCE: if a comment promises a mesh,
  add the mesh in the same commit or strike the comment.

### 2026-06-14 · figure-sculpt pipeline (human_sculpt.py)

- **What we learned.** First-pass Oliver Tree memorial was a stack
  of axis-aligned boxes (pants box, jacket box, head box). User
  feedback: "definitely abstract. I want something a bit more
  recognizable." Box-stacks read as Minecraft figures, not as
  people. Even a low-poly figure needs SHAPED parts: a spherical
  head, tapered legs, a torso that narrows at the waist.
- **The pipeline.** `human_sculpt.py` ships a single public entry
  point `human_figure(...)` that places a parametric standing
  figure at (base_x, base_y, base_z) with feet on the ground.
  Proportions baked into a `PROP` dict (real human dimensions at
  scale 1.0); the caller passes `scale = 2.0` for statues, `scale =
  1.0` for NPCs.
- **Parts.** Each call emits these as named MeshInstance3Ds:
  - Foot boxes (with forward offset based on facing axis)
  - Tapered-cylinder legs (`pants_flare` widens the cuff for the
    JNCO look; default 1.0 = normal trousers)
  - Pelvis bridge block
  - Tapered-cylinder torso (yoke = darker shoulder band)
  - Hanging arms with hand boxes at the wrist
  - Optional scarf/cravat collar wrap
  - Neck cylinder
  - Spheroid head (squashed slightly for egg-shape)
  - Hair style: `bowl` (mushroom dome + forward bang), `short`
    (flat cap), `bald`
  - Optional sunglasses band across the eye line
  - Optional chest accent: `star`, `stripe`
- **Facing-axis helper.** `_face_axis(facing)` returns the
  (forward_x, forward_y) unit vector for `+X`, `-X`, `+Y`, `-Y`.
  Every facing-dependent part (foot offset, face inset, chest
  accent, sunglasses) uses this so a single `facing='-Y'` parameter
  rotates the whole figure consistently.
- **Rule.** Any figure (NPC, statue, gauntlet portrait, memorial)
  goes through `human_figure(...)`. Don't stack boxes by hand. Add
  new hair styles + accent types + outfit options to the library
  rather than reinventing the geometry per call site.
- **Caller's responsibility.** Place the figure correctly on the
  terrain (`base_z = hce_elevation(...)` or the plinth top). The
  figure doesn't sample terrain itself — that's the caller's job.

### 2026-06-15 · gazebo foundation + commercial cluster + alignment

- **Floors with daylight under them are foundation bugs.** The
  gazebo used to ship a zero-thickness octagonal disc 5 cm above
  the terrace top, and the user kept calling out "the foundation
  of gazebo is, wait for it, not aligned." Fix is to extrude the
  floor down into a solid prism that touches the surface below.
  The wooden plank layer becomes a 2 cm decorative skin ON TOP
  of the stone foundation prism. Any "flat platform sitting on
  another flat platform" should be modelled as a real volume,
  not as a paper-thin disc with z-offset.
- **Pillars must connect to the roof they support.** The gazebo's
  posts ended at z = z_floor + height; the roof's outer eave ring
  was at the same z but at a wider radius. There was a 12.5 cm
  vertical gap of daylight between every post-top and the
  underside of the roof at the post's radius. Fix is two pieces:
  (a) a header beam ring connecting post-tops in a horizontal
  octagonal ring, and (b) a soffit annulus sealing the underside
  of the eave from the post ring out to the overhang. Same rule
  applies to any timber-framed building: never let the roof
  hover over the supporting columns with visible sky behind.
- **Tree-clip is a positioning bug, not a styling choice.** Flag
  pole was 6 m from an oak with canopy radius 5.8 m and the user
  called it out as "placement under/through a tree." Always check
  distance to every nearby canopy before placing a vertical prop
  taller than human scale.
- **Plate-glass storefronts → no opaque south wall.** Per the HCE
  project notes, convenience-store interiors are visible from the
  sidewalk. Don't model the front wall as a coloured panel; model
  only the structural mullions + top/bottom rails of the glass
  frame. The interior props (counter, aisles, cooler) become the
  visual content seen through the "glass."
- **Strip-mall props need a road, not just lots.** Parking lots
  floating in dirt with no road read as broken. Always pair a
  parking lot with a road segment (even a single quad) and
  driveway aprons connecting them. The road defines the
  orientation of the strip — buildings face the road, lots back
  onto the road, sidewalks parallel the road.

### 2026-06-15 · creek + pond + signage alignment

- **Water always sits inside the carved hole.** Both creek
  segments and pond water discs had been floating above their
  carved channels in places — creeks because the water surface
  was a single hardcoded `z`, ponds because the disc extended
  past the depression's flat-bottom plateau into the rising rim.
  Rules:
  - Creek segments sample `mesh_z` at each of the four corner
    quads and place the water plane at `mesh_z - 0.60`, so the
    surface tracks the carved channel everywhere.
  - Pond water discs cap at `0.48 × radius`, well inside the
    `pond_depression`'s `0.50 × radius` full-depth plateau.
  - Pond center MUST be deeper than `2 × radius` inside any
    settlement-flatten rect. If the pond crosses the rect edge
    the flatten cancels the carved depression on one side and
    the disc floats over the un-flattened hill.
- **Signage: text fits INSIDE the frame.** Stop attaching
  Label3D nodes with default `font_size = 64` and a `pixel_size`
  guessed from the panel's longest dimension — that overflows the
  short panels and reads as giant text hovering outside the sign.
  The rule:
  - Compute the panel's aabb (`mesh.get_aabb()`).
  - Pick `pixel_size` so `text_pixel_width × pixel_size ≤
    panel_width × 0.90` (10% margin) AND `text_pixel_height ×
    pixel_size ≤ panel_height × 0.85`.
  - If a multi-line string blows the height budget, drop a line
    or shrink `font_size` rather than letting the text escape
    the panel.
  - For one-word brands ("KWIK STOP", "NEXCORP", "COSMIC"), a
    rough heuristic: `pixel_size ≈ panel_width / (chars × 38)`
    keeps the word centered with a margin.

### 2026-06-15 · chapter-one block + sight lines

- **Storefronts in the same "block" sit on the same Y line.**
  Per user spec: "the qwik shop, gas and go, and comic shop and
  diner should all be in the same block ... characters can see
  each other at their jobs." Chapter-one storefronts now share
  `y = -360` and are spaced 30-50 m apart along x, well inside
  the plate-glass sight-line range. Whatever the player can see
  from the sidewalk in front of one store, the NPCs at the
  adjacent storefront counters can see back through their own
  glass. Don't break the line by rotating one building or
  burying one behind a fence — the line is the story.

- **Multi-bay strip building = one shell, partitioned bays.**
  Kwik Shop became `ARCADE | KWIK STOP | LAUNDROMAT` in one 28 m
  shell with single roof + parapet + back wall, two internal
  partition walls splitting the bays, each bay carrying its own
  plate-glass front + entry door + sign panel + interior. The
  rule: model the SHELL as one volume, then build per-bay
  interiors offset from the bay centre. Don't model three
  separate buildings butted together — you get duplicate
  partition geometry and the roof seams will fight.

- **Reposition props relative to BAY centre, not building
  centre.** When the Kwik Stop went from a 12 m standalone
  building to one bay of a 28 m strip, the ice machine /
  propane cage / cart corral that anchored to `ks_x ± offset`
  (where `ks_x` is now the STRIP centre) drifted to the middle
  of the strip. Fix is to anchor to the bay centre
  (`bay_cx = strip_x + bay_off`) and keep the offset modest. Any
  building that might grow into a strip should use the bay
  centre from day one.

- **Wide lots need a planted divider.** A 30 m wide single-row
  lot reads as a sea of asphalt. A small ~4 m island with curb
  + grass + an ornamental tree breaks the lot into recognisable
  approaches per bay — and gives the artist a place to anchor
  bag-of-leaves litter, an oil stain, etc.

### 2026-06-15 · NPC figures + interior aisle clearance

- **Place the human, then size the furniture around them.** When
  dropping `human_figure(...)` calls at counter positions, the
  figure has body thickness ~0.5 m at scale 1.0. The back-of-
  counter aisle has to be at LEAST 1.0 m (counter depth 0.7 m +
  clerk body 0.5 m + wall clearance 0.3 m), and ideally 1.5 m.
  My first chapter-one pass left only 0.6 m of clearance and
  every NPC was embedded inside the counter. Resize the counter
  (narrower depth, push further away from the wall) BEFORE
  placing the figure, not after.

- **Aisles end before they hit the counter.** When a counter
  moves, recompute every shelf / display / fixture that lives in
  the same room. The convenience-store aisles ran `depth * 0.45`
  long, set toward the back — when I pushed the counter south to
  make room for a clerk, the aisles' north end was now poking
  into the counter footprint. Rule: derive `aisle_y_end` from
  `counter_y - counter_d/2 - clearance` rather than using a
  fixed `depth * 0.45` formula.

### 2026-06-15 · water-vs-mesh sign convention

- **`mesh_z` returns the visible surface. Water lives just ABOVE
  it.** I burned a commit putting creek water at
  `mesh_z - 0.60` and the surface ended up buried under the
  terrain. The corners of a creek-water quad are sampled INSIDE
  the carved channel, so `mesh_z` there already gives the
  channel floor — water should be `mesh_z + 0.05` (just above
  the floor) for visibility, NOT below it. The "below" intuition
  comes from rim sampling (water below the RIM), but for in-
  channel corner samples the sign flips. Confusing because for
  POND water disc, `water_z` is below the rim sample (which is
  measured OUTSIDE the depression at `radius * 1.05`). The rule:
  if your sample is INSIDE the carved depression, water is `+`
  above it. If your sample is OUTSIDE the depression (rim
  ring), water is `-` below it.

### 2026-06-15 · interior aisle accounting + clerk placement

- **Every interior wall, partition and counter "eats" depth.**
  When packing a diner — booths + customer counter + waiter
  aisle + pass-through + cook aisle + prep counter + back wall —
  you have to budget at least 0.5 m per human aisle and 0.6 m
  per counter + add the wall thicknesses. My first diner had
  the pass-through and prep counter both at the same y, eating
  the entire kitchen aisle. Rule: list every layer along the
  depth axis with its size and clearance BEFORE placing
  geometry, and pad to ≥0.7 m where a human stands.
- **Place clerks where their actual workstation lives.** The
  laundromat doesn't have a counter — its "workstation" is the
  change machine and the folding table. Sticking the clerk
  behind the back wall like a convenience-store cashier put
  them inside a washer. The rule is: identify the workstation
  per building (counter, change machine, podium, fryer line),
  then put the clerk's marker in front of THAT.

### 2026-06-15 · sign orientation axes (Blender ↔ Godot)

- **Pick the THIN box axis to match the face direction.** A
  vertical sign that should face EAST/WEST needs its thin axis
  along X (`size = (0.04, h, w)`), not Y. I built a stop sign
  with thin Y (`size = (0.50, 0.04, 0.50)`), thinking I could
  just rotate the face_normal, and the sign faced N/S instead of
  E/W. Rule: the sign's THIN dimension and its world face
  direction MUST be the same axis in Blender BEFORE the glTF
  swap — picking it later via LocaleSetup orientation just
  rotates the label, not the panel.
- **`Vector3(-1, 0, 0)` for west-facing in Godot maps to a panel
  built thin-along-X in Blender** (Blender X = Godot X, both
  preserved through the gltf axis swap). For north/south facing
  panels, the THIN axis in Blender is Y (which becomes Godot Z).

### 2026-06-15 · marginal-value heuristic during grind sessions

- **Big alignment fix > 5 atmospheric additions.** During a 60-
  pass grind I noticed the highest-impact passes were the
  alignment / clip / position fixes (creek water, FoundersPond,
  NPC counter clearance, cars vs canopy columns). Atmospheric
  additions (extra props, light fixtures, lampposts, trees) read
  flat compared to a hovering pond or a clerk embedded in a
  washing machine. Rule of thumb when grinding:
  - If you find an alignment bug, fix it FIRST.
  - Add atmosphere only AFTER the alignment ledger is clean.
  - Capture a playbook lesson for every non-trivial alignment
    bug — they recur.

### 2026-06-15 · facing-axis bugs in parameterised builders

- **Always derive "depth-along-facing" from the depth variable,
  not the width variable.** When a builder is parameterised on
  `facing` and the box dimensions swap between X- and Y-facing
  orientations, the temptation is to write
  `front_off = main_d/2 if abs(fy) > 0.5 else main_w/2`. That's
  WRONG: `main_d` is always the depth along the facing axis
  regardless of orientation; `main_w` is always the width.
  Just write `front_off = main_d / 2` — no ternary. The same
  rule cost me 4 separate bugs in the suburban-house builder
  (slab dims, front door y, garage door y, driveway apron y).

- **Lines / stripes / decals lift ABOVE the slab they decorate.**
  My HS field had 11 yard lines, sidelines, endlines and mowing
  stripes all positioned at z = 0.06 with the grass slab at z =
  0.04 + 0.08 — every painted line was BURIED inside the grass
  slab and invisible. Rule: compute `slab_top_z = base + size_z`
  then put every line at `slab_top_z + small_offset` so they sit
  on top.

- **Painted accents go on the OUTSIDE wall face.** Nightclub's
  pink stripe was at `cy ± (depth/2 - 0.10)` — INSIDE the wall
  thickness so the pink was hidden between interior and
  exterior. Painted exterior decoration uses `cy ± (depth/2 +
  offset)` (outside) — never minus.

- **Plate-glass curtain wall + door must be coplanar.** I had
  the NexCorp HQ door 1.5 m INSIDE the south curtain wall — the
  player would walk into the glass and the door was unreachable.
  Rule: doors that should be enterable from the exterior sit AT
  the wall plane, not behind it. If you want a recessed
  vestibule, model the recess (cut a hole in the wall, build
  alcove walls).

- **Solid walls need EXPLICIT cutouts where doors go.** The
  nightclub south wall was a single 22 m box — the alcove + door
  + bouncers + velvet rope were all sitting BEHIND a solid wall.
  Rule: when you have a recessed entry, split the wall into
  LEFT, RIGHT and HEADER pieces around the opening.

### 2026-06-15 · house cluster spacing + driveway geometry

- **Houses on tight curves cluster at the corners.** I placed
  houses on the OUTER side of each loop segment 18 m off-road.
  Where the loop made a sharp corner (~90°), the outer-corner
  houses ended up only 5-6 m apart in world space even though
  they were on different road segments. Rule: when placing
  houses by segment, check the WORLD distance between adjacent
  outer-corner houses, not just road distance. For tight loops,
  drop houses to one per long side, or use a bigger off-road
  distance.

- **Closed road loops must close their polyline.** I built a
  loop neighborhood with 5 waypoints — that's 4 segments, an
  open polyline. The road dead-ended in the middle of the
  neighborhood. To close a loop, repeat the first waypoint at
  the end so the last segment closes back to the start.

- **Garage centre lives at `house_centre + perp * main_w/2`.**
  Not `perp * (main_w/2 + gar_w/2)`. In a builder that shifts
  `main_centre = house_centre - perp * gar_w/2` and then puts
  the garage at `main_centre + perp * (main_w/2 + gar_w/2)`, the
  +gar_w/2 and -gar_w/2 cancel. The garage centre is just
  perp*main_w/2 from the house centre. Helpers that take a
  house centre and need to compute the garage face / driveway
  apron position should use this short form, not the long
  one in the builder.

### 2026-06-15 · water layering inside rims + above ground

- **Water disc above ground OR inside a properly-modelled rim
  trough, NEVER below ground.** Two existing builds (OT Park
  reflecting pool, OT Park rill) and one new one (NexCorp HQ
  pool) all had water positioned BELOW the terrain / inside a
  solid rim box — invisible because the terrain mesh or rim
  faces hide it. The rules:
  - If the terrain at the pool location has NO carved
    depression (flat settlement zone), water `z = ground + 0.04`
    (ABOVE the surface).
  - If you build a stone rim as a solid base box, water goes ON
    TOP of the rim (e.g. `z = rim_top + 0.02`).
  - The "water below the rim" sign convention only makes sense
    when the terrain is carved (creek channel, pond depression)
    so the rim ring sits at carved-channel-rim height.

- **Apply collider hint coverage to NEW geometry.** When I
  added the suburban-house builder, the COLLIDER_NAME_HINTS in
  LocaleSetup.gd didn't include "Main" or "Garage" so houses
  had no colliders. Every time you add a NEW build function,
  audit the names against the hint list and either rename
  geometry to match existing hints (preferred — keeps the
  hint list short) or add new hints.

### 2026-06-15 · engine / asset-management notes

See `lore/_HCE_PERFORMANCE_PLAN.md` for the full dedicated doc.
Summary (currently DEFERRED — rough layout first):

- **Per-locale GLB splits.** Break the single
  `harmony_terrain.glb` into ~6 sub-GLBs (north / central /
  south-res / south-comm / east / west) and chunk-load via a
  `chunk_manager.gd` based on player position.
- **MultiMeshInstance3D for repeats.** Houses, street trees,
  lamps, parked cars, fence segments — all currently
  emit a fresh MeshInstance3D per instance. ~10× node-count
  reduction by collapsing each palette family into one
  `MultiMeshInstance3D` with per-instance transforms.
- **`visibility_range_begin/end` on small props.** Cars, NPCs,
  signs, mailboxes hidden past ~150 m via Godot 4.2+'s built-in
  visibility ranges.
- **Box colliders instead of trimesh for buildings.** The
  current `LocaleSetup.gd` builds a per-vertex trimesh collider
  for every wall the hint list matches. Way cheaper to use an
  axis-aligned `BoxShape3D` derived from the mesh AABB. Trimesh
  only needed for terrain.
- **Threshold to start.** ~60 fps drop on Steam Deck during
  fly-through, or initial load > 5 s, or GLB > 100 MB. Until
  then the monolithic build keeps iteration fast and the
  build-test-edit loop short.

### 2026-06-15 · long uninterrupted rough-layout session

50+ commits in one session. Key lessons:

- **Build first, optimise later.** The user explicitly asked to
  keep models PRIMITIVE during rough-layout. A 10k-line build
  script with one giant GLB is fine for iterating layout, even
  if it's not the right shape long-term. The performance plan
  in `lore/_HCE_PERFORMANCE_PLAN.md` is the WHEN-THEN.

- **Per-zone build functions scale better than one big function.**
  Each settlement gets its own `build_<name>()` invoked from
  `main()`. Adding a neighborhood is one function and one line
  in `main()`. Refactoring later (chunking, MultiMesh) becomes
  per-function, not per-line.

- **Standardise the road-emit helper across neighborhoods.**
  Phase 2 / West Estates / North Ranch / East CDS / OT Park /
  truck stop / drive-in all share the same road-polyline +
  curb + dash pattern. Defined inline 6 different ways across
  build functions — should hoist to a single module-level
  `_emit_road_polyline(pts, prefix, hw, with_dash)` so changes
  to road style only land once.

- **House-facing convention for road-bound builders.**
  Houses on the OUTSIDE of a road need to face TOWARD the road.
  Compute the direction from house to road centre (= `-side_sgn
  * perp`), then map to the closest cardinal facing. Three
  builders (Phase 2 / West Estates / North Ranch) got this
  wrong on first pass.

- **Settlement-zone pads pull pond depressions UP.** A 6 m-deep
  pond inside a flatness=0.55 zone yields only a 2.7 m carved
  bowl. Empirical disc sizing (probe outward, stop when terrain
  meets water_z) handles this correctly for any flatness.

### 2026-06-15 · reference-locale polish pattern (Kwik Stop)

User asked for "quality, polish sculpting and retail passes at
the qwik stop. this will become a reference locale for this
zone." The build that resulted from ~8 passes:

- **2 long E-W aisles** running across the bay with stacked
  product boxes in varied chip-bag palettes (top + middle
  shelves both sides)
- **West-wall fixture column** (south→north): slushie machine,
  coffee station (brewer + 2 carafes + cream/sugar caddy + cup
  stack), roller grill (4 rollers + 4 hot dogs + warm-red glow)
- **Back-wall cooler**: 3 glass doors with chrome handles +
  4×4 grid of visible cans through each door
- **Counter (NE corner)** with: cash register, scanner, lottery
  scratch-ticket case, tip jar, ID-check sign, receipt printer
  + paper, pinpad, counter-top
- **Backboard** with cigarette cartons in alternating colours +
  3 horizontal shelves
- **Impulse candy rack** on the customer side of the counter +
  6 candy boxes
- **2 aisle endcaps** at each aisle end (4 total) for promo
  stacks
- **Restocking cardboard-box stack** in NW corner
- **CAUTION WET FLOOR** yellow A-frame
- **Entry zone**: floor mat, wire-basket stack, magazine rack
  + 6 magazines, ceiling fluorescents (4)
- **EMPLOYEES ONLY** back-wall door + plaque
- **5 partition-wall posters** in 4 brand-poster colours
- **Door entry bell** on the storefront door interior
- **Exterior**: OPEN neon sign hung in the window, 4 window
  decals (LOTTERY / ATM / ICE / EBT), SE security camera w/
  red LED, outdoor ATM kiosk w/ screen + card slot + sign,
  3 gumball/sticker machines, hours plaque on door jamb,
  promo banner under the awning
- **3 customer NPCs**: impulse-rack shopper, slushie machine
  customer, south-aisle browser (plus Sam at register)

Rules for any other reference locale built going forward:

- **Build the SHELL first** (walls + roof + slab + sign frame +
  door + welcome mat). Then layer atmosphere.
- **Establish FIXTURE LANES** along walls so they don't clash
  with the counter + aisles. Wall fixtures along the west
  partition (slushie/coffee/grill) face EAST into the bay.
  Back-wall fixtures face SOUTH. Counter sits in the NE corner
  along the back wall.
- **Aisles run E-W** for an N-S-axis bay (perpendicular to the
  entry direction) so the player walking in sees product
  fronts, not aisle ends.
- **Sign panels are THIN along the face direction.** For a
  south-facing sign, build the panel thin along Blender -Y;
  LocaleSetup wires `Vector3(0, 0, 1)` face_normal (Blender
  -Y → Godot +Z) and the autosizer fits the text inside the
  aabb on the X-Z face.
- **NPC density**: 1 clerk at counter + 2-3 customers reading
  natural (impulse rack, fixture station, aisle browser). More
  NPCs cross the "set" threshold without adding life.

### 2026-06-15 · register placement rule

Per user design-guide direction:

- **Registers go near the main entry/exit, off to the FRONT-
  LEFT** (or behind partition glass). The clerk needs sight on
  everyone entering and leaving — that's the security
  rationale. Real US convenience-store convention.
- For Y-facing storefronts (south wall = entry), "front-left"
  is the SW quadrant of the interior. Counter LONG AXIS runs
  along the south wall, just behind the glass, west of the
  door.
- The CIGARETTE / LOTTERY backboard goes on the wall
  IMMEDIATELY ADJACENT to and BEHIND the clerk — typically
  the west wall when the counter sits in the SW corner. It
  must be within the clerk's reach.
- The IMPULSE-CANDY rack goes on the CUSTOMER side of the
  counter (the customer-facing edge), at hip-to-shoulder
  height.
- The clerk's standing position is in the strip BETWEEN the
  counter's back edge and the wall behind them — budget 0.7-
  1.0 m of clerk aisle.
- This is the OPPOSITE of where my chapter-1 build originally
  placed Kwik Stop's register (NE corner / back wall) — that
  put the clerk's back to the door, blind to comings + goings.
  Fix all the dependent fixtures (cigarette backboard, impulse
  rack, ID-check sign, clerk NPC, customer NPCs) when you move
  the counter; they all anchor off counter_(x, y).

### 2026-06-15 · carve terrain for roads (civil engineering)

After many sessions of "roads sample mesh_z per corner so they
follow the terrain", I still had floating-road / sunken-road
problems wherever an arterial crossed a hill or pond rim — because
the road quad followed terrain but the terrain itself had no idea
the road was there. Humans don't drape asphalt on hills; they
EXCAVATE.

Fix: a `ROAD_CORRIDORS` list of polylines with per-waypoint
`target_z` + a `road_carve(x, y)` function that returns the road
grade + a 0..1 weight. Applied as the LAST step of `hce_elevation`,
after settlements + berms, so roads override everything within
their corridor.

Each corridor has:
- **Full-grade half-width** (7m for arterials, 5m for collectors)
  — inside this band the terrain is locked to road grade.
- **Shoulder width** (~20m for arterials, ~16m collectors) — over
  this band terrain smoothstep-blends back to the natural height.
- **Per-waypoint target_z** matching the settlement platforms the
  road threads through (e.g. Harmony Blvd descends from +20 at the
  CC entry to -9 at the SouthComm truck route, hitting +14 at
  NorthComm, +1 at HarmonyPark on the way).

Rule of thumb for grades: residential collector ≤ 8%, arterial ≤
6%. Steepest segment in HCE is the CC entry ramp (~7.5% over 80m)
which is fine for a winding suburban arterial.

`LOT_PADS` is the same idea for parking lots / institutional pads
not covered by a SETTLEMENT rectangle — NexCorp HQ visitor lot,
hospital lot, drive-in pad, etc. Each rect pulls terrain to its
target_z inside, smooth shoulder out.

Order of operations inside `hce_elevation`:
1. base terrain (tilt + rises + dips + noise + creek)
2. ponds
3. settlements (max-weight blend)
4. berms (additive)
5. lot pads (override toward target_z by weight)
6. **road corridors** (override toward road grade by weight)

This is the civil-engineering pipeline: shape the land, then cut
roads through it. Buildings positioned via `mesh_z(cx, cy)` ride
whatever the terrain becomes, so they automatically sit flat on
the carved pads.

### 2026-06-15 · water carves too + cut-slope rules

Followup to "carve terrain for roads": water (creek + ponds)
also needs to carve, not just roads. Settlements + berms + lot
pads were fighting the analytic pond-depression and creek-dip
inside their rects, so ponds inside HarmonyPark and the creek
crossing OliverTreeMemPark surfaced ABOVE the carved water
plane. The fix:

- `POND_CARVES` mirrors `LOT_PADS` but with a circular geometry:
  `(name, cx, cy, full_r, shoulder, floor_z)`. Inside `full_r`
  terrain is locked to `floor_z`; through `shoulder` it grades
  back. `build_pond_water` reads `floor_z` directly and parks
  the water plane at `floor_z + 0.6`. No more probing mesh_z.
- `CREEK_CHANNEL` mirrors `ROAD_CORRIDORS` for the creek bed:
  polyline of `(x, y, floor_z)` waypoints. Channel half-width
  3 m; flood-plain shoulder 22 m. Water surface sits at
  `floor_z + 0.6` along the channel (per-corner z so the
  surface slopes naturally toward the outlet).
- Order in `hce_elevation`: settlements → berms → lot pads →
  WATER carve → ROAD carve. Road comes last but **yields** to
  water via `effective_road_w = road_w × (1 − water_w)` so the
  creek stays carved at crossings and an explicit BRIDGE DECK
  emits at the crossing point.

Civil-engineering cut-slope rules:

- **Linear** falloff in the carve shoulder, not smoothstep.
  Smoothstep concentrates the steepest gradient in the mid-
  shoulder, and on a coarse mesh (15 m cells) that produces
  visible terraced cells. Linear keeps every shoulder cell at
  the same batter slope.
- **Wider shoulders**: arterials at 36 m gives ~4:1 cut/fill
  slope across a 9 m elevation change (CountryClub +22 →
  NorthComm +14). Connectors 14–18 m, lot pads 14–22 m.
- **Subdivide road waypoints to ≤40 m segments** so target_z
  lerps smoothly. Catmull-Rom smoothing of the xy polyline
  then renders the road as a curve instead of a kinked
  polyline.
- **Ramp grade ≤ 10–12 %** for civil-engineering credibility.
  My first-pass NXHQLink (35 m corridor, 8 m elevation) was
  23 %; extended to 80 m gives ~10 %.
- **Bump ground mesh density** when the 15 m grid aliases the
  carve shoulder. Doubled to 10 m cells (120×84) for this
  district; the cost is ~2× more terrain vertices but the
  shoulder spans 3.6 cells instead of 2.4, smooth.
- **Bridge deck where roads cross water**: deck at road grade,
  parapets, piers descending to creek floor. Road carve
  yields to water carve at the channel so the deck spans a
  real dip instead of a flat strip.
- **Intersection slabs** at every road–road xy crossing,
  z = max(corridor_a, corridor_b). Plus crosswalk zebras on
  arterial × arterial junctions.

Discipline rule that emerged: every road I add as a corridor
also needs to match the polyline that the EMITTING build
function uses. If they diverge, the carved-flat band sits
next to where the asphalt actually draws. Several neighborhood
streets (Ridge Crest Dr, Phase 2 cul-de-sac, Magnolia Lane)
had to be re-aligned to the existing emit polylines.

### 2026-06-15 · hero-asset polish (the Kwik Stop pass)

When the user says "hero asset quality work" they want every
detail that signals "this is a real working _____" to be on the
model. Approach that works:

1. **Find the prose canon.** Pull every detail mentioned in the
   source files for that locale. For the Kwik Stop:
   - Vol 6 Ch 1 opening prose: AC at 68°, decals on the window
     (lottery / 2019 cigarette brand / TASTE HOME hamburger with
     missing eye), the convex security mirror, the back cooler
     with recursive reflection (Maya zine #11), Sam's phone face-
     up on the counter, the Hot Pocket, the microwave clock 9
     minutes fast, the roller-grill smell.
   - Sam Miller's character file: Diego leaning against the
     ice freezer, ROY the regular at 5:48 PM Friday, the zine
     stockpile under cleaning supplies.
   - The pylon reference photo: Texas star + 3 promo strips +
     gas-station cross-promo arrow.

2. **Add the "every real X has one of these" list.** For a Texas
   convenience store: ice freezer, propane cage, newspaper boxes,
   pay phone, coin-op air/water pump, sandwich board, cigarette-
   butt urn, bike rack, WE CARD sticker, credit-card logos,
   Help Wanted sign in the window, dedicated lot light pole at
   the SW corner, wet-floor sign, slushie machine, coffee station
   with two pots, roller grill with visible hot dogs, fluorescent
   ceiling fixtures, Coke door cling.

3. **Each detail names itself**, in the mesh name. `KwikStop_
   IceFreezer_GlassTop`, `KwikStop_TasteHome_BurgerBun`. Future
   passes can find and modify any specific element by grep.

4. **Tie at least one detail to canon** so the polish READS as
   "this writer paid attention" rather than "the engine emits
   stuff." The recursive-reflection nested rectangles on the
   middle cooler door are Maya zine #11's "infinite recursion"
   detail rendered as five shrinking nested panels.

5. **The visible cluster matters more than absolute count.** A
   real store has clutter ARRANGED in zones: door zone (sandwich
   board, butt urn, mat), corner zone (ice + propane + news
   boxes + air pump), the pylon zone (sign + lottery + plinth),
   the lot edge (lamp pole). Building one zone at a time keeps
   each meaningful instead of confetti.

6. **A canon-named NPC in the right spot** is worth ten anonymous
   props. Diego at the ice freezer makes the freezer mean
   something the next time the player sees it.

7. **The cluster makes the locale a REFERENCE for the rest of
   the chapter.** Once Kwik Stop is dressed to this level, the
   Diner / NexCorp Gas & Go / Cosmic Comics will read as less
   polished by comparison — that's the cue to apply the same
   pass to them.

### 2026-06-15 · automated building-road overlap audit

User complaint: "buildings bisecting roads, etc. Pass through
the whole map with a fine tooth comb, getting things looking
NORMAL." Manual checks were missing the marginal cases (road
quad reaches 2-5m into a building from a tangent angle).

Wrote a Python audit: load build module with stubbed bpy, walk
every `ROAD_CORRIDORS` segment, sample at 3m intervals along
each centerline, compute distance from each sample to every
known building rect; flag any case where `dist < road_hw`
(road quad overlaps building).

8 overlaps detected in one run, all fixable in 30 minutes:
- 2 false positives (multi-component "buildings" — TruckStop is
  a garage + fuel canopy + asphalt lot, audit needs the actual
  garage rect not the whole footprint)
- 6 real cases — fixed by either trimming the road corridor
  endpoint OR shifting the building footprint a few meters

Rule: every time the road corridor list changes or a building
position changes, RE-RUN THE AUDIT. The audit catches what eyes
miss after the third zoomed-out flythrough.

The audit script lives inline in the agent transcripts; should
be promoted to a real `tools/audit_overlaps.py` if this comes up
in a third pass.

### 2026-06-15 · human-figure anti-derpy pass

User complaint: "people look derpy, have you played with
sculpting by subtraction... see a picture in your head in three
dimensions and just whittle away?"

Can't do real boolean carving on the Blender-Python primitive
output without bloating the mesh, but I CAN approximate the
carved-sculpture silhouette by **stacking small primitives at the
anatomical landmarks every PS2-era character model uses.**
Working list captured in `human_sculpt.py`:

HEAD (formerly: 1 sphere + maybe hair):
- skull (squashed sphere, 10 segments for smoother hairline)
- cheekbones (2 small spheres at eye height, sides of head)
- jaw line (angular box across lower face)
- brow ridge (skin ridge above eye line)
- eyes (white sclera + dark pupil, always)
- nose (pyramidal skin nub) + nose shadow (darker strip)
- upper + lower lips (two-tone, lower slightly wider)
- eyebrows (hair-color accents above eye line)
- chin (skin extension below mouth)
- ears (when with_ears=True)

TORSO (formerly: 1 tapered cylinder):
- pelvis box
- BELT band + buckle on the front
- main torso cylinder
- chest cap (squashed sphere bulging forward at upper chest)
- waist band (darker contrast ring at natural waist height)
- collar (V-shape darker at top of torso, jacket-color * 0.65)
- shoulder caps (1.6x arm radius squashed sphere)
- yoke band + accent (existing, kept)

ARM split (formerly: 1 cylinder):
- shoulder cap
- upper arm
- elbow bump (1.05x arm radius)
- forearm (slightly thinner toward wrist)
- hand (squashed sphere fist)
- thumb stub
- 3 knuckle bumps on back of hand

LEG split (formerly: 1 cylinder):
- main leg taper
- knee bump (1.10x leg radius at 52% height)

POSE OPTIONS:
- standing (default; 10% lateral offset for relaxed natural)
- right_mic (existing)
- arms_out (existing)
- hands_on_counter (NEW — clerks at workstation)
- arms_crossed (NEW — observers / relaxed)
- hands_pockets (NEW — casual idle)
- one_arm_lean (NEW — leaning against something)

HAIR STYLES added:
- ponytail (crown + trailing cylinder + tie band)
- cap (baseball cap crown + bill)
- beanie (tall rounded knit + darker rolled brim)
- mohawk (center fin box)

After these 6+ passes the chapter-1 NPC cast reads as 8 visibly
distinct people in 4 different work poses, not 8 instances of
the same stiff figure. Distance from "block silhouette" to
"recognizable PS2-era human" is exactly the 20-ish anatomical
landmark primitives added.

Rule: when a figure reads "derpy," ENUMERATE the 8-12 silhouette
landmarks a real person has and add a primitive for each. Pure
sphere/box primitives at the right positions outperform
boolean-carved meshes for low-poly stylization.

### 2026-06-15 · neighborhood "lived-in" pass

When a residential block looks like "Roblox baseplate with
houses on it" instead of a real neighborhood, the missing
ingredients are usually:

1. **Curbside mailboxes** — one per house, alternating sides
   along the street at ~22m spacing. Wooden post + grey rural
   box + red flag. Without these the houses read as
   uninhabited.
2. **Continuous street tree canopy** — both sides of every
   residential street at 18m spacing (closer than arterial 25m
   so the canopy reads as continuous). FOUR SPECIES cycled
   per-block (oak / maple / pine cone / pink dogwood) so each
   block has visible variety instead of "identical green
   spheres."
3. **Residential streetlamps** — 4m pole single shoebox head
   at 30m spacing alternating sides. Different scale from the
   arterial 6m twin-head — uses the visible-from-distance
   difference to signal road class.
4. **Belt + buckle + ankle bumps on NPCs** — even at distance,
   the small per-person details register as "humans" rather
   than "props."

Each of these is ~10 lines of corridor-walking code wrapping
`_emit_X` in build_harmony_terrain.py. They add ~30 primitives
per residential street but the perceptual lift is large.

### 2026-06-15 · arterial civil-engineering + every-house micro-detail

Pass through HCE focused on roads + landscape design + adding
small per-house details that vanish individually but compound
into "designed neighborhood" perceptually.

**Arterials got the proper civil-engineering treatment:**
- Double-yellow centerline (no-passing arterial standard) +
  dashed white lane lines between center and edge for full 4-lane
  striping.
- Fire hydrants at ~120m spacing on the sidewalk side, alternating
  sides so no two hydrants sit on the same side in a row.
- Wooden utility poles at 50m spacing with crossarms, ceramic
  insulators, drum-shaped transformer cans every 4th pole, and
  3 sagging phase wires + 1 neutral neutral wire connecting
  consecutive poles. Custom `_wire()` oriented-box helper required
  for the diagonal wire runs since `_make_cyl_local` doesn't yaw.
- Red stop signs + white painted stop bars at every connector
  intersection with an arterial (NRLink, CCLink, NXHQLink,
  HospLink, OTLink, ECDSLnk, WCommL, TSLink, DILink). The
  CONNECTOR side stops; the arterial has right-of-way.
- Cul-de-sac center islands (East CDS + Phase 2): 3m circular
  curbed planter with shade tree + 4 ornamental flower clumps.

**HarmonyPark landscape pass** added a figure-eight walking loop
(pool + north park lobes), spur paths to playground and community
garden, an octagonal white-painted gazebo with hipped roof + low
railing skipping the south entry, 3 picnic tables on the east
lawn, 4 mulch flower beds with seasonal color, 5 ornamental
cherry/maple specimens at path corners, 4 extra benches along
the loop, and a stone-pier park entry sign.

**Per-house micro-details on _build_suburban_house** (which means
they propagate across every NorthRanch, Phase 2, East CDS, West
Estates, Phase 3 house in one touch — single point of insertion,
multiplier of effect):
1. Foundation shrubs — 4 evergreen shrubs in mulch rings along
   the front wall. Standard American yard staple.
2. Front walk — 1.2m × 3m concrete path from porch front edge
   out into the yard. Connects "porch" to "rest of yard."
3. Yard specimen tree — single deciduous tree seeded
   deterministically by house position (varies trunk height
   4.2-5.8m, canopy radius 1.8-2.55m, side of walk L/R, distance
   from front wall 5-6.5m, and seasonal color most green w/
   occasional autumn orange ~1/13 houses).

Lessons that came out of this pass:

- **Single insertion points are force multipliers.** Adding to
  `_build_suburban_house` instead of editing each neighborhood
  separately turns 28 lines into 80+ houses with the new detail.
  When considering any per-instance detail, ask first: "is there
  a shared builder I can extend?" Editing per-neighborhood is
  almost always wrong when the houses share a builder.

- **Use deterministic seeding for variety.** `(int(cx*7) +
  int(cy*13)) % 100` gives every house a per-position "DNA"
  number. Same house = same tree every build, but next-door
  houses get visibly different trees. Beats either pure random
  (non-reproducible) or no variation (every house identical).
  Reuse this pattern for foundation shrub variation, fence type
  variation, mailbox color variation, etc.

- **Civil-engineering road furniture is mostly corridor-walking
  loops.** `_emit_hydrants`, `_emit_utility_line`, `_emit_lamps`,
  `_emit_mailboxes` all share the same skeleton: walk a Catmull-Rom-
  smoothed polyline, accumulate arc length, emit a thing every N
  meters offset perpendicular by M meters. Could be a single
  `_corridor_walk(pts, spacing, side_offset, alternating, emit_fn)`
  helper. Worth refactoring once you have 5 of these.

- **For oriented thin geometry (wires, crossarms, railings)
  the helpers `_make_box_local` / `_make_cyl_local` are
  axis-aligned only.** Use `_finalize_mesh` directly with custom
  vertices for anything that needs to point along an arbitrary
  XY direction. Pattern: compute unit direction + perpendicular,
  emit 8-corner box verts using those basis vectors.

- **A 0.30m thin curb is visible from gameplay distance** but
  reads as detail rather than clutter. For pool decks, planter
  rings, cul-de-sac islands, gazebo skirts, this scale is the
  sweet spot.

### 2026-06-15 (cont.) · the position-seeded variety pattern

Continuing the per-house micro-detail grind, a clear authoring
pattern emerged that's worth codifying:

```python
seed_feature = (int(cx * PRIMEA) + int(cy * PRIMEB)) % 100
```

Where `(cx, cy)` is the entity's world position and `(PRIMEA,
PRIMEB)` is a per-feature prime pair (use a DIFFERENT pair for
each feature so that seeds decorrelate — same house should not
always get both a car AND a chimney on the same side).

Then the seed drives:

- **Presence gates**: `if seed < N` selects N% of instances
  (trash bins on 40%, parked cars on 55%, boulders on 30%).
- **Discrete variant choice**: `palette[seed % len(palette)]`
  picks a color / type from a fixed palette.
- **Count variants**: `n = 1 + (seed % 3)` picks 1-3 rocks etc.
- **Continuous size variants**: `(seed % 5) * 0.10` adds
  per-instance jitter to dimensions.
- **Sub-feature seeds**: `(seed + r * 11) % 100` derives a
  per-sub-instance seed for varying multiple things on the same
  parent (e.g., 3 rocks per yard each with different size/color).

Why this beats both alternatives:
- vs. pure random: every build of the same script produces the
  SAME map, but neighbors look different. Reproducible art.
- vs. no variation: solves the "identical houses" toybox feel.

The pattern stacks. Within `_build_suburban_house` we now have:
- yard tree (seed_yt = cx*7 + cy*13)
- foundation shrubs (no seed — present always)
- chimney + vent (seed_roof = cx*11 + cy*7)
- shutter color (seed_shut = cx*3 + cy*5)
- driveway car (seed_car = cx*17 + cy*23)
- curbside trash bins (seed_trash = cx*13 + cy*19)
- xeriscape rocks (seed_rock = cx*23 + cy*17)

All keyed off `(cx, cy)`, but each feature uses different primes
so two adjacent houses (~30m apart) have visibly uncorrelated
feature sets. Co-prime selection prevents the "every-other-house
clone" pattern that emerges if you share too many prime factors.

Architectural detail rule that came out of this:

**For any helper used by multiple call sites, supporting both
X- AND Y- alignment is mandatory.** The `_build_parked_car`
helper bakes in Y-axis orientation (4.4m long along Y), and as
a result the driveway-car pass had to skip X-facing houses.
That's a wart — half of one neighborhood gets cars and half
doesn't. Either pass the orientation through, or build the long
axis from a unit-vector argument computed from `_face_axis()`.
Next refactor target.

### 2026-06-15 (deep grind) · stacking and coordinating per-house features

After the seed-pattern was established, kept pushing more
optional per-house features. The list as of this session:

ALWAYS present (every house): foundation shrubs · front walk ·
yard tree · chimney + roof vent · gable vents · window shutters ·
backyard fence · backyard tree.

OPTIONAL (per-house seed gate): dormer 25% · parked car 55% ·
trash bins 40% · landscape boulders 30% · basketball hoop 25% ·
yard sign 12% · backyard pool 12% · garden shed 25% · front
hedge row 35% · rear patio + BBQ 30%.

Coordination patterns that worked:

1. **Anti-overlap coordination via shared seeds.** When two
   optional features want the same yard region (pool + shed),
   one reads the other's seed and flips its side. Stops the
   "pool inside the shed" rendering bug without needing global
   geometry checks. Cheap, deterministic, and the artist
   doesn't have to think about it.

2. **Side preference rolled into the seed.** Each feature
   picks a side (`sgn = -1 if seed % 2 == 0 else 1`) before
   choosing position. Different features use different parity
   so two features that often clash (yard sign + walk; trash
   bins + parked car) sit on opposite sides reliably.

3. **Decoration density felt good around 1 detail per ~30 m²
   of lot area.** Too sparse and the yard reads as empty;
   too dense (every feature present on every house) reads as
   game-spawned clutter rather than lived-in. The gating
   percentages above were tuned by gut, but match real
   neighborhood walking-tour aerial photos.

4. **Park furniture as the "small real park" cluster.** Trash
   cans, drinking fountains, dog waste stations, BBQ grills,
   benches — none of these matter individually, but the
   absence of ALL of them is what makes a park read as
   "video-game lawn." Hand-place them at path corners, not
   evenly distributed: real parks have furniture concentrated
   at the destinations (gazebo, picnic area, playground), not
   the connector paths.

5. **Adapter helpers > duplicated geometry.** When the
   `_build_parked_car` Y-only limitation caused half the
   driveways to be empty, the fix was a 20-line rewrite to
   compute body/cabin/wheels from a unit-direction vector
   instead of hard-coded Y geometry. Now all 4 cardinal
   orientations work. Pattern: when a helper is hard-axis,
   parameterize via a unit-vector + perp basis instead of
   if-branches. Less code, more flexible.

Arterial-level passes added this session: stop signs at every
connector approach, painted stop bars, cul-de-sac center
islands, school-zone speed bumps, storm drain grates,
commercial pole signs at EastComm businesses, landscape berms
in undeveloped arterial frontage, HarmonyPark furniture
cluster.

What still feels primitive (next pass targets):
- House wall color variation within a neighborhood. Currently
  cycles through 4-5 palettes; could be expanded to 10-15
  with seasonal accent variation.
- Driveway curb cuts (flared concrete apron where driveway
  meets road). Currently driveways T-bone the curb.
- Sidewalk seam joints on residential walks.
- More variety in commercial signage (lit channel letters,
  banner signs on smaller storefronts).
- Commercial loading docks / dumpsters more thoroughly placed.

Commercial rooftop HVAC + vents + ducts: DONE this session
(see build_commercial_rooftop_mech). Most visible-from-above
"this is a real commercial building" tell.

### 2026-06-15 (terrain triage) · the FOUR systemic failures behind "still looks busted"

After 30 commits of per-house micro-detail, the user reviewed the
result and said it still looked "busted" with specific complaints:
houses floating on hills, rivers floating, buildings in roads,
roads cut-and-pasted at corners, suburban house islands without
connection. The detail passes weren't the problem — the
foundational systems underneath were. Diagnosed and fixed in one
session:

**1. River floating above the channel** (most visible bug).
Cause: mesh grid was 120×84 (10 m cells) but the creek's full-
carve band was only 3 m wide. Vertices straddling the channel
fell OUTSIDE the carve, so triangulated terrain "tented up"
between samples — the water plane stayed at floor_z+0.6 but the
surrounding terrain rose 2-3 m above it, making the water look
like it was hovering in mid-air. Fix: GROUND_NX 120→200 (10 m →
6 m cells) AND CREEK_CHANNEL_HW 3 → 5 m. The carve band now
always catches both bordering grid vertices on a 6 m grid (worst-
case offset between channel CL and nearest column is 3 m < 5 m).
General rule: **a carve band's full-width must be ≥ the grid cell
half-diagonal** or the carved feature will visually disappear
between samples.

**2. Houses half-floating on hills.**
Cause: each suburban house's slab sat at `ground_z = mesh_z(cx,
cy)` — a single-point sample at the slab CENTER. Terrain across
a 14×9 m footprint varies up to 0.75 m, so the high corner
floated and the low corner buried. Fix: a FOUNDATION SKIRT — a
concrete-colored box extending from the slab down to MIN(mesh_z
at 9 footprint sample points) − 0.5 m. The visible foundation
ALWAYS meets the ground at the high corner; on the low side it
pokes 0.5 m below grade for safety margin. Same trick will apply
to commercial buildings.

**3. Building/road overlaps the curated audit missed.**
Cause: `audit_overlaps.py` used a hand-edited BUILDINGS list. Any
building added to the build script that wasn't ALSO added to the
audit silently slipped through. Fix: rewrote the audit to
intercept every `_make_box_local` call during a stubbed build,
filter to building-sized boxes (≥4×4×2 m, excluding slabs/roofs/
lots/sidewalks/etc.), and check each against ROAD_CORRIDORS.
Adding a new building no longer requires touching the audit.
Caught 4 overlaps in the wild: SS_Office 2.8 m into ECommS,
P2 cul-de-sac house straddling the inlet road, ECDS cul-de-sac
house straddling its inlet, and the original culprit. Lesson:
**curated audit lists rot silently; intercept-based audits catch
everything.**

**4. Roads cut-and-pasted at corners.**
Cause: `build_intersections()` emitted a SQUARE asphalt slab at
every road-road intersection. Square slabs read as obvious "step"
corners. Cause #2: polyline BENDS within a single corridor had
no corner geometry — two consecutive road quads met at an angle
with a visible angular seam. Fix #1: intersection slabs are now
16-sided regular polygons (radius = max(hw)+0.8 m), which read
as proper curb-radius junctions. Fix #2: new
`build_road_corner_fillets()` emits a 12-sided plate at every
waypoint where the turn angle exceeds 25°, hiding the angular
seam between adjacent quads. Lesson: **square slabs in a curve-
based world always read as stitched, even at intersections;
small round/octagonal plates fix the silhouette for ~16 verts
each.**

**5. House islands without connection.**
Cause: each house had a 3 m concrete front walk that ended in
midyard — so visually the house was disconnected from the
sidewalk by 6 m of grass. Driveways went straight from garage
to curb with no flare, just a rectangle butting up against the
road. Fix: walk extended to 9 m (full setback distance from porch
to sidewalk) AND `_build_driveway()` now emits a TRAPEZOIDAL
FLARE for the last 2.5 m before the curb, widening to 5 m so it
reads as a real curb-cut apron. House → road network now reads
as connected.

**6. Humans read as Figlo toys.**
Cause: baseline PROP had narrow shoulders + uniform-width torso
(0.46 m shoulder, 0.20 → 0.18 m torso radius). Reads as a
cylinder, not a body. Fix: PROP shoulder_w 0.46→0.50,
torso_r_top 0.20→0.23, torso_r_bot 0.18→0.15 — a clear V-taper
torso silhouette. PLUS introduced BODY_PROFILES dict with 8
variants (male_avg, male_tall, male_heavy, female_avg,
female_slim, teen, child, elderly) applied as PROP multipliers
in a try/finally around the build pipeline. Added skin + hair
color palettes. The ambient_npc cast went from 15 identical
silhouettes to 20 varied bodies (kids, a heavy-set truck stop
attendant, an elderly mourner, a teen with a ponytail, a mom
and toddler at the plaza, etc.). Same for the chapter-one cast.

---

### Workflow lessons baked in from this triage

1. **Before adding more detail, audit the systemic layers.**
   Particle-level fixes don't matter if the river is floating.
2. **Per-vertex sampling on coarse grids ALWAYS aliases narrow
   features.** If your feature is < grid cell width, either the
   grid gets finer or the feature gets wider (with a carve band
   that catches at least one cell vertex on each side).
3. **Single-point sampling for multi-point geometry is wrong.**
   A slab sitting on a tilted terrain has 4 corners, not 1; sample
   all of them and take min for foundation top.
4. **Curated lists rot.** Any tool that maintains a parallel list
   of "things to check" will silently miss the next addition.
   Intercept-based audits don't have this problem.
5. **Curve worlds need curve geometry.** Square slabs at curve
   intersections look stitched no matter how big they are.

### 2026-06-17 · Diner booth iterations + windows + cathedral gauntlet floor

- **Booth orientation matters — benches PERPENDICULAR to the
  window wall is the only configuration that works.** Iteration 1
  had benches parallel to the wall (long-axis along the wall);
  patrons couldn't enter because the dividers + table sealed the
  alcove. Iteration 4 finally got it right per the reference
  photo: benches' long axis is perpendicular to the wall, dividers
  only span wall→table (not to the aisle edge), east end is open,
  patrons step in from the aisle. **Rule:** before building any
  alcove seating, draw the entry path. If the aisle side isn't
  open at the bench's open end, the booth is sealed.

- **Picture windows: don't add a glass slab. Leave the opening
  empty.** Vertex-color builds can't express transparency. A solid
  "RiverWindow_Glass" box at the opening becomes an opaque blue
  wall the player can't see through. Solution: omit the glass
  slab entirely, add only the brass frame + mullion grid; the
  player sees straight to the exterior geometry built by
  build_enhanced_river_view. **Rule:** any window that should
  read as "see-through" gets NO glass — just frame + mullions.

- **Hull skin must wrap EVERY annex.** Adding a closet or hallway
  annex outside the main shell without extending the
  build_riverboat_superstructure hull-skin pass leaves those
  annex's outer walls looking unfinished / "exposed to the
  elements" per user feedback. **Rule:** every annex added to a
  building gets a corresponding `Hull_<Annex>_*` skin pass with
  red trim band + gingerbread cornice, matching the main hull.

- **Helpers don't auto-port between builders.** `make_sphere_low`
  was defined in build_diner.py but not in
  build_cathedral_interior.py; copying a code pattern that uses it
  fails with NameError. **Rule:** before reusing geometry code
  between builder files, grep for every helper it calls and verify
  the destination file has them all. If missing, copy the helper
  definition over too.

- **Pre-existing layout bugs surface when scenes restructure.**
  The diner's north wall had a 13m-wide segment centered at
  X=+5.85 extending 3.35m past the east shell wall — pre-existing
  but unnoticed until I added the bar door cut. **Rule:** when
  modifying a wall segment, verify the existing geometry's
  center+size math first; don't assume.

- **Round cylinders + spheres beat boxes at eye-level.** The
  rectangular ceiling fans were flagged immediately as "boxy."
  Replacing the box motor housing with a cylinder + downrod +
  spherical light globe + bladed cylinders read instantly as a
  real fan. **Rule:** anything the player sees at eye level
  (lamps, fans, kettles, wheels, pots) gets cylinder/sphere
  geometry, not box approximations. Boxes are fine for walls,
  floors, and far-distance silhouettes.

- **22-arcana floor stations work as canonical layout for the
  cathedral.** Per _GAUNTLET_BUILD_WIKI: "the whole tarot built
  into the floor." Each station gets a brass-stencil floor
  outline + Roman-numeral plaque + the canonical prop. This is
  more readable than dumping all 22 zones into a single open
  room: the outline makes each zone discoverable, and the prop
  signals which arcana lives there without text labels.

### TEMPLATE for next session

```markdown
### YYYY-MM-DD · <session focus>

- **<headline lesson>.** <one-sentence summary of what went wrong /
  what we learned, plus the rule that came out of it>.
- ...
```

---

### 2026-07-21 · Meshy image-to-3D hero-asset pipeline (untextured T2)

Added an external-API path to the 3D pipeline for HERO objects (statement
pieces a locale can't reach with procedural cubes) — image → low-poly
untextured GLB → normalized into the vertex-color pipeline. Two halves,
mirroring the house `runway_render.py` / `elevenlabs_render.py` pattern:

- `godot/tools/meshy_render.py` — stdlib runner. `POST /openapi/v1/
  image-to-3d`, poll, download `model_urls.glb` to `assets/3d/meshy/`.
  Auth via `MESHY_API_KEY` env or gitignored `.meshy_key`. Every request
  field passes through the queue's `params`, so the **T2 model id** and any
  new Meshy fields are data, not code. Defaults are the untextured low-poly
  workflow (`should_texture:false`, low `target_polycount`, triangle topo).
- `godot/tools/blender/build_meshy_import.py` — Deck-run normalizer:
  join → recenter (min Z→0) → scale to a real metre height → optional
  decimate → **bake a flat vertex-color layer + minimal material** (the T2
  output is untextured, so we give it the pipeline's flat identifier) →
  re-export GLB. Runs via `run_cathedral.sh` like every `build_*.py`.

Lessons worth keeping:
- **Keep the network half Blender-free and the Blender half network-free.**
  The runner runs anywhere (CI, this container); the normalizer runs on the
  Deck. Neither imports the other's world. Same split the audio/video tools use.
- **Pass API fields through as data.** A new model tier ("T2") or a renamed
  field shouldn't need a code edit — the queue's `params` dict is merged over
  defaults straight into the request body.
- **Untextured is the feature, not a gap.** T2's no-texture output drops
  cleanly into the vertex-color / Light3D / screen-space stack; the normalizer
  bakes one flat vertex color so it reads like every other locale mesh. Hero
  objects raise the silhouette ceiling, not the texture rule.
- Verified the Blender script with the STOP-RULE stubbed-bpy smoke test
  (main()/helpers run clean); real bpy-API correctness still needs a Deck run.
  Gitignore the key + raw `assets/3d/meshy/**/*.glb`; keep the manifest.

---

### 2026-07-21 · SlowstickDiorama · shallow 3D behind a 2D stick

`SlowstickDiorama.gd` (scenes/games/estuary_3/) puts a shallow 3D
diorama behind a slowstick's UI: a SubViewport with a slow-turning
UNTEXTURED low-poly hero object under a key+fill Light3D rig and a soft
ambient Environment. The flagship of the graphics program and the first
consumer of the Meshy pipeline — point `glb_path` at a normalized
assets/3d hero and it renders; with none it builds a procedural
"resonator" (stacked torus rings + core, one flat material) so the
pilot works before any asset exists.

Lessons / gotchas (Deck-verify — SubViewport 3D can't render in CI):
- **`show_behind_parent` on the SubViewportContainer** is how the 3D
  renders BEHIND a host Control's own `_draw` (e.g. Basilica's
  wireframe) instead of over it. A `_draw` parent draws beneath its
  children by default, so without this the diorama would cover the game.
- **`msaa_3d = DISABLED`** keeps the chunky low-fi silhouette — smoothing
  fights the silkscreen look. Tint/material come from the host's
  SlowstickLook on top; the diorama is the picture, joins "world_render"
  so F4 leaves it.
- Untextured is the point: a StandardMaterial3D flat albedo + Light3D
  gives the vertex-color-era read without any texture asset.
- Verify path: SlowstickDioramaDemo.tscn opens standalone (F6) to prove
  the diorama in isolation before any risky wire into a live stick.

### 2027-01-01 · Planned Community chapter 1: eight scenes on real sets, two of them on a real street

- **A room can stand on a real street.** In the set's wing: `"real"` the street, `"both": true`, `"at"` where the room
  stands on it, `"stand"` the same with the signs turned (the street stays at 0: its grass and leaves know no other
  place), `"cut"` boxes of the street that are not there this time (the house the room replaces, its lawn, a car on the
  drive). Shots and cues stay in the room's own metres. One street then serves the garage, the kitchen and a bedroom
  window; the bedroom looks at it from across, and every house is still there.
- **A lost model is often minutes away.** `meadowlark_circle.glb` and `miller_kitchen.glb` were gone; their Blender
  scripts under `tools/blender/locales` build them again in seconds with the `bpy` module, corner for corner. Check
  that the corners are the same and every baked light file of the old build still fits.
- **A new hour for a street costs a sun bake and a bounce bake** (half a minute each): `tools/splat/real/afternoon`.
- **A new hour for a painted room costs nothing:** a set file's `"day"` with one or two hours (`in`, `in_sat`,
  `ambient`, `lamps`). Low morning sun turns into plain afternoon light with `in_sat` near .6 and no `sun`.
- **A telephone at the ear**: the hand goes by the lips (`"lips": [±.108, -.055, -.022]`), fingers up and back, palm to
  the cheek, elbow down and a little forward (`[±.35, -1, .35]`), hold `phone_ear`. The hand follows the head: when
  somebody listens, let the eyes wander, not the head, or the elbow climbs over the shoulder.
- **A steering wheel** has a height from the floor, and somebody seated has another: take the wheel's place from
  `cars.py` and subtract where the body stands. Hands that hang over the rim are the sign of it.
- **`_lathe` winds the other way for a profile that runs up the outside**: pass `inside = true`, or one looks through
  the front at the back and the thing seems glossy and its topping is gone.
- **Lettering a picture-to-3D service makes up** ("ONITARD" on a clerk's back) is taken off the model's own sheet: the
  corners of the back tell which part of the sheet it is.
- **Something flat in life may be a flat picture** (a mural painted on a window, a page, a sign), taken from Andy's own
  painting and laid exactly where it is. Nothing else.
- Stills: what moves by itself in `_process` (a laptop's lid, a bell) is stepped by `StageFilm.gd` now, too. A free
  trial shot needs its `"t"`.
- **Somebody in a car rides in it**: `{"who": …, "do": "sit", "at": their place as the car stands at the start of its
  way, "rides": "van"}`. Without it a car drives off empty, and everybody sees it.
- **A shirt of two colours** (piping, side panels, a dark sleeve under a polo) goes through `solid_body.py --spec` with
  `"as_painted": true`; otherwise its cuffs are taken for paint that ran over and come out torn. `"tied": true` for a
  pony tail, or its root gets patches of skin.
- **A body that was changed is old in Godot until the import ran again**: `--headless --import`, then
  `check_character.py`, or the check looks at the one before.
- Cars of `cars.py` are mirrored on the way out: lettering on them is written backwards first. Look at every plate and
  every sign once, close up.
- Name tags: a picture-to-3D service writes scribbles. The tag's own place on the sheet is found from its corners in the
  round (flat, pale, this high on the chest) and the name is written there.

**A door someone leaves by has to open.** Sam's bedroom door was part of the painted wall, so she walked up to it and
was gone. What works, in an hour: (1) a picture of the door taken straight on in its own room with `StageFilm` (camera
square to it, whatever stands in front lifted out with the shot's `clear`), saved as the leaf's texture; (2) a real
leaf 36 mm thick with that picture on it and a knob on both sides (`sam_door` in `Ch1Things.gd`), its origin at the
hinge so that `drive` only turns it; (3) a dark landing behind (`sam_hall`), or the hole shows the sky; (4) the painted
door lifted out of that one shot with `clear`, a box for the leaf and a second for the knob. The hand goes to the knob
first, the leaf starts to turn a second later, and she is switched off only once the wall hides her.

**Read the chapter in the real game window before calling it done** (`tools/PlayThrough.tscn`, 2027-01-01). Stills of
the stage alone don't show what the game lays over it. Played hands-free at 3440 x 1440 from a clean clone, with only
what the file lists bring, this chapter showed six things no still had: a phone half behind the words, a head cut off,
F.T.'s messages in the game's own phone across Maya's face while she read them on her laptop (`"phone_in_hand": "box"`
in the stage file now leaves the words in the box), a camera that ducked under a shop sign, a hand left on a door, a
mouth behind the box. Keep what must be read in the upper two thirds. The stage never steps more than .05 s at a time,
so the film needs `--fixed-fps 20` or the people move slower than the voices.

**Lay a home out from how its people live, never from old paintings of it** (the Roberts house, 2027-01-01). Andy, on a
house that had been built round ten paintings so that all ten could be kept: "Lots of illogical placements of furniture,
and strange furniture at that. A fence in the house?" The paintings had carried the first set's mistakes along, and the
"fence" was a loom standing in the sitting room with nobody able to sit at it. What holds now:
1. Draw the plan first. Every piece answers three things: who uses it, from where, and what does it face? A sofa faces
   something, a chair has room to be pulled out, a loom has its bench, its light and its yarn, a cupboard can be opened.
2. Walk it. A body .46 m wide starts at the front door and has to reach every door, seat, window and cupboard; a spot
   that can't be reached is a fault in the plan, not in the test. 90 cm is a way through, 60 cm the least beside a table.
3. Look at each thing from across the room, in clay. If it could be something else (a loom a fence, a lidded can a
   street bin, a dark box on a wall a television), change the thing or its place before writing a word about it.
4. Name things in the painter's notes by what they are for ("the big wooden floor loom, a weaving loom with tight threads
   and a half-woven cloth"), and give each its box, so that it is painted once and as itself.
5. Two coats on a rail need a coat's width each. Names choose surfaces: a clay floor called Floor gets boards.
6. Paintings that no longer fit are put away, not built around. Say so, with what they cost.

**Major Arcana chapter 5: what the next chapter should know** (2027-01-01)
- **Measure an elbow, don't guess it.** A suit's elbow read from the picture sat 4.5 cm low on two men, and then no
  order brought a phone to the ear: the forearm was too long for its own upper arm. Shoulder to elbow and elbow to
  wrist are within a few per cent of each other. Put the joint where the sleeve creases and try `lips` with a phone first.
- **A hand on the face is told from the lips** (`"lips": [aside, up, out]`), never from the chest; it then holds when
  the head turns. For a phone start from aside .12, up -.07, out -.07, and use the ear the camera can see.
- **Loose sleeves have an inner sleeve** in models from a picture. Where the arm bends it comes through the outer one.
  Fold it away above the cuff; keep a hand's breadth of it at the wrist.
- **A neck or a hand in patches** (half skin, half pink) is paint, not shape: take the median of that skin and keep only
  the small light and dark over it. Hands want the neck's tone or they read as somebody else's.
- **Somebody in a moving car, filmed from outside**: `"along": "limo"` in the shot. The camera's own places are then
  counted from the car, and the street goes by behind. A camera told to travel at the same speed never stays level.
  Use the seat on the camera's side and the phone in the hand on the camera's side.
- **A tablecloth or a cup with a black star in its middle** is light baked on the one point all its triangles share.
  `dambrosios/table_tops.py` spreads the rim's light over it.
- **A night room by day** needs no new paintings when the walls are painted evenly: take the lamps' pools down, give the
  windows the painted river turned to day, and bake the light again from the windows (`dambrosios/day.py`).
- **Baked glasses stand between the lens and a close-up** and show as a glowing box at the bottom of the picture. Go
  round the table, don't lower the camera.
- **A thing carried in one picture stays in the hand in the next** unless the next shot says so. `hiero.py`'s `tidy` names
  everything a shot doesn't show as gone; do it for every act.
- Coffee, tea and ink are flat discs with little shine: a turned surface took the window's light and went white.
- A full page of writing is drawn with a pen (`things/john_page.py`), never as a row of dashes.

**Major Arcana chapter 6: what the next chapter should know** (2027-01-02)
- **A close face that looks torn is often only drawn with too coarse a brush.** At 3440 x 1440 a close face is 900 pixels
  tall and `StageView.gd` let the brush grow to 2.2: ragged hair, bites out of glasses, wobbly door frames behind. Give the
  set `"brush_most": 0.75` and look again at full size before repairing a model or a wall. Small stills never show it.
- **Things in a painted room smear because the painting was made for one place.** Keep from it only the slow light and let
  every piece wear clean stuff cut from Andy's own paintings, laid along its own length (`tools/splat/wear.py`, key `wear`
  in the fixes). Small things (jars, books, pots) get one clean colour each. A whole house took one evening; the recipe and
  settings are in `tools/splat/roberts/`.
- **Whatever a chapter keeps coming back to is built, not painted.** The dripping tap has eight close-ups: it is a turned,
  round thing in `LoversThings.gd` now, and the painted one is dropped from the bake (`drop`).
- **Measure, then look.** `ways.py`, `cams.py`, `hands.py` and `figure/in_furniture.py` go over all 117 lines in under two
  minutes each: who walks through whom, what stands right before the glass, which palm is how far from its thing. Most of
  what is wrong in a first layout is in those four lists.
- **Leaf shadows on boards need corners as close as their edges** (8 cm on a porch wall seen from two steps off), or they
  melt into brown smears. Old paint comes off in flecks along the boards (`"air": {"old_paint": 1}`), a little of it: at
  three times as much it was camouflage.
- **Two cars of one colour are the same car to anybody watching.** Repaint the one that isn't in the story.
- **A thing with several states (a mug full, half, empty; a door shut, opening, open) is several props.** When the next one comes in late in a shot, send the
  last one away at the same second, or both stand there: the wagon drove off with one door open and one shut, and no still taken early in the shot showed
  it. Have the step that saves the stage file do it for whole families of names; look at the END of every shot where something changes.
- **Flicker is two faces in one plane, and it can be found without drawing anything.** `splat/roberts/fight.py SHAPE` goes over a whole set in a second and lists which two
  things share a plane, where, and how much; `"nudge"` in the set's fixes moves one of them a few millimetres. In this house it was the trim over the sink window, in the very first view.
- **What the story handles must read as its material in a close-up.** A towel made of three soft lumps and a casserole with cream for foil passed every check but the eye. Cloth: gather it where
  it is held and let the ends fall. Foil: flat little mirrors that each show a piece of the place (`FOIL` in `LoversThings.gd`), never a grey with shine.
- **A hand told a place in the room is still told its directions in the body's own.** `"world": true` turns only `"at"`; `"fingers"`, `"palm"` and `"elbow"` are +z ahead of the person, +x their
  left. Written in the room's directions, everybody who faces north reaches with fingers pointing back at themselves, the elbow goes into the ribs and the shirt tears. Turn them by the body's yaw when
  the stage file is saved, and prove it on something held: print the thing's own axes and compare.
- **A tool sits on what it works on.** Work out where the grip has to be from the nut, not the other way round, then measure the jaw while it turns (here 1 mm). The same for a spout and a mug (`Pour.gd`).
- **Read the words box against the hands.** `"words": "left"` or `"right"` in a shot keeps the box off what the line is about.

**Elicia's bungalow, finished all the way: what every next room needs** (2027-01-01)
Andy, after playing chapters 0 to 5: "The interiors are all super rough and unrealized." This room is the bar.
- **Look at every shot full size, camera moving, before building anything.** `StageFilm` at two moments a shot, twelve to
  a sheet, then single frames at 3440. The old checks measured one still and passed a room whose boards were smears.
- **Melted close up means the paint ran out.** His painting gives about 1 mm to 4 mm a dot on a wall. Nearer than a
  metre the eye wants more. `weave.py` makes seven small repeating squares (wood, cloth, board, plaster, paper, rug,
  leather); `comp.py` marks every surface with its kind and direction; `painted_set.gdshader` lays the grain over his
  paint only when the camera is near, with slopes the room's own lamps light. His colours stay, the smear goes.
- **No mirrored stain.** A plaster picture that runs past its edge and comes back mirrored shows the same crack as a star.
  Keep every offset inside the picture, and take single loud marks out of anything that repeats.
- **Corners are exact numbers, not 16-bit steps.** On a 7 m room the step was 1 to 3 mm, and two boards laid 1 mm apart
  flickered. Any set packed before this wants packing again (diner counter, cathedral, dining room by day).
- **A window is a hole with a place behind it.** `"outside"` in the set file names a real place (`v5_bayou`): deck, grass,
  trees, a river that moves and mirrors. `RealPlace` draws only what a pane lets through, piece by piece, so a whole
  yard costs .3 to 1.9 million triangles and nothing at all when no window is in the picture.
- **Light comes from somewhere.** The sun is baked through the yard's own leaves, so their shadows lie on the floor.
- **What is poured goes where it is meant.** `Pour.gd` takes a spout and a spot and solves the speed between them, and
  refuses when they are too far apart. Set `POUR_SAY=1` and read how far off it lands. Use it for every pour, never a
  stream drawn by eye ("Elicia watering the window sill, not the plant").
- **Lived in** is a list, not a mood: kettle, mail, slippers, a cushion with a dent, tins, mugs, logs, tape, labels in
  handwriting, spines with titles. Each one usable and where somebody would leave it.
- **After moving furniture** run `in_furniture.py` on both halves, then look at each walk.
- **A room that wears paintings can have what Elicia's room has** (Andy on hers: "Yes, that's the bar"). `tools/splat/touch.py` gives each thing of it its own grain up close (wood, cloth, plaster, paper, rug, leather) and its own shine (glaze, wax, enamel, chrome), by the *names* of the set's shapes, in three seconds and with no new bake. Put a `"touch"` table in the room's fixes and a `"shine"` list (its windows and lamps) in the set's file. Bare wood takes the full grain; painted wood and glazed tile take 16 more on their number, or the grain stands on them like zebra stripes and the tile like sandpaper. First used on the Roberts house (`tools/splat/fixes/v5_roberts_kitchen.json`).
- **What is poured out has to leave by the lowest side of the brim.** A mug tipped in a hand leans whichever way the wrist took it. `LoversThings._empty` looks for that side every frame, waits until the mug leans 50 degrees, and stops when half a cup is out. And film it from the side of the palm: from behind the hand nobody sees it.

**D'Ambrosio's and Dante's, to the same bar: joinery, brass and a river with a city on it** (2027-01-02)
- **Wood reads by its mouldings, not by its picture.** `joinery.py` has the profiles (crown, chair rail, base, bolection,
  bead) and runs them round a room with mitred corners. `panel()` is a raised and fielded panel. One fine mahogany sheet
  (`fine.py`) serves every board, because what the eye counts are the edges that catch a lamp.
- **Brass, silver and glass need a room to mirror.** `cyc.py around X,Y,Z SPP` takes the whole room from one place;
  `comp.py` packs it, `set_around.gdshaderinc` bends it to the walls so a lamp stays where it hangs. Metal without it is
  mustard. Put `AROUND` and its box in the room's `build.py`.
- **A lathe's line runs from the top down and from the middle out.** Plates drawn from the rim in faced down, baked black
  and looked like slate. `light` at zero over a thing one can see means its front is its back.
- **Cloth falls by itself** (`fall.py`, Blender's own cloth, kept in `SET_WORK/falls`). Square linen on a round table hangs
  in four points; drawn by eye it is a bell.
- **Look at the room with sixteen samples before the forty-eight.** Colour and gloss can be packed again in two minutes
  with the light that is there. Only a moved thing wants new light.
- **A far city is built, not painted**: `real/river_city/far.py` (houses, towers, quays, a bridge, cars) and
  `real_city.gdshader` (each window its own). 130,000 triangles, 2.5 MB. Lamps are sprites never smaller than a dot of the
  screen, and the river's mirror has its own of them, drawn out long, which the waves cut into dashes. The cars ride on the
  deck: their bodies and their lights take their place from one line of numbers.
- **Nothing that shines may be drawn after the people's mark** (`render_priority` 1 at most), or the ink line goes round it.
- A wing with windows has its own `"outside"` in the set file, at the wing's own place.
- **Lamplight in waxed wood lies in strokes along the grain** (`painted_set.gdshader`, `streak`). A smooth spot floats in
  front of the board like a small ghost. Andy's nine paintings of the office have it in strokes everywhere.
- **Every narrow piece is cut along the grain**: `kit.py pack()` turns it that way by itself. Grain across a moulding looks
  like rope.
- **After a change of shape or stuff, `relight.py` before `comp.py`.** The patches sort themselves by size, so one leg made
  of other wood moves all of them and the light lies on the wrong things. `relight.py` lays each patch's light where it is now.

**Hands and arms, second round: what made them stop looking like a machine** (2027-01-02)
- Andy, on the first round: "Still robotic, not very fluid." Every number was clean. **Eased formulas look robotic however
  smooth they are.** Now a reach, a lift or a gesture takes its pace, its swing, its elbow and the lean of the back from a
  stretch of a recorded move (`tools/figure/moves.py`), and only where it starts and ends is the scene's own.
- **Measure jerks, not only distances** (`tools/figure/hands/jolt.py`). People stay under about 15 m/s2 and 1.4 m/s. It
  found a back that jumped when one recording took over from another, and hands twice as fast as anybody's. Ten seconds a run.
- **A move that would have to be faster than a person takes longer.** `HandPlay._unhurried` works that out by itself.
- **From lap to table the wrist comes up first and the fingers trail.** Fingers that lead read as somebody saying stop.
- **Feel the real skin** (`feel.py`): fingertips against a thing's true surface all through the move, and touch asked for
  as well as no cutting in. A thin thing (a plate, a phone) needs its two sides told apart, or the fingers settle inside it,
  and then look at its other side: fingertips showed through the plate for an hour while the numbers said 3 mm.
- **A glass stands on its table.** What is lifted goes straight up first and comes straight down; a recorded swing laid over
  that pushed it through the wood.
- **Don't patch a sleeve that was sculpted onto its body, make one** (`sleeve.py`): rings from the armhole to the hem shaped
  after the old one, in the coat's own two colours, led by the trunk at the seam and by the arm a hand further on. The
  coat's side under it is cut clean and closed. The elbow needs its point: one more bone that stands out as the arm bends.
- **A coat is two-sided**, so that a hairline gap shows cloth and not the wall behind him.
- **White things need shape**: a plate at 0.88 was a flat white disc in this light, at 0.60 it is china.
- **Look where the shoulder turns.** Andy, on the second round: "Shoulders look broken/sunken on 14." His arm turned 10.6 cm
  under the top of the coat; a real joint sits about 7 under it, padding and all. Hanging arms hide that, an arm out to the side
  then hangs from the armpit. `put_on.py` puts the joint right (`joint=`), and `BodyPlay` lifts the shoulder with the arm (a quarter
  of its rise, past 24 degrees) and fills out the top of the sleeve. Check every body with both arms out sideways, from the front
  and from behind, before its hands.
- **A square shoulder on a hanging arm is a step on a raised one.** Round the pad's end in the body itself, and let the bend run
  over the last 8 cm of the coat and the first 10 of the sleeve, never at the seam.
- **Out of a handle a hand opens while it draws back**, the way it closed while it came. Opening first and then leaving drags a finger through it.
- **A painted line is mended on the body, not in the picture** (`crisp.py`): each spot goes by what lies within 4 mm of it in space. Look first
  for triangles that borrow their picture from another place; painting there paints both. They get a clean spot of their own.


**The same hands and sleeves for everyone** (2027-01-02)
- Andy: "Fix one character first then apply it to others. Don't keep solving the same problem over and over." One tool
  (`put_on.py NAME`), one line of settings a person. When somebody shows a new fault the tool is mended, and everybody is built
  again with it. A fault mended by hand on one body comes back on the next.
- **Shape a sleeve after the arm that is there**: cut the arm into rings, take the outline's hull (a sleeve has no dents), fill
  what is torn from the rings beside it, paint it from the nearest old paint. Find the armpit on each side by itself.
- **Look at the shape before you blame the weights.** A flap at the waist of three figures looked like cloth that follows the arm. Three
  rounds of weights changed nothing: it stood out in the rest pose too, the stump of an old rolled sleeve. First ask whether the fault is there
  with the arms hanging (`lump.py`), then look at bones. Cloth below the armpit follows no arm at all: a tenth of an arm's way is 4 cm.
- **After a build, check that Godot has read it in.** An import that is cut off by a time limit leaves the old figure in place, and the next
  pictures show the old fault. Compare the time of the `.scn` in `.godot/imported` with the GLB.
- **A hand's place in the room moves with the person.** When somebody is sent to stand elsewhere, their `world` hands have to go along
  (`reach.py` lists hands farther from the shoulder than an arm is long).
- **A trunk is round.** Work on its side is done as if it were rolled out flat and rolled up again after. A new side piece never
  sinks in between its front and its back edge, and it is led by the outermost cloth only: linings and old rags lie deeper.
- **A spoilt arm takes the good one, mirrored.** Quicker and truer than any mending.
- **The first colour check lies near skin**: tell cloth from skin in Lab, by hue, not by brightness; hair over a shoulder is no shoulder.
- **The bright-colour tests find in a minute what eyes miss for a day.** `HoleFilm.tscn` plays any scene with every insides in magenta
  (`--stills DIR`); `SocketCheck.gd` puts every face before magenta from nine sides. Background beside the eyes on a dozen people came
  from a gap between lid and ball; `Sockets.gd` puts a dark bowl of flesh behind every ball, for everybody at once.
- **What people hold keeps its place, the hand moves to it.** Lines were staged with a thing where it looked right. `hands/holds.py`
  fits the whole hand to each thing's own surface (`PropDump.gd` writes the shapes down), and of all the ways to hold it takes the one
  the wrist finds easiest in the lines it is used in. `SplatStage._regrip` turns the old order into the new one.
- **Look at every hand that holds something, from three sides** (`HandFilm.tscn`). A whole chapter is one sheet.
- **Then look at each grip at full size in its own room** (`CloseFilm.tscn`), and at the moments between, not only the poses. What the small
  strips had passed: plates standing on edge in the second they were lifted, a folder through a bending waist, a cup beside the mouth. Plates
  are taken with the fingers already under the rim where it stands over the edge; a palm never turns over with a plate in it.
- **A rule that goes by the end of a name catches strangers.** `coffee_ear` is a cup held by its ear, and the telephone rule took it for `phone_ear`.
- **The first picture ever drawn of a figure can lack the face** (its moving skin is made ready while it is drawn). `StageView._drawn_once` draws
  everybody once before anybody looks.
- **A hand told in the room's directions points backward on whoever faces the other way.** `fingers` and `palm` are always the body's own.

**Movement with weight, in every scene** (2027-01-02)
- Andy: "Animation very rough and robotic." What reads as robotic is nearly always one of six things, and each can be measured:
  a hand that starts or stops at full speed, an elbow that flips, an arm locked out straight, somebody who changes pace from one frame
  to the next, a goal that jumps, and a recording played faster than it was made.
- **Measure before looking.** `StageMoves.tscn` plays a chapter without pictures and writes where everybody's joints are, 30 times a
  second; `hands/stagejolt.py` lists what is pulled harder than 15 m/s2. A minute a chapter. Under 25 with a top speed under 2 m/s is a
  brisk gesture; over 40 is always a fault. `hands/arms.py` prints what a hand is at, frame by frame, `hands/cues.py` what it was told.
- **Told hands move the recorded way** (`HandPlay.tell`): the stage only says where and how. A goal that moves with a turning body is
  followed; a goal that jumps is reached in its own half second; a take the stage made too short is stretched to what an arm can do.
- **An elbow has weight** (`BodyPlay._pole`): it swings round at a limited pull. With the wrist close to its own shoulder the
  arithmetic leaves the elbow free, and without this it spins.
- **A telephone at the ear**: the top at the ear, the other end toward the mouth, the wrist before the shoulder and the elbow hanging in
  front (`SplatStage._at_ear`). Nobody turns the face toward the shoulder on the telephone's side.
- **Nobody stops dead.** A new order in the middle of a step finishes that step; a new way takes over the old pace; corners are rounded.
- **A walk played quicker than it was recorded swings its arms less**, or they fly about. Dante's walk is left alone: Andy likes it.
- **Who walks through whom** is measured from the same tracks: `hands/through.py DIR`.
- **A resting hand lies beside the cups and plates**, never in them (`SplatStage._beside_things`; `hands/hits.py DIR` lists whoever still
  goes through one). How wide a thing stands is measured from its own points above the saucer.
- **Clothes have an inside** (`Portrait3D._inside`, bodies only). Where a coat or a collar gapes one sees the cloth's other side, in the
  cloth's own colour, and never the room. Drawn darker than the outside it was worse: sculpts are full of folds that turn over, and each
  became a dark hole. Faces keep one side: what lies behind the lids belongs to the eyes. Compare a whole chapter before and after
  (`hands/ab.py`), never one picture.
- **A patch under a tear is half the cure: lay the torn rim down on it** (`tools/figure/hands/knit.py`). A piece a centimetre or two behind a ragged
  edge still reads as a tear, because every tooth throws its own shade. Move the old cloth's points within 4 cm of the rim onto the new
  piece, fading out, and take off what is folded back there. Giving the cloth a second side (`lined`) made it worse: two skins flicker.
- **A scene that comes out black on a test machine may only lack the shared pictures** (`real_surf`, `real_slope`, `real_panes`, `real_tones`,
  `real_band`): every real place outdoors needs them, and a place without them simply never opens.
- **A palm on a table stays on the table** when the chest turns or leans; moved along with the chest, a fist sank into the tablecloth.
- **Nobody twice in a scene, and not the same few in every chapter.** Look at the cast list's models, not its names: `suit`, `lady` and
  `terry` were one woman. Another coat, shirt and hair colour (`hands/recolor.py`) make a new guest out of somebody from another volume.
- **What is turned in at a hem follows the sleeve's bend.** Carried straight on, the inner edge of a rolled sleeve came out behind the
  elbow as a patch of skin. Look at every elbow from behind, in the real room and its light, not only in front of bright pink.

### 2027-01-02 · Hands that hold: what only shows at full size
- Look at every holding hand at 3440x1440 from two sides before calling it held (`godot/tools/figure/hands/README.md`, `CloseFilm.tscn`). Small strips hid a hand through a notebook for a whole day.
- A turned thing (cup, plate, bell) drawn from the foot up needs `inside` in `_lathe`, or it is inside out: the near wall vanishes, the far one shows, and light falls on it backwards. `inward.gd` finds them. Two cups, four plates and a bell were.
- A cup is held by its ear with the fingers pointing up, the hand below and beside it; told any other way the wrist gives up and the cup tips.
- A flat thing needs an edge, a thickness and a back: the check folder is two padded boards with a spine, stitching and brass corners.
- **Hands that reach round somebody don't ride on the chest** (`"with": 0`). The chest leans toward what the hand reaches for; a target that
  moves with the chest moves away with it, and the head goes through the other's head a second later. In an embrace one stands a head's width
  to the side, so cheek lies by cheek, and the camera is where both faces show.
- **A card that turns over is cut on its edge.** A wrist can bring it edge on, not past that; the other side is a new shot with its own grip.
- **A flat thing needs the thumb in front and all four fingers behind**, and its real thickness, or an index fingertip comes through the paper
  (`hands/edges.py`). Try several starts and keep the best; the one start a hand-held mug gives a good ear for is another mug.
- **Make a fitted grip from the nearest one that works**, not from an open hand: the weaver's mug only closed once it began as the chief's.

### 2027-01-02 · Planned Community: the same hands for twenty people more
- Look at a body bent, not only standing. Skip's shirt was whole on a standing figure and split down the back when he sat; a strand of trouser hung between a driver's knees. `allround.py` shows a shot's pose from six sides.
- Walk through every scene with `close.py` and `pick.py` before filming it. 480 hands had been told their directions the room's way, and it only showed as a cup upside down here and a plate on edge there.
- Money handed over stays in the hand until it is told to go. `leftover.py` finds what nobody put away.
- A mirrored half of a shirt has to be led to the half it meets: sculpted backs are not symmetrical.
