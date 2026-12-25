# GEOMETRY AUDIT PLAYBOOK

How the headless geometry gates work, why they are trustworthy,
and the hard-won rules for keeping them that way. Read before
touching anything in `godot/tools/audit/` or before believing (or
disbelieving) an audit report.

**The suite** (`godot/tools/audit/run_all_audits.sh`, all gates
must pass):

- `locale_geometry_audit.py` — reach/horizon/camera-preset checks
  (the STUMP HUNT gate) + `check_gate_position()` (no code after
  `if __name__` in builders).
- `prop_overlap_audit.py` — pairwise AABB interpenetration with
  the natural-contact grammar (THE CLIPPING HUNT gate). Zero
  regressions: any locale outside the recorded holdouts reporting
  ANY clip fails the suite.
- `preset_vantage_audit.py` — every Background3D camera preset
  must SEE its locale's geometry (60° cone, 150m).

## Core rules

### 1. A recorded object must survive being USED

The recorder stubs stand in for real Blender objects. Builders do
arithmetic on helper returns, read `.name`/`.data`, assign items,
index palettes with results. `locale_geometry_audit._obj_stub()`
returns a `_StubVal` (float subclass answering every attribute /
call / index / iteration) with the real `.name` pinned. **Any
"partial: <error>" line in an overlap run is a stub-fidelity bug
to fix THAT DAY** — a builder that crashes mid-main() silently
drops the rest of its geometry from the audit. Riverfront recorded
141 of its 4,639 objects for the audit's whole first life this
way; graustark and the diner measured through the crash-fallback
path too.

### 2. Hook EVERY geometry helper, including vendored ones

`record_builder()` rebinds `make_box`/`make_cyl` in the builder's
globals AND `_make_box_local`/`_make_cyl_local` (harmony_terrain's
vendored copies — before that hook, the game's BIGGEST locale
recorded ZERO geometry and its six highway9 presets audited
blind). A new builder with its own local helper names needs a new
hook line; a locale whose recorded-object count looks absurdly low
probably has one.

### 3. Calibrate the grammar against the MODEL CHAPTERS

When the diner (best-verified space in the game) reports 130
clips, the grammar is missing construction classes — the diner is
not broken. Funnels pass through decks; tubs sit in sinks; seats
tuck under counters; ruins are rubble. Tune until the model
chapters read near-zero, THEN trust reports elsewhere. Every
excuse is BOUNDED (tuck ≤0.30, wall-join ≤0.30, container-press
≤0.25) so waist-deep burial still reports.

### 4. The `\b`-before-underscore regex trap

`\b` does NOT match between a word char and `_` — `stud\b` misses
`Stud_W`, `band\b` misses `RedBand_W`, `hump\b` misses `Hump_W`,
`path\b` misses `Path_Spine`. Every token that can be followed by
an underscore needs BOTH forms (`stud\b|stud_`) or a bare token.
This trap has bitten at least five separate times.

### 5. Deep interpenetration (≥0.2m) has been REAL every time

The audit's precision record across ~40 locales of triage: every
pair ≥0.2m that wasn't an explicit construction class was a
genuine defect — story props entombed in solid geometry (the
Bishop's letter inside the nurse counter, cedar_tower's folded
clothes inside the bunk frame, three cemetery lecterns inside the
solid mausoleum), double-booked wall stretches (montreal's
bookshelf vs kitchen, kwik stop's ice machine vs mag rack,
riverfront's strip mall vs TWO silhouette passes), vehicles parked
through fixtures, and camera-invisible ground errors. Treat a new
deep report as real until proven construction.

### 6. Wheels are a bug MAGNET — check the circle plane

Three distinct paddlewheel bugs in one day: riverfront's wheel
circle in the XZ plane while its axle ran along X (blades swung
through the stern every revolution); the diner computed the
fore-aft circle offset and NEVER USED IT (all blades stacked in a
vertical column diving under the road); graustark's paddlebox
naming split from its hull. Any rotating assembly: verify the
blade/spoke circle lies in the plane PERPENDICULAR to the axle,
and name every part into one assembly prefix.

### 7. Later passes double-book earlier passes' ground

The single most common real-defect class: a new dressing pass
authored blind to what already occupies the wall/lot/skyline.
Prevention: before placing at coordinates, grep the builder for
what else stands in that x/y range — and run the overlap audit on
the locale BEFORE committing the pass. The zero-regression gate
now enforces this repo-wide.

### 8. Silhouette/backdrop layers get NAMED as backdrop

Distant composed scenery (far bank, skyline masses, horizon
hills) legitimately interpenetrates itself — the grammar excuses
BACKDROP×BACKDROP only when BOTH names carry a backdrop token
(oppo/far/shore/skyline/_mass/billboard/...). A near object inside
a far one still reports. When authoring a new backdrop band, use
those tokens; when a detailed building pairs with a "mass", the
mass is probably standing in the playable field (riverfront's
armory was).

### 9. Camera presets cite builder coordinates

A CAMERA_PRESETS entry names the blender coordinates of the hero
objects it frames, in its comment (graustark entries are the
model). `preset_vantage_audit.py` enforces the geometric half
(the cone sees something), but only the comment proves someone
aimed at the right something. Diagnosis order for "scene renders
flat/empty": (1) GLB timestamp on the Deck, (2) preset origin vs
builder coordinates, (3) shot markers.

### 10. Never bump a gate ceiling to make the suite pass

The holdout ceilings in `run_all_audits.sh` (crumpled_barn — the
crumple IS the overlap; the diner's ≤6cm ticket tucks) are
records of ACCEPTED reality, not budgets. A regression means: fix
the builder, or — for genuinely natural contact — extend the
grammar with a BOUNDED, commented class. The grammar is the place
generosity lives; the ceilings are not.

## Natural-contact grammar index (draft 14)

Same-assembly prefixes (+ `Roof_<Bldg>` aliasing) · wall embeds
≤0.14 · wall-join ≤0.30 · container contents (center-inside, or
press ≤0.25) · surface z-seat ≤0.10 · furniture kiss ≤0.14 ·
struct joints + fastenings ≤0.15 · stair members through uncut
slabs ≤0.40 · stack/funnel through decks+ceilings · crowns ≤0.35
+ crown-over-roof + crown×flex (swing ropes) · plant×plant,
plant×(wall|rock), plant-holds-post ≤0.45, foliage nestle ≤0.15 ·
rock×rock, rock roots in ground · nonsolid volumetrics (water,
pools, falls, liquid, spray...) · buried infra · grounded-object
rule (proud of a ground/road sheet = standing; roads conceal
what's beneath) · backdrop×backdrop · vessel superstructure ·
terrain-water-bank-dock interlock · pier abutments ≤0.75 · berms
absorb planted things ≤0.65 · wheels seat ≤0.30 · seats tuck
≤0.30 · porches/porticos ≤0.30 · flex lines + drapes ≤0.30 ·
offerings ≤0.10 · mirror collage ≤0.10 · pillows/cushions ≤0.12 ·
mounted fixtures ≤0.20 · shelf-stored ≤0.10 · pew contents ≤0.20
· cues lean ≤0.10 · ducts along bands ≤0.15 · collars ≤0.10 ·
closet tools lean ≤0.20 · fork-enters-pallet.

Added 2026-08-12 when the shared modules became visible:
openings installed in walls (a window assembly occupies the
full thickness) · fitted cabinetry backs into its wall ≤0.40 ·
framing members BEAR into the wall they land on ≤0.24 ·
fixture bases/kicks abut ≤0.22 · mounted hardware through
walls and pegboards ≤0.22 · cords run into walls (any depth) ·
neon letters through their raceway ≤0.30 · tipped furniture
below the floor plane · knee walls are wall-class · blinds and
banisters classed · pans as containers.

## Recent lessons

### 2026-12-25 · a kit that moves vertices after it builds moves nothing in the recorder (pass 852)

- The splat stages' kit builds a thing at the origin and then moves its vertices
  (`stage_kit_b.placed`, `stage_kit_c8.placed_last`). The recorder saw the boxes where they were
  made: every house of a street stood at (0,0,0), 28,128 "clips" on one street. A helper that moves
  geometry after the fact needs a recorder twin that moves the recorded boxes the same way
  (`_rec_placed`, `_rec_placed_last`).
- A module the builders take with `from _props.X import *` cannot be stubbed (a stub's `__all__`
  is not strings): run it for real (the list in `install_stubs`).
- Square bounds of a turned part over-report: a turned chair's back "pokes" its seat, a curved
  street's row houses "clip" by metres. Until the recorder keeps a turned box turned, the splat
  stand-in stages are skipped by rule (`is_splat_stage`, `MEASURE_STAGES=1` to measure them), never
  baselined by the thousand.
- A merged branch whose builders never reached the recorder brings its findings all at once: read
  which rooms they are before reading the counts.

### 2026-12-21 · hung fabric is rigid; a moved rod moves its hand-hung panels (pass 820)

- The overlap gate let every curtain through: hung cloth matched "draped
  fabric conforms" (15 cm allowed) and the window stool matched WALLISH. But
  a curtain on a rod does not conform to a stool — it hangs straight and the
  stool goes through it, which is what the Machine's screenshot showed in
  Sam's room. A hung curtain is now judged first, before the soft and the
  wall exemptions: against anything that is not its wall, rod, hardware,
  glass or trim, it may only kiss (2 cm). It found 95 clips in nine rooms
  the day it went in, every one real.
- When a shared helper changes a dimension (make_curtains stood its rod 22 cm
  out on 2026-12-20 to clear the stool), hand-made parts that copied the OLD
  dimension stay behind: Diego's drawn blackout pair still hung at 7.5-10 cm
  under the moved rod. Grep the builders for the helper's prefix after such a
  change and move the siblings with it.
- A fix that spreads a row to clear one overlap can push its end into a
  wall: four 1.54 m booths will not fit 5.80 m, and spacing them to 1.52
  put the last one 24 cm into the Pit Stop's kitchen partition. Check the
  row's END against the room, not just the neighbour pairs. Sizing the unit
  to the room is the fix; overlapping again is not.
- Audit stubs must keep pace with builders: two fit passes added a builder
  doing arithmetic on `o.location` and one joining a stub module attribute
  as a path, and both crashed the dry-run and the vantage gate in every
  full suite until the stubs learned to add and to be a path.

### 2026-12-21 · a module-level path test under the stubs hides whole builders (pass 819)

- The pack-props rollout added `USE_PACKS = os.path.isdir(os.path.join(
  _PK.PACK_ROOT, ...))` at import in kitchen_kit / views / trees. Under the
  stubs PACK_ROOT is a _StubVal, os.path.join raised, and every builder that
  imports those kits stopped before recording anything. support_audit and
  prop_overlap_audit printed a traceback or NOTHING for them — not a failure
  the eye catches. The stub now gives `_props.pack_props` a real (absent)
  PACK_ROOT: the packs read as missing, as in a container without them.
- Builder code that edits bpy objects after the build (vehicle_cab's
  _raise_jd_roof) returns early unless `bpy.app.version` is a real tuple.
- The first run after the fix found a real defect the blindness had let in
  (Cedar Tower's three bunk guard rails, hung in air): after un-blinding a
  gate, read what it finds before anything else.

### 2026-12-18 · a stub's length from a sign-flipped subtraction (pass 766)

- The cabin's loft rail west of the ladder gap: centre `(X0 + 0.10 - 3.65) / 2`
  (right) but length `3.65 - X0 - 0.10` (wrong: 7.55 m for 0.25 m). A box
  sized from (start, end) must use `end - start` with both ends in the same
  sign. The centre came out right, so the box grew both ways from the true
  centre: through the wall on one side and across the room on the other.
  The Deck saw it as "lines running all the way across a scene, or
  through walls".
- The check that found it is cheap and needs no Godot. From the GLB's
  node translations and accessor min/max, list every part whose extent on
  an axis crosses a wall plane (by more than 0.25 m on both sides), between
  floor and plate height, skipping walls, roofs and the far backdrop.
  It found exactly one part in the cabin. Running it over every built set is
  a draft-6 target.

### 2026-12-11 · a builder that imports a private helper records half a set (pass 703)

The audits record a builder under stubs (`record_builder` + `install_stubs`),
not in Blender. Natalie's gale (`build_gale_2026_12`) imported `_rot3` from
`_props.geometry` inside its card loop. Blender built every card; the recorder
stopped at the first card that called it, and silently: marker_aim judged
`insert card` against a part that was not the Hanged Man, because the Hanged
Man was never recorded. `marker_reaim --tight` then "fixed" both gale frames to
aim at the wrong cluster — one at the rug, one with the card under the text
box. Rules: (1) a builder does its own small math (a local `_turn`), and
imports only the public `make_*` helpers; (2) when the audit's subject is a
part you did not mean, check that the part you meant was recorded before
re-aiming; (3) never take `marker_reaim --tight` for a set without diffing it —
it re-aimed a passing frame on the landing as well; (4) name a cloud's parts so
the cue's word finds the hero, not the crowd (`Gale_Aloft_Tarot_*` for the
cards in the air, `Gale_Aloft_HangedMan_Card` for the one the line names,
`insert gale` for the whole); and a thing in the air by design carries the
name part `Aloft`, or support_audit counts each one floating.

### 2026-12-10 · the preset pass must see only the preset's parts (pass 681)

- **What happened:** pass 681 built the Hendersons' roll-up door DOWN for one
  new view (`Door_Closed_*__henderson_garage_closed`). vantage_obstruction_audit's
  PRESET pass flagged the two OPEN garage views as walled by that door: it cast
  every box of the set into every preset, while its MARKER pass (since
  2026-10-18) already filtered by `__<view>` tags and (2026-10-30) strips.
- **Rule:** any gate that casts a view filters the set's boxes the way
  Background3D does — `view_tags.owners` (tags + VIEW_GROUPS) and the view's
  `strip` prefixes — before judging. A state built into one twin (a door down, a
  car in the drive, a figure on a stack) is otherwise "in" every view of the set.

### 2026-12-07 · marker_reaim.py writes on every invocation (pass 604)

**What happened.** `marker_reaim.py --help` (to read its options) ran the
tool over every locale and re-aimed a marker in airport_cabin before the
pipe closed; `marker_reaim.py <locale> --tight --dry` re-aimed five more in
the bakery — there is no help flag and no dry run.

**The rules.**
- Never run it without a locale argument. After any run, `git diff --stat
  scenes/` and revert the frames you did not mean to move — a re-aim to
  "the nearest named part" undoes a frame that was composed by render.
- A twin view's group lists grow (view_twin appends the twin): a builder
  that asserts a group's exact text must match the list's START, not its
  closing bracket (build_salty_tome_interior, pass 604).

### 2026-12-07 · what a part is NAMED decides whose subject it is (pass 600)

**What happened.** Dinner plates named `Dinner_Plate_Ben_*` made
`shot_closeup_ben` misaim: the aim gate found "ben" on the table, 44° off
the face frame. And `shot_insert_plate` aimed dead at one plate was "17° off
axis": with four plates on the table the gate's subject is the CLUSTER, and
its centre is the middle of the table.

**The rules.**
- Never put a character's name in a prop's part name. Name the PLACE
  (`Dinner_Plate_NE`) and say whose it is in a comment. (A person's own
  effects that a cue names — `Lena_Phone` — are a different, deliberate case.)
- An insert cue whose word matches several parts frames their cluster. If
  the line is about one of them, give that one its own word; otherwise
  frame the group.
- A cue word must be IN the part names as written: `supplies` does not find
  `Supply_*`, `stickers` does not find `Sticker_*`. Pick the cue word and
  the part name together.
- Compute an aim from the built GLB's part centre (a ten-line script), not
  from the builder's local coordinates through a shift you have to remember.
- Read a surface's HEIGHT to four decimals (`%.4f`) or from the builder
  line (centre + half the thickness). A two-decimal listing turned a table
  top at 0.765 into 0.76 and a banknote was built 4 mm inside it; nothing
  gated it until a render showed an empty table (pass 601-602).

### 2026-12-06 · a twin of a close-by-design view is close by design (pass 590)

**What happened.** Four twins of the truck's cab failed
`vantage_obstruction_audit` in the full suite ("FinnTruck_Dash_Top fills 67%
at 1.0m"): the cab is on the gate's `DELIBERATE` list, its twins were not.
The scoped gates run per locale had passed; only the preset pass in the
suite reads that list.

**The rules.**
- `view_twin.py` step 11 now lists the twin beside its source in
  `DELIBERATE`. `DELIBERATE_MARKERS` (per frame) is still by hand, and only
  after the frame has been read by render.
- After twinning a vehicle or any arm's-length view, run the PRESET pass
  too (`vantage_obstruction_audit.py` with no arguments), not only
  `--markers <locale>`.

### 2026-12-06 · a part that gains a view tag changes its NAME for every tool that matches names exactly (passes 580-587)
- Giving a prop a view tag (`Manila_Envelope__maya_bedroom_floor_open`) is
  the right fix for a one-scene state, and it renames the part. Three
  things then went wrong, each caught by a gate: plain shot markers
  resolved to other geometry of the same word (a fence board, a hall
  photograph — vantage_obstruction OCCLUDED), so the frame takes the tag
  too; a hero picture's labelled stand-in stopped matching its label
  (hero_art MISFIT — the audit matches base names now); and a kept-insert
  entry keyed on the old view went STALE (wrong_room_audit).
- After tagging, run for that locale: marker_aim, vantage_obstruction
  --markers, hero_art_placement --gate, wrong_room, locale_ambient. And
  restrict any picture on the stand-in with `not_presets` (never move it).

### 2026-12-06 · name a frame for its subject; `marker_reaim --tight` re-aims more than the marker you meant (pass 585)
- A frame of Petra standing at the back door was authored `insert
  back_door`. marker_aim_audit then asked for the DOOR's cluster on axis,
  and the re-aim tool tipped the lens 22 degrees down onto the door's
  lower half: her head left the frame. Renamed `closeup petra`, the gate
  treats it as a face frame and the aim is the author's. Name the marker
  for what the line is about; a person at a thing is a `closeup <name>`.
- `marker_reaim.py --tight <locale>` re-aims EVERY insert in that locale
  that is more than its tight angle off, not only the one the audit just
  reported: it moved an older, passing marker too. Read `git diff` on the
  .tscn after running it and restore what you did not mean to change.

### 2026-12-05 · the audit tools that FIX take no --help (pass 566)

- `marker_reaim.py` reads every argument as a room filter and re-aims what
  it finds: `--help` matched nothing as a filter and ran over every locale,
  turning a marker in airport_cabin before it was stopped. Read the tool's
  docstring (`sed -n 1,40p`) before running it; run a fixer on the one room
  by name; check `git status` after.

### 2026-12-05 · a part's name decides what the gates think it is (pass 547)

- support_audit drops anything whose name reads as FOLIAGE (`_leaf_`,
  `_curtain_`, `_drape_`, `_steam_` ...) unless it also reads as a
  DOOR_LEAF (`door_leaf`, `window_leaf`, `lid_leaf` ...). A closet's bifold
  `Closet_Leaf_0` was dropped as a leaf, so its pull hung on nothing:
  `Closet_Door_Leaf_0` is a door. And marker_aim_audit wants the cue word
  in the subject's name (`insert paperback` misaimed at a book named
  `Dougs_Karamazov`, pass 542). Name a part for what it is AND for the cue
  that frames it.

### 2026-12-04 · in a lamp-crowded room, a new prop group is joined as it is built (pass 500)

**What happened.** Twenty-five breakfast parts (toast, plates, butter) on
the cabin table put cabin_interior 195 draw calls over its cap (10,298 vs
10,103) — about eight draw calls a part. The cabin is lit by more lamps
than the renderer lights per object, so StaticMerge cannot merge its small
parts at load; each part is its own object in every shadow and depth pass.

**The rule.** In such a room (the cabin, the Foxhole, the courtroom) end
every new prop group with `join_prefix(<prefix>)` — one object per group,
same view tag on every part — and fold in the older loose groups beside it
(the eggs' ten parts went with the toast). The cabin came back at 10,022,
under where it started. Check the room's headroom (`perf_baseline.json`
× 1.15) before adding parts, not after the gate fails.

### 2026-11-27 · a NAME is not a surface; a TERRAIN is not its bounding box (pass 475)

**What happened.** The user: "The sign is hovering over the pole." The
Old Yachats Road marker stood 5 cm above its post. support_audit passed
it because its name, Road_Marker, matched the shell word ROAD: any part
named with a shell word (road, deck, step, beam, wall, porch ...) was
ground to the gate, wherever it hung. Closing that read ~190 floating
parts in ~30 builders. Then the highway's new headland — one heightfield
recorded as one box from the sea floor to its crest — made every pole
arm, sea stack and road crack over it a "clip".

**The rules.**
- A name makes a part a shell only when the part is also SURFACE-sized
  (support_audit: its middle extent >= 0.40 m). Any gate that grants by
  name should also test the shape; a word in a name is a claim, not a fact.
- A big heightfield (over 60 m) is recorded as ~16 m tiles, each spanning
  only its corners' heights (locale_geometry_audit._rec_heightfield).
  The sea and terrain are wet to prop_overlap (water meets cliff), and a
  flat named decal (crack, dash, paint, pothole) on a terrain tile is on
  its surface.
- A rotated box's axes: geometry._rot3 rolls about local X, pitches about
  local Y, yaws about Z. A Y-long rail must ROLL to rake; pitch only
  twists it about its own length (the Miller handrail lay level over a
  raked stair, every baluster under it a different height). No gate reads
  rotation yet — draft-2 target.
- The heightfield's skirt closes with a bottom CAP at origin z - skirt.
  Put the origin below everything the terrain must not cover (the sea):
  at z 0 the cap was a floor at -0.3 m over 200 x 500 m that hid the water.

### 2026-11-27 · shared props and what no gate sees (passes 471-472)
- A shared prop's mistake is everywhere at once: make_lamp's shade was
  lathed upside down (11 cm at the bottom, 16 at the top) in 34 builders,
  and make_gable centres on the prism's MID-height, so a roof "set on" a
  wall top lets the wall's edges out through both slopes. No gate looks at
  a shape's orientation or a roof's seat; a close-up found each. When a
  frame shows a shared prop wrong, fix the prop, then grep its callers for
  the same assumption.
- A part with no view tag beside one that has one is a floater in every
  view the tagged part leaves: the press carried __hb_press, its plunger
  did not, and support_audit (which reads the full build) cannot see it.
  Tag the parts of one object together.
- marker_reaim.py --tight and marker_aim_audit disagree: the re-aim tool
  re-aims markers the gate passes, and its re-aim of the bakery's table
  frame FAILS the gate. Re-aim only the markers the gate names; diff the
  .tscn and put the others back.

### 2026-11-26 · a part named in shorthand is a part no cue finds (pass 467)
- `DB80_*` was the eighty-pound dumbbells, built and correct, and the line
  that names them cut to the floor mats because no cue word matches "DB80".
  Name a part by the word the prose uses (`Dumbbell_Eighty`), never by an
  abbreviation. Before ADDING a prop the text names, grep the builder for
  its parts under any name (a first try here built a second pair through
  the first: 2 clips).
- A batch edit script that asserts its first anchor stops at the first
  miss and leaves the rest unapplied — while the shell goes on to rebuild
  and gate the unchanged sets, which then look clean. Check the script
  printed its "applied" line before reading any gate after it.
- An anchor line copied from a builder can occur in two functions (two
  cars share their cab code): find the function first, then the line in it.
- A big object placed "beside" another by coordinates alone can land in a
  third object's footprint (the bale in the dairy case). Dump the region
  (`near.py`) before placing a large prop.

### 2026-11-26 · things under things; contents inside solids (pass 466)
- A flat prop can lie UNDER another prop and pass every gate (Maya's
  notebook under her books: same desk, both "supported", no clip reported).
  When a cued object never shows, dump the boxes within its footprint
  (`near.py` in the scratchpad pattern: every mesh whose bbox crosses a
  region) before touching the camera.
- Contents of a SOLID container must stand proud of its top: soup in a
  taper-cylinder bowl, yolk in a bowl, water in a seat ring. The primitive
  has no inside. (Third time: passes 460, 463, 466.)
- A cue word can be half of a compound part name: `coffee` matched
  `Coffee_Table`. When a cue has two candidates in a set, the marker must
  be placed by hand and the frame read.
- "Gaped", "splayed", "half-packed", "spilled": the verb is the state. An
  open container needs an inside, flaps or a lid off, and its contents.
- Builds running beside a render halve its speed; a 44-shot band took 75
  minutes with five rebuilds alongside. Batch the rebuilds.

### 2026-11-26 · metaphors, modifiers and shifted blocks (pass 465)
- A cue can be on a METAPHOR: "the chain rattled in his sleep" is not the
  neon sign's chain, "her own internal clock" not the alarm clock. Read the
  three lines before a cued line when the object seems arbitrary.
- Cue tags can carry a modifier (`[shot:insert mirror~]`): search for the
  cue word, not the closed bracket, before concluding a cue is absent.
- A part's coordinates in the builder source are not its coordinates in the
  GLB when the code runs inside a `shifted()` block (the Roberts' island is
  0.6 m north of its numbers). Read positions from the GLB (`bbox.py`)
  before computing a camera.
- A helper used inside a `shifted()` block must be one `plan.shifted` knows
  (make_box, make_cyl, the `_OBJ_XY` list): `make_rot_box` there would be
  built unshifted. Use axis-aligned boxes or add the helper to the list.
- When grepping a builder's log for "wrote", match the whole phrase
  (`grep "wrote /"`): "real" matches every "Montreal" mesh name.

### 2026-11-26 · what stands between the lens and the thing (pass 464)
- Before placing a close-up camera, list what stands within a metre of the
  subject on the camera's side (bbox dump of the neighbours): the diner's
  jukebox sits behind a 1.2 m booth divider, the hospice table behind the
  IV stand, the Briar Falls phone behind an info panel. The answer is a
  different SIDE or HEIGHT, not a wider lens.
- A big plain thing shot close is a wall: the fridge filled the frame as a
  blank panel. Give a large appliance its seams, handles and grille, and
  frame it with something beside it for scale.
- A table's contents need a camera above the tabletop; a marker authored at
  the table's own height shows its legs.
- A face or panel placed by an absolute coordinate can end up inside its
  own cabinet (the vending machine, y 7.80 in a body 7.33..7.88) and no
  gate objects: same-family parts may overlap. Derive a face from the
  body's front (centre - depth/2), never from a typed number.
- Read the line before dressing a prop: "the row of selection buttons taped
  over except for B-4" is a row, taped, one lit.
- Adding parts to a prop moves the cluster the aim gate centres on:
  re-run `marker_aim_audit` after any builder change, not only tscn ones.

### 2026-11-26 · linework moods read by outline; cloth holds nothing (pass 463)
- In an edge mood (`lithograph`, the blue cliffside look) fill colour is
  gone: a box is a rectangle whatever it is meant to be. A prop cued in
  such a chapter needs a SILHOUETTE made of its parts (the phone's hood and
  hanging handset, the key's bow and teeth, the feather's vane) and a lens
  tight enough that the outline is the frame. Check the scene's `[mood:]`
  before judging or building a close-up.
- The support gate reads ribbon / cloth names as cloth: nothing hangs FROM
  a ribbon. Lay the hung thing against something solid (the key against the
  mid rail).
- `make_lathe` caps its profile's ends: an open "ring" profile comes out a
  disc. A ring that must show a hole needs the hole's content drawn on top
  (the toilet's water), or four boxes.
- A cabinet built open for one line shows its inside to every other line.
  Which line carries the cue decides the state; the other line gets a view
  twin or nothing.
- A 57-shot render at ~60 s a frame overruns a 3500 s timeout: split bands
  over 45 shots, and start long jobs detached (`setsid nohup`) — a worker
  restart killed a suite and an import mid-run.

### 2026-11-26 · which way a prop faces; a name is a cue (pass 462)
- Jesse's guitar stood facing the wall behind it. A close-up of a
  one-sided object (guitar, TV, clock, framed picture on an easel, book
  spine) starts with "which way is its face, and can a camera stand in
  front of it inside the room?" — turn the prop before moving the camera.
- A part's NAME is matched by every marker's cue word: `Rick_Paperback_Book`
  made the aim gate treat the book as the subject of `shot_closeup_rick`.
  Never put a character's name (or another cue word in that set) in a
  prop's name.
- Removing a node from a .tscn with a regex: the header itself contains
  `[` (`groups=["vn_shot"]`), so `[^\[]*` stops mid-header and leaves
  half a node behind. Cut from the header to the next blank line instead,
  then `git diff --stat` the file.
- A lathe makes the round things boxes cannot (the football, a bowl, a
  bell); two frame rails that overlap at a corner z-fight to black squares
  — butt them.
- `marker_reaim.py --tight <set>` re-aims EVERY tight-failing insert in the
  set, not only the one you meant: re-render the others it names.

### 2026-11-26 · a ruin is its silhouette; a slab door is a wall (pass 461)
- "Fallen-in" has to read against the SKY from the insert's side: a broken
  gable, bare rafters, a door frame standing alone, a leaning wall. A
  collapsed roof modelled inside the walls is invisible from eye height
  outside them — hang one end of it above the wall line.
- A shut door drawn as one slab reads as wall or as a void (lit by nothing,
  recessed in a 20 cm wall). `objects.make_panel_door` (panels, light, knob,
  deadbolt, hinges, casing) and `objects.make_recliner` are shared; both
  take `Name__tag` prefixes and name their parts `Name_Part__tag`.
- Two coplanar proud strips (the muntins' crossing) z-fight to a black
  square: give them different proud depths.
- `support_audit` skips TERRAIN locales (small_wood_road among them): "0
  locale(s) · 0 floating" there means not read, not clean. Check leaning
  parts by eye in the viewer.

### 2026-11-26 · a frame centred on its subject can still show something else (pass 460)
- The diner's phone close-up passed every gate (aimed, unobstructed, not
  clipped, supported) and read as a condiment caddy: a later dressing pass
  had stood two props on top of it. Small props standing ON a small prop
  are "supported" by it. When a close-up reads as the wrong object, list
  what stands within 10 cm of the subject before touching the camera.
- A shared `_props` dresser can feed more than one builder (`grep -ln` the
  module name in `locales/`). Rebuild every GLB it feeds before reading a
  frame, or the frame shows the old parts and the fix looks like it failed.
- Things IN a container (eggs in a carton, yolk in a bowl) need a camera
  that looks down, and the contents must stand proud of a solid container:
  a disc 1 mm under the rim of a solid cylinder is inside it and not drawn.

### 2026-11-26 · a stand-in may already have a picture (pass 459)

- **Before replacing a screen, a sign or a page, grep the roster for its part
  name.** Three laptop screens had hero-art entries placed on `<x>_Display` /
  `<x>_Screen` by name and position; the new prop renamed and moved them
  (NO-STANDIN, OFF-FACE, SUNK at the gate). Keep the part the picture sits on
  and rebuild around it (`make_laptop(..., lid=False)`).
- **A helper that replaces a mis-proportioned box inherits its neighbours.**
  Kai's old base was 0.32 deep; the new 0.22 base left the kept lid 4 cm off
  it (support gate). Match the old footprint where other parts depend on it.
- **Removing a cue orphans its marker.** Two "insert column" cues came off and
  the marker count went to the ceiling: delete the marker with the cue.

### 2026-11-25 · a helper swapped in for a box must move the way the box moved (pass 456)

- **`shifted()` only moves the names it knows.** Twenty slab phones became
  `make_smartphone` calls; inside shifted blocks the box had been moved by
  the block and the helper was not — Kowalski's phone stood 2.4 m off its
  table, the Speak & Spell floated. The aim and support gates caught it the
  same hour. New name-x-y-z props are listed in `_props.plan._OBJ_XY` and
  moved at the module too, so a function-local import is covered.
- **Replacing a part renames its children.** A phone named `Table_Phone`
  became `Table_Phone_Screen…` and the TABLE close-up took the screen for its
  subject (edge-on, 83 degrees). Name a prop for what it is, not what it
  lies on.
- **A helper that defines a local `make_box` cannot also read the global one
  by that name** (UnboundLocalError — the register in pass 453, the milk
  crate here). Take it from `globals()` before the def.
- **Old stand-in children collide.** Several slabs had a `<name>_Screen` box
  beside them; the helper makes a part of that name. Remove the old one in
  the same edit.
- **A box thinner than its chamfer draws black.** 3 mm became degenerate
  under the auto-chamfer; 8 mm is the floor for a visible face.

### 2026-11-25 · the stub only sees what the helpers were told (pass 454)

- **A new shared `_props` module must be added to the stub's real-module
  list** (`locale_geometry_audit.install_stubs`). `cedar_bowls` was not: the
  bakery's four bowls recorded as nothing, with no error — every gate passed
  a table that was, to it, empty. After adding a module, print the part
  names the stub records for the room and look for yours.
- **Never transform parts through bpy after they are built.** The first
  turned crow rotated its meshes with `obj.data.transform`: the stub's bpy
  answers anything, the loop ran over nothing, and the record came back a
  third short (1,532 parts → 1,168) with `err None`. Do it on the helpers'
  ARGUMENTS (centres, box sizes, cylinder axes) — `creatures.quarter_turn`
  — the way `shifted()` does for a shift.
- **A block that shifts a helper shifts it for you**: inside the bakery's
  `_in(SH_TABLE)` `make_crow` is already wrapped; adding the shift by hand
  doubled it, and the pivot of a turn must be given in the room's
  coordinates while the bird is given in the block's.
- **Count the record before and after a builder change** (`boxes_for(room)`
  length): a drop that the change does not explain is a builder the stub
  stopped following.
- **Measure the table before dressing it.** The cabin's table is round
  (r 0.85): a towel placed by the square of its bounding box hung off the
  edge. Check corner distance from the centre, not x and y ranges.

### 2026-11-22 · a gate's word list steers the tools that obey it (pass 450)

- **What happened:** the Kwik Stop's "table by the window" close-up showed
  a chair back and floor. Nobody aimed it there: the aim gate's synonym
  for "window" was `win_`, matched as the substring "win", so WinChair was
  "the window nearest the lens" and `marker_reaim --tight` turned three
  window inserts 28-50 degrees down onto furniture — and the gate, reading
  the same list, passed them. A hand note from October ("it was pitched 56
  degrees down into the tables; the wall is cut now") had already fixed
  this frame once; the tool undid it.
- **Why:** a matcher that is too generous does not only miss faults, it
  MAKES them, because the re-aim and seeding tools trust it. And its
  errors are invisible to it by construction.
- **Rule:** a synonym matches a name PART, never a substring; a stem that
  ends in "_" says so. When a frame is wrong and its gate is green, read
  what the gate thinks the subject is (`best_subject`) before touching the
  marker — the answer here was a chair.
- **Rule:** a gate must read every way a builder says "this part is in
  these views". view_tags knew name tags, groups and one parent-empty
  idiom; a TABLE of groups in two builders was unread, and every gate took
  a tow truck for scenery in all seven Kwik Stop views. When a builder
  invents a way to scope parts, the same pass teaches view_tags to read it.
- **Rule:** a prefix is only a name inside its own set ("Home_" is cars at
  home on Meadowlark and home plate at the ballfield): scope group
  prefixes by set, and ignore the ambiguous ones when the set is unknown.
- **Rule:** `marker_reaim.py <locale> --tight` re-aims EVERY insert in the
  locale past the tight angle, not the one you were thinking of (it changed
  three hand-judged bakery frames; `--help` is not a flag and ran the whole
  corpus). Take the one rotation you wanted from its output and restore the
  file.

### 2026-11-21 · the gates pass a frame for reasons the line does not share (passes 439–446)

- **What happened:** eight playtest batches (about 120 random lines, read by
  render) found a broken frame in most batches, each one clean on every gate:
  the pizza party's `insert plate` aimed dead-on at a DIFFERENT plate pile
  4 m off behind a pizza (the aim gate matched the name); Miller's `insert
  phone` framed his other phone; the video store's `insert counter` framed
  the counter's front panel when the line's subject was the tape ON it; the
  Briar Falls list of brochures played over a frame 76° off their faces
  because the cue named the alcove; vol7 ch8 opened on black from a load
  because its first lines precede its first bg node.
- **The rule:** a cue word is matched by name, and the line means one
  instance, one object, one face. When reading a frame ask what the LINE is
  about, then check the cue names that thing and the marker stands where
  that instance is. New standing gates from the batch: EDGE-ON (readable
  plates, now brochures too), `partition_window_audit`, `scene_open_bg_audit`
  (a scene whose lines precede its bg names a `bg_in`).
- **Also:** read the text for a list before dressing a prop — the rack's
  three titles and the flyer were in the scene all along. A translucent
  pane in front of a picture is COVER to hero_art (37 %); keep clear plastic
  to a lip. And when a frame stays flat after its light is fixed, the
  chapter's GRADE may be the limiter (Jiggles' cabinet under silent_film):
  a light that changes nothing in the render is removed, not kept.
- **And the text box is the director's job:** VnDirector tilts every insert
  so its marker's centre sits 36 % from the top (INSERT_CENTER), clear of
  the reading box. Aim the marker at the subject's centre and choose the
  lens so the subject fits ~58 % of the frame's height (letterbox above,
  box below). Two hand-tilted tries at the brochure rack each lost a row.

### 2026-11-18 · in line and unblocked is not seen (pass 438)

- **What happened:** Elicia's plaster insert stood 5 cm off the wall looking
  along it at a peel strip on the same wall. The aim gate (subject on the
  axis) and the obstruction gate (nothing between lens and subject) both
  passed it: the subject WAS in line and nothing WAS in the way. A face
  turned 86° from the lens shows a sliver. Three more inserts had the same
  fault (photographs from 14 cm over a tabletop, a mural from along its own
  wall, a banner from its own line).
- **The rule:** a flat subject that carries what the line names is judged on
  the ANGLE to its face as well as the line to it. EDGE-ON in
  vantage_obstruction --markers: plate-shaped parts (thinnest half-extent under
  a tenth of the next) of a readable subject seen more than 80° off-normal
  fail, taking the best face among the subject's parts within 0.6 m (text
  strips on a screen lie edge-on while the screen faces the lens).
- **Also:** read the subject's neighbourhood, not only the frame — the peel
  strip sat on a partition's end, and the partition ran through a window
  (now `partition_window_audit.py`: 0 across every set).
  And a "recessed" door built as one solid block in front of the wall hid the
  door it was recessing, through every pass that framed the bar: a recess is
  jambs and a head round a gap.

### 2026-11-17 · a gate's exemption is a class it cannot see (pass 437)
**What happened:** two faults the user saw had passed their gates for
months. doorway_audit read only door LEAVES, so an open doorway (a lintel,
no leaf) with booths or a sideboard across it was invisible; prop_overlap
excused every riverboat part from every other ("one machine"), so the
paddle wheel turned through its own deck. Adding the missing class found
ten blocked doorways in eight sets.
**Rule:** when the user finds a fault a gate passed, find the RULE that
passed it (an exemption, a name filter, a class the gate never reads), not
just the instance; widen the rule to the class and run it over every set
before fixing the one the user saw. Tune a new pass to "really blocks"
(depth and coverage thresholds) by reading its first findings, not by
raising a count until it is quiet.

### 2026-11-17 · a model is placed by its stand-in, and outlives it (pass 436)
**What happened:** the user: "crow still clipping through rail". Every crow
model lay across its perch: the kit's stand-ins run along Z and the models
were left "as built", so the feet missed a 12 cm rail and hung behind it.
Two crow models still loaded where passes had removed their stand-ins, and
one untagged model showed in every view of its set.
**Rule:** a hero model takes its stand-in's axis, facing and view tags; when
a pass removes or retags a stand-in, grep the set's `.tscn` for the HP_ node
over it (hero_prop_standin_audit now fails a model with no stand-in under
it). A part behind an occluder can still show through screen-space passes
that read a mask drawn without occluders.
**And:** read a gate's sudden jump before acting on it: 27 NO-STANDIN in one
set came from a half-written box cache, not from the set.

### 2026-11-17 · a lathe is wound by its profile (pass 435, the bowl rims)
**What happened:** the user: "Chairs visible through rim of bowls." Every
make_lathe face was turned away from the lathe's centre on its axis. An
inner wall's outward side faces the axis, so every rim, ring, catwalk and
cup had its inside turned out and culled: the far rim showed the room behind
it. The winding gate reads only CLOSED meshes; a lathe whose profile repeats
its first point leaves a seam ring unwelded, so the gate never saw one.
**Rule:** orient a surface of revolution by the section's 2D winding (signed
area in r, z; an open profile closes along the axis), never by a centre
point; a centre-point rule is only right for convex solids around that
point. When a gate cannot read a class of mesh, a close-up render looking
INTO the thing (a bowl from above, a ring from the side) is the check.

### 2026-11-17 · a view tag is not part of a thing's name (pass 435)
**What happened:** the aim gate split a part's whole name into words, its
`__<view or group>` tag included. A twin view named for Roy made every part
tagged to it match `shot_closeup_roy`; every part tagged to the group
`cab_crow_t` matched the cue "crow"; and caltech's "hallways" frame passed
for months on an open door tagged `__caltech_hallway_1945` — the frame
looked through that door from 0.27 m off a wall, and the aquariums its line
names were never built.
**Rule:** match cue words against the name BEFORE `__`. When a fix to a
gate turns a frame red, read the frame by render before teaching the gate
a synonym: the gate may have been passing a frame that never showed its
line's subject, and the honest fix is the set.

### 2026-11-17 · a box floor is not the bowl (pass 434, the water towers)
**What happened:** the user: "Tank not connected to leg supports." Both
water towers' legs stopped 0.25-0.4 m under the tank. The gates record a
lathe as its axis-aligned box; the box's floor is the bowl's lowest point,
on the axis, and the leg tops met it — so every support check passed while
the bowl, curving up toward the rim, hung clear of the legs at their radius.
**Rule:** when a part meets a CURVED surface (a lathe bowl, a dome, a raked
roof), compute the meeting height from the profile at the part's own radius
(its outer edge), and carry the part a few centimetres into the shell — a
joint, not a clip. Legs of a tank go to its equator or into its flare; check
by render from below.

### 2026-11-17 · ray-cast the frame before blaming the subject (pass 434)
**What happened:** pass 431 gave up on the crow on Kai's dash ("the cowl
hides her, a black bird in a dark cab does not read") and moved her to the
cowl, against the text. Pass 434 cast rays from the frame's camera to points
on her body in Blender: every ray reached her (window glass, windshield,
crow). The muddle in the frame was a SECOND crow (ch15's porch-rail bird,
untagged, in every view) two metres from a 9° lens, and her own mid-dash
spot, where her head met the raked glass. Back at the dash's rear edge, with
a tan cab behind her, she reads.
**Rule:** when a subject "can't be seen" from its frame, cast rays from the
camera to it and list what each hits before moving the subject or the
camera: the occluder is often something nobody meant to be there. An
untagged creature or object the text moves between chapters is a
contradiction waiting in every view but the one it was built for. Two
gates that judge one frame must judge the SAME subject: the obstruction
gate took the part nearest the lens (twice: once for occlusion, once
inside its half-hidden sampler) while the aim gate took the one nearest
the axis; both now share best_subject's anchor.
**And for the text:** before calling two lines a contradiction, read their
flags. vol6_ch2_dumpster's "Jesse has brought nothing" looked like a stray
draft of the line before it; it is the `when_not_flag` branch for a player
who bought no Powerades. A retired node there would have cut a path.

### 2026-11-17 · a kit's output is read once, in a close-up (pass 432)
**What happened:** make_wall_clock had drawn every clock in the game wrong
since it was written (hands as offset squares, up/down swapped, left/right
swapped on two facings) — only a close-up whose line states the time shows
it, and no gate compared the two. Fixing it, a local `from .geometry import
make_rot_box` inside the kit function escaped the view-tag wrapper (which
patches the module's own names): both views' hands landed untagged, and
ch6's morning clock showed the evening's time over its own.
**Rule:** when a line states what a thing shows (a time, a number, a word),
read the thing in its frame — a kit that draws it is checked once, by
render, at every orientation it supports. In a `_props` module, import the
geometry helpers at module level, never inside a function, or view tags
miss what it makes.
**Where it lives:** _props/decor.make_wall_clock; pass 432 entry.

### 2026-11-17 · the text's spot is not always where the frame can see it (passes 429-431)
**What happened:** ch17's crow is "standing on the dashboard" of Kai's truck,
seen by Finn from the cabin's south window. The kit's cab was one solid prism,
so pass 429 stood her on the cowl. Pass 431 opened the cab (make_car
open_cab: a beltline profile, roof on A pillars, C posts, dash, seat; the
audit records the low body and the roof, not a solid cab box) and moved her
onto the dash — where, from the window 8 m off, the windshield's lower frame
and the cowl hid her, and a black bird in a dark cab at dawn was invisible.
Back on the cowl she read at once, in silhouette against the open cab.
**Rule:** build the place the text names, then check from the frame that
plays it; when the text's exact spot cannot be seen from there, stage the
nearest spot that reads, and record the staging call for Andy (it is not a
canon change). A part the audit records as a box must be recorded as the
shape it really is when something goes inside it (an open cab, a hollow
crate), or every prop inside reads as a clip.
**Where it lives:** _props/vehicles make_car(open_cab); build_cabin_interior
build_crow_on_truck_2026_11; passes 429-431 entries.

### 2026-11-17 · a subject's legs pull a frame to the floor (pass 428)
**What happened:** the aim gate's subject for a table, bench, bed or desk was
the cluster of every part named for it — legs and feet included — so the
re-aim tool had aimed 22 frames between the tabletop and the floor (the
overlook bench's frame looked at its legs). Taking the legs out exposed the
next pull: a table's pendant lamp (`Table_Pendant_*`) lifted its subject onto
another table 9 m away, and the bakery's three table frames had been aimed at
the pendants all along.
**Rule:** a cue's subject is the thing's body: its legs, feet, posts and the
lamp hanging over it are not (SUPPORT_WORDS, EXCLUDE). When the subject rule
changes, re-aim only the frames the gate now fails and put back everything
else marker_reaim --tight touches in those sets.
**Where it lives:** marker_aim_audit SUPPORT_WORDS; shot_marker_audit EXCLUDE.

### 2026-11-17 · a part's name decides what its cue frames (pass 427)
**What happened:** the drugstore's new reception desk was one family of
`Purg_Reception_Counter_*` parts. The counter frame's subject became the
desk's south end panel (nearest the lens), which the cat carrier hides — the
obstruction gate failed it. The desk frame from Faust's side could not see
the work surface at all: the raised ledge hides it, as a real one does.
**Rule:** name the parts by what the text calls them, because the cue's
subject follows the name: the line's "reception desk" is `Desk_*` (body,
surface), "the counter beside her keyboard" / the ledge over the register is
`Counter_*`. Stage a desk frame from the side that works at it (over the
worker's chair) when a ledge or screen faces the customer.
**Where it lives:** build_pharmacy `build_purgatory_2026_11`; pass 427 entry.

### 2026-11-17 · a word in the line is not the thing in the frame (pass 425)
**What happened:** the text pass cued `insert door` on every line naming a
door; thirteen named a door the frame does not show (a garage door heard from
a car's back seat, a front door from the back office, "the clock by the
office door"). Dropping one of those cues left its frame cued by nothing, and
the orphan gate went one over its ceiling. The cue-meaning scan also flagged
a correct new cue: "Don's porch" did not match `dons_porch`.
**Rule:** read a generic-surface cue (door, window, table) for WHICH one the
line means, and which the frame shows — the head noun, its possessor, the
room. When dropping a cue orphans the frame authored for it, delete the frame
(the orphan gate names it). Text matchers fold possessives (`'s` → `s`).
Never name a prop for a cast member (`Finn_Truck`): the aim gate matches a
portrait close-up (`shot_closeup_finn`) to any part whose name holds the name,
and judged Finn's close-up against his truck's wheel. Name it for its place
(`Hemlock_Truck`).
**Where it lives:** the pass 425 roadmap entry; `cue_meaning_scan.has()`.

### 2026-11-17 · tagging a part takes it out of the merge; the re-aim tool knows no views (pass 423)

**What happened.** Hiding the cabin's sill crow from three views meant
tagging it, and a tagged part is not merged at load (StaticMerge): its 23
parts, and the 50 of the two new crows, were drawn again in every lamp's
shadow pass — 10,514 draw calls, over the room's cap. Then
`marker_reaim.py --tight`, run for three misaimed frames, re-aimed six
(every insert over 6°) and aimed the chair-crow frame at the table crow: it
does not read view tags.

**The rule.** A multi-part prop that gets a view tag is joined to one object
(`join_prefix(<its prefix>)`). After `marker_reaim.py`, diff the .tscn and
keep only the re-aims of the frames that failed; aim a view's own frame by
hand (author the position, compute the aim from the part's recorded
centre). And re-import after rebuilding a set you measured from another
build: the renders read Godot's import cache, not the GLB on disk.

### 2026-11-17 · a gate that reads boxes must know which boxes lie (pass 422)

**What happened.** With Harmony's curbs cut and its drives straightened,
`driveway_audit` still reported 20: drives "sunk" up to 71 mm under the walk
and curbs "across" drives on the East CDS collector. Every one was a box:
the walk and drive strips are single quads draped on sloped ground (a box
spans the whole slope), and the collector runs diagonally (a strip's box
covers metres of lawn and road). Judging the whole set away would have hidden
the real ones underneath — there were three (drive ends 15-20 mm under the
walk, an apron past a second road's curb).

**The rule.** Record which parts' boxes are not their shape
(`locale_geometry_audit.box_is_shape`; the cache keeps the list,
`vantage_obstruction_audit.imprecise_for`) and let a box-reading gate skip a
pair it cannot judge, never a whole set. Then check the parts it skipped
some other way: Harmony's cuts were verified from the builder's own curb
pieces (no strip passes any of the 40 mouths).

### 2026-11-16 · a raw-mesh prop module is invisible until the recorder records its meshes (pass 421)

**What happened.** `_props.streets` builds curbs, walks, drives and lawns
with `_finalize_mesh`. Stubbed as an unknown `_props` module, Meadowlark
would have recorded no street edge at all, and every gate would have passed
it. It is now in the recorder's real-module list, and its `_finalize_mesh`
is rebound to a bounding-box recorder (`RAW_MESH_MODULES`); it builds its
strips in pieces of at most 12 m or 18° of curve so those boxes stay tight.

**The rule.** A new `_props` module that draws through `_finalize_mesh` goes
in both lists in `locale_geometry_audit.py` the day it is written. Check by
recording one builder and counting its pieces. And a defect gate should be
proven on the OLD builder (`git show HEAD:… > build_zzold_x.py`, run, delete)
before it is trusted: `driveway_audit` found four mouths the first scan
missed (a drive that stops at the walk overlaps no curb; the curb is PAST
its end).

A curved piece's box is not its shape: Miller's drive follows the walk's
curve exactly, and prop_overlap read four 7 cm clips between their boxes.
`_rec_raw_mesh` marks a piece exact only when every vertex sits on its
box's outline in plan and at its top or base; the rest (curves, skewed
edges, ramps) go into `RAW_IMPRECISE`, which prop_overlap treats like its
other raw meshes (not judged by box). Straight curbs and walks stay checked.

### 2026-11-15 · inside shifted(), a number is in the OLD plan (pass 407)

**What happened.** The bakery's bowl shelf ran 0.28 m across the back
door's opening at 1.7 m from pass 69 on. Nothing saw it while the leaf
stood open outside; pass 406's shut leaf brought the door's clearance
check indoors and it reported `BowlShelf`. The first fix moved the shelf
"north of the door" in the new 9 x 7.6 room's numbers. But the function
runs inside `_in(SH_W)`: `ROOM_D` there is the old plan's 5.0 and the block
is moved by (-1.5, +1.2). The shelf landed in the doorway again. The same
check showed its bowls hanging 25 cm off a 10 cm board; no gate had read
the shelf as their surface.

**The rule.** Before moving a part, find the `with _in(...)` / `shifted()`
block its function is called from, and work in that plan. Then read where
it really landed from the recorder (`P.record_builder(...)`), never from
the source line. A wall fixture is placed between the openings on its
wall (window casing, door jambs), with the gap measured in the plan the
part is built in.

### 2026-11-16 · a picture is its head noun, not where it hangs (pass 416)

**What happened.** The director's NOTICE cuts to a picture when a line
names it, and HeroArt took a picture's words from its whole name. "The
west drape at Sam's window" answered to "window", so "Sam Miller turns
away from the window" cut to a drape. Every picture in Cosmic Comics
answered to "comic", because the locale's own name is in each slug. In
the same sweep, an authored `door` frame was built from "my sis is out the
door" (the car's door) and shot the house's screen door.

**The rule.** A name's object is its head: the words before "at / on / in
/ by / over …" or a comma, and the slug after the locale prefix. When a
word in a line belongs to a different object in that same line ("out the
door" of the car that "pulls in"), it is not a cue for the set's door.
Read the whole line before authoring a frame from one of its words.

### 2026-11-16 · a frame whose subject has a view needs the view in its name (passes 412, 414)

**What happened.** Pass 412 tagged Hans's bread to its two views, and
pass 414 tagged Lena's phone to its two. Each time, the obstruction gate
flagged the plain frame (`shot_insert_bread`, `shot_insert_phone`): "fills
78% at 0.8 m". A plain frame is judged in the set's base view, where the
subject was now stripped, so the gate saw only the table top.

**The rule.** When a frame's subject moves to a view or group, rename the
frame for each view that cues it (`shot_insert_phone__lena_apartment_
letter`, `…__lena_apartment_night_ch8`) and drop the plain one. The
director then finds it by view, and the gates judge it with its subject
in place.

### 2026-11-16 · a node inserted mid-chapter moves every target after it (pass 411)

**What happened.** To make Per's box appear when he sets it down, a bg
node went into ch10_cabin before n99. The chapter's verb-coin choice
("Per's box") and its two jumps aim at nodes by index. They kept their
old numbers, so the first option pointed at the choice itself, an
endless loop. vn_target_audit caught it.

**The rule.** Insert nodes only with `godot/tools/scene_insert_node.py`:
it moves every `goto` / `pass` / `fail` at or past the insert, keeps the
file's layout, refuses voiced chapters and lists the trip beats to move.
Then run vn_target_audit and vn_story_audit before anything else.

### 2026-11-16 · every synonym is a subject the aim gate will accept (pass 409)

**What happened.** The cabin's two charred-wood frames showed a glowing
red square: the stove's `Stove_EmberGlow`. `charred_wood`'s synonyms
include "ember". The aim gate splits CamelCase, found "ember" in the
stove, and called the frame aimed. The three pieces on the table were
2.6 m away.

**The rule.** When you add a synonym, find every part in the sets that
carries the word as a name part (grep the builders), and add an `EXCLUDE`
entry for each one that is not the subject (`charred_wood: stove, glow,
cigarette, wear`). When a frame passes and the render shows something
else, look first at which word the gate matched.

### 2026-11-15 · a cue word can name a part of another thing (pass 407)

**What happened.** ch16's "[shot:insert ring]" sat on the line "The bell
rang when he unlocked it". The set had a `shot_insert_ring` frame, aimed
at the clothes rounder's `Rounder_Ring`. The aim, obstruction and
blind-cue gates all passed: the frame saw a ring. The render showed a
steel hoop over a rack of decks.

**The rule.** A gate can confirm that a frame sees its subject word. It
cannot confirm that the word means that thing in that line. Read the
cue's own sentence for its verb and object ("rang" → the bell). When the
word is a verb or a sound, cue the thing that makes it.

### 2026-11-15 · a part never carries a character's name, not even in its tag (pass 404)

**What happened.** Marina's grandfather's bowl was built as `Bowl_Marina`,
then `Bowl_Lindholm`, tagged to the group `cab_marina`. Each time the aim
gate sent `shot_closeup_marina` — her FACE frame — to the bowl, 133° off
axis: close-up subjects are matched by name, a person's frame reads her
surname as a synonym, and the matcher splits the `__group` suffix too.

**The rule.** Name a thing for what it is or where it sits (`Bowl_Third`,
`Box_Olaus` for a bowl's maker, `cab_third` for a group), never for a
character the set has a face frame for — part name, family name or tag.

### 2026-11-15 · a new shared prop module is invisible until the recorder runs it (pass 400)

**What happened.** Pass 400 moved Finn's hexagon into a shared helper,
`_props/charred_wood.py`, so five rooms build it one way. The obstruction
gate at once called both hexagon close-ups "the cloth fills the frame": the
recorder STUBS every `_props` module except the ones on
locale_geometry_audit's real-module list (detail, creatures, figures,
furniture …), and a stubbed `make_hexagon` records nothing — no subject for
the close-up, no part for the overlap, sunk, buried or overhang gates.

**The rule.** A new `_props` module that builds geometry goes on the
real-module list in `install_stubs()` in the same commit. Check it the way
pass 400 did: record the builder and print the helper's parts (a shared
helper that records zero parts is stubbed). Once it ran for real, the
overhang gate found Lena's hexagon hanging off her table's north edge — as
it had for weeks under the old hand-built version.

### 2026-11-15 · a height function only knows what is built before it is called (passes 393 - 394)

- **What happened:** Harmony Creek's people were placed at `mesh_z()`,
  the terrain, and stood inside their shop floors. `stand_z()` (terrain
  or the slab over it) fixed the shop staff — and missed a clerk,
  because her minimart is built AFTER `build_ambient_npcs()`; the
  registry was empty there when she was placed. And the audit recorder
  replaced the helper that registers slabs, so every gate measured the
  cast at ground level until it learned to keep that side effect.
- **Rules:** (1) things that stand ON the world are placed after the
  world (people, cars and dressing go last in `main()`); (2) when a
  builder helper has a side effect other code reads, the recorder that
  replaces the helper must keep it (`_keep_slabs`); (3) "touches the
  floor" is not "stands on the floor" — feet in a floor needed their own
  question (`figure_floor_audit`), like flats (`buried_flat`) and thick
  things (`sunk_thing`) before them.

### 2026-11-15 · a part's view can come from its PARENT (pass 390)

- **What happened:** buried_flat_audit held ten plank seams of the
  pharmacy's Purgatory dock "inside" the parking lot. The dock exists
  only in `drugstore_purgatory`, and that view strips the lot — but the
  dock's parts carry no `__view` tag: the builder hangs every `Purg_*`
  object under ONE empty named `Purgatory__drugstore_purgatory`, and
  Background3D hides the empty (and its children) elsewhere.
- **Fix:** `view_tags._parented()` reads builders for
  `objects.new("<Name>__<views>", None)` followed by a
  `name.startswith("<Prefix>")` loop; `owners()` gives an untagged part
  with that prefix the empty's views. Every gate that asks "is this part
  there?" now agrees with the engine for parented groups.
- **Rule:** a finding on a part that "can't be there" in some view is a
  view-tag question before it is a geometry one.

### 2026-11-15 · the thick half: a thing standing IN the top it stands on (passes 388 - 389)

- **What happened:** the Kwik Stop's hot case stood 7 cm inside its
  counter (centred at 1.30 when the top's surface is 1.07); a phone lay
  through its wall. Asked of every set, 42 loose things in 20 sets stood
  1.5 - 6 cm into the table, counter or desk under them. Every gate passed
  them: they touch their host (held), and prop_overlap asks named
  dressing strictly inside.
- **The reading (`sunk_thing_audit`):** both shapes exact (TRUE_BOXES /
  Z_CYLS); the host a raised FURNITURE surface (name says top, counter,
  desk, table, bench, shelf…; its top ≥ 0.30 m; at most 10 cm thick); the
  thing loose (3 cm - 0.8 m tall, not a leg, post, panel, rail, clamp,
  lip, sink or hob); SUNK when its underside is > 1.5 cm below the host's
  top and its top is above it.
- **Why furniture only:** the unscoped first try found 937, nearly all
  construction joints — walls and columns built into floor slabs, chair
  backs into seats, rods into racks — which are right. A positive list of
  host names is narrower than a list of exemptions, and says what it asks.
- **Rule (again, after 386):** a surface constant is a centre until the
  builder says otherwise. Name it for what it is (`DSURF`, `cnt_surf`) at
  the top of the block and put things ON it.

### 2026-11-15 · a gate you nudged green has not looked at the frame (pass 387)

- **What happened:** pass 386 lifted Nate's amps 2.4 cm onto the carpet;
  `vantage_obstruction` then said the second amp stood between the lens
  and the set order's tape. I lifted the sheet with its amp (right, it is
  taped to it), three of the gate's five rays cleared the amp in front,
  and the gate went green. The render showed the lower half of the sheet
  behind that amp. It had been so before the pass too.
- **Why:** the gate asked five rays at the subject cluster's CENTRE,
  6 cm apart. A subject 28 cm tall whose top clears an obstacle passes.
- **The reading:** `HALF HIDDEN` (inserts): each part of the subject
  cluster is sampled across its own face (centre and four points 70% of
  the way to its edges, on its two longest axes); 40% of the points
  blocked by something that is not the subject, its mount or a thing
  standing on it fails.
- **Rule:** when a gate fails and a small move makes it pass, render the
  frame before believing it. A pass bought with a nudge is the case the
  gate's sample was too coarse to see.

### 2026-11-15 · a thing inside a slab passes every contact gate; ask where its TOP is (pass 386)
- Buried is the quietest fault there is: the part touches its host
  (held), clips nothing it is not part of, and prop_overlap's `buried`
  lets off anything sharing a face with its host — which a thing set on
  the slab's underside does. 314 of them. Ask the plain question: is its
  top above the top of what it lies on?
- Read exact planes only. A recorded box is an AABB: a blanket, a blob,
  a sloped road and a ring all "contain" what lies on them. The recorder
  knows which parts are plain boxes (`TRUE_BOXES`) and upright cylinders
  (`Z_CYLS`); judge only pairs of those. The first scan, without that,
  said 1,487.
- A hit is sometimes the HOST's fault: a "rail" or a "rim" modelled as a
  solid disc lids everything inside it. Lifting the chips onto the lid
  would have passed the gate and kept the leather table.
- When a lift breaks a neighbour (the pot roast onto the napkin holder,
  the grail off the landline's chain), that neighbour was wrong too.
  Run overlap and support on every set a lift touches.

### 2026-11-15 · "held" is not "on": touching a surface and resting on it are different questions (pass 384)
- `support_audit` asks whether a thing is connected to the room. A
  napkin dispenser with a third of its base on a table and two thirds in
  the air is connected. `overhang_audit` asks the other question: is its
  centre over what it rests on?
- When the user names one thing, run the question over every set before
  fixing the one: six booths had it, and five other props in five other
  sets (among them a hero prop under a glass dome, floating off its
  counter since it was built).
- A layout written as offsets from a centre knows nothing of the edge.
  Measure small things from the EDGE of what they stand on
  (`end = half - 0.03`), and from its SURFACE — a `*_TOP_Z` constant is
  as often the slab's centre as its top.
- Prove a new gate on the fault that prompted it: put the old file back,
  run the gate (13 hits), restore.

### 2026-11-14 · a suite nobody can time grows until nobody runs it (pass 381)
- The suite's log had no clock. One gate went from a few minutes to
  forty as the crowd passes multiplied its boxes, and the only sign was
  "the suite takes two hours now". `run_all_audits.sh` stamps every
  header with `t+${SECONDS}s`; read the gaps after any pass that adds
  geometry in bulk.
- In a per-ray, per-box loop, nothing but arithmetic: name tests
  (`IGNORE.search`, `PASSABLE.search`) belong in a list built once per
  box list (`_solid`), keyed by the list's identity and length.
- Prove a speed-up changes nothing: run the old file and the new one
  with `--all` on several sets and `cmp` the output.

### 2026-11-14 · a face gate reads per shell, and a baseline is a list to read, not a number to hold (pass 379)
- `winding_audit` asked for the WHOLE mesh to be closed and its total
  volume negative. Three blind spots, each large: a shell with only some
  faces inward (2,804 parts — the total volume stays positive), a cone
  (the collapsed tip's degenerate triangles read as open edges, so the
  mesh was skipped), and an inward shell joined to a bigger outward one.
  It now welds positions, splits each primitive into shells, drops
  collapsed triangles, and reports two counts: wound inward, and "some
  faces inward" (an edge both of whose triangles run it the same way).
- Both counts are 0 everywhere and the baseline is empty. Keep it empty:
  a new one means a builder exporting without
  `turn_closed_meshes_outward()`, or a GLB that was not rebuilt.
- The gate reads GLBs, so its answer is as old as the last rebuild. After
  a helper change, rebuild every set before believing a zero.
- A stand-in that answers anything hides code that asks. Under the dry
  run's permissive `bpy`, `o.type != 'MESH'` was always true and
  `o.get("inward")` always truthy: a step written against real objects
  silently did nothing there. When a step reads objects, give the
  stand-in real answers (`type`, `get`, `vertices`, `as_pointer`) and
  check a count from it (`STATS["turned_meshes"]`).

### 2026-11-14 · anything built straight on bpy is invisible until the stubs record it (pass 376)
- The recorders stand in for `_props` helpers. A module that makes meshes
  with `bpy.data.meshes.new` itself (human_sculpt) leaves nothing in
  BOXES: thirty-odd people in three sets had never been in any gate's
  list. `install_stubs` gives such a module a recorder of its own (a
  person as legs, torso, head). When a builder imports a helper from
  outside `_props`, check that something records what it makes.
- The first run of a gate over newly recorded parts is a find list, not a
  regression: eight figures had stood inside walls and a deck since they
  were placed. Read each; they are real.
- A face frame's subject is near the lens. A cue's name can match a part
  across a 900 m set; closeups look within 30 m.

### 2026-11-14 · a gate that passes on what it did not build has told you nothing (pass 375)
- A new `_props` module that a builder CALLS INTO (a context manager, a
  class, anything that is not a `make_*` recorder) must be on
  `locale_geometry_audit.install_stubs`'s real-module list. Stubbed, it
  raises inside the builder; the recorder keeps what was made before the
  line and reports the set `partial` — and overlap, support and the frame
  gates then pass on that part. The Foxhole "passed" with none of its
  hundred figures.
- So after adding parts, read the gate's own count: `clean (1233
  objects)` for a room that had just gained 1,300 parts was the tell. A
  `partial:` line in any gate's output is the first thing to fix, before
  reading any other result.
- One tube is one box to the gates: a mic cord from the capsule to the
  back of the stage boxed in the singer's place. A cable that changes
  direction is two parts (the drop, the run).

### 2026-11-14 · "is this part there?" has one answer: view_tags (pass 374)
- A part is in the views its name tags (`__<view>`), or a VIEW GROUP's
  (`__st_gvab`, `Background3D.VIEW_GROUPS`), and leaves a view that strips
  its prefix. Six audits each had their own half of that rule; all ask
  `tools/audit/view_tags.py` now (`owners`, `in_view`, `never_together`).
  A new gate that reads part names calls it, never `split("__")`.
- A group tag that is not in the engine's table is not a tag: the part
  would be in EVERY view. The builder that uses groups asserts each one
  against Background3D.gd at build time.
- Two more classes found by asking the question per view: parts that no
  view shows together are not clips; a picture whose stand-in a view
  strips hangs on nothing there unless the row's `not_presets` names the
  view (STRIPPED) — the farmhouse's night ridges were laid in its day
  view.
- A helper that looks a part up BY NAME (vehicles._audit_body) must allow
  for the tag on the end.

### 2026-11-14 · "on the wall" is a number: a stand-in sunk in its host takes its picture with it (pass 373)
- The Starfish Nebula was built at `wall_centre - 0.105` on a wall whose
  face is at `- 0.12`: 1.5 cm inside the brick. Nothing reported it for
  ten weeks — `buried()` reads only parts NAMED like a detail (poster,
  sign, print ...), the placement audit compared the picture with a
  stand-in that was sunk the same way, and COVERED starts 1 cm out.
- The check that found it asks the renderer's question: does the quad's
  own plane lie inside a solid that covers it (SUNK). Five sets had one.
  When a class turns up by reading a frame, scan every set for it before
  fixing the one.
- A part's NAME decides whether the camera gates can see it: IGNORE skips
  `ground` and `band` as terrain. A mural made of `Nebula_Ground` and
  `Nebula_Band_*` was invisible to them, so a frame of the mural was
  judged as a frame of bare wall — and passed or failed on the median
  distance of five rays. Name a painted plane for what it is (Field,
  Sweep, Tone), never for a word the gates read as land.
- A gate that reads names must read them PER VIEW: a part tagged
  `__<view>` is not in the other views. marker_aim matched a mug in the
  alley's crowd views as the subject of the office's `closeup petra`.
- AABBs lie about turned things: a figure's arm "pokes through" its waist
  at 45 degrees. Thirty-six figures each turned to the face found it.

### 2026-11-14 · a helper that knows its shape should tell the audits (pass 372)

- **What happened.** `make_prism` is recorded as its bounding box. For a
  wall or a kerb that is the shape; for a car's side profile it is a brick
  as tall as the roof over the hood and the bed. Twice the brick decided
  what could be in a set: a phone could not lie on a hood (pass 364,
  deleted), an envelope could not be framed in a pickup's bed (pass 372).
- **The rule.** When a kit helper builds a shape whose box is mostly air,
  the HELPER records the honest boxes under the stubs (it knows its own
  profile): `vehicles._audit_body` replaces the prism's entry with a low
  box and a greenhouse box, as `_placed()` in the farmhouse builder already
  rewrites recorded boxes. Do not teach each audit about cars.
- **Check the whole repo after changing what a helper records.** The first
  version ended the low box 5 cm short of the nose and started the
  greenhouse after the rear glass: every bumper, grille, headlight and
  rear window on a Y-aligned car "floated" (52 across two sets). support
  and prop_overlap over all builders, before the suite.

### 2026-11-14 · a floor on the HOST hid a whole class: sheets inside thin slabs (pass 371)

- **What happened.** The Foxhole flyer "taped to the amp's grille" was a
  4 mm box at y 5.835 inside a grille spanning 5.83..5.85. Every gate was
  green for a month: `buried` took only hosts 8 cm thick or more; the
  overlap pass skips parts under its depth floor; marker_aim found the
  subject on axis; vantage_obstruction found nothing in FRONT of it (it
  was inside the thing in front). The insert that cut to it showed an
  amp.
- **The rule.** When a check has a size floor, ask what lives under the
  floor. Paper, labels, signs and decals are the thinnest parts in a set
  and the ones the text points at. A thin part is placed by its FACE:
  host face ± (its own half thickness + 1 mm), computed from the host's
  box, never typed as a bare coordinate.
- **Verify a widened gate both ways.** Feed it the old boxes (it must
  fire) and the fixed ones (it must not) before trusting a zero.

### 2026-11-11 · part names are read by FOUR tools: say what the part is, and nothing else (passes 331 - 338)

- **What happened, four times in a week.** A closet's leaves named `*_Door_*`
  were "blocked doorways" (doorway_audit); renamed `*_Leaf_*` they were
  "free-standing wall slabs" (placement_audit). A uniform hanging on a door
  "blocked" it until it carried the door's own prefix. Sticks renamed off
  their box's prefix for the shot tool then "clipped" the box
  (prop_overlap_audit). A bike named `MayaBike_*` took the `closeup maya`
  cue and `marker_reaim.py` turned her closeup onto its handlebars.
- **Rules.**
  1. A thing that belongs to a host takes the host's PREFIX
     (`Bath_Door_Uniform_*`, `StickBox_Stick_*`): the overlap and doorway
     audits read a shared prefix as one assembly.
  2. A furniture door is `*_Wardrobe_Door_*` / `*_Cabinet_Door_*`: "door"
     keeps it out of the slab hunt, the furniture word out of the doorway hunt.
  3. No character's name in a prop's name. `marker_reaim.py` without
     `--tight` re-aims CLOSEUPS too: run it with `--tight`, or on a set
     whose prop names you have read, and diff the .tscn afterwards.
  4. A cue word matches at a word boundary (`_Stick_`, not `StickBox`):
     name the part the line names.

### 2026-11-10 · one audit's "passable" is not another's "nothing" (wide_frame_audit, pass 330)

- **What happened.** A new wide in the Henderson kitchen was HELD on
  ultrawide: "void 2 % → 8 %". The rays that "met nothing" landed in the
  middle of Magnolia Street, through the front window.
- **Cause.** `wide_frame_audit` borrowed `vantage_obstruction_audit`'s
  PASSABLE list to skip glass. That list also names streets and roads —
  right for "does anything stand in the lens's way", wrong for "did the
  ray run off the set". Every view with a street beyond a window was
  counting the street as void.
- **Rules.**
  1. A name list borrowed from another audit is re-read against THIS
     audit's question before it is trusted. Here: a flat slab of 16 m² or
     more is ground whatever it is called.
  2. Before changing a set to satisfy a gate, dump the offending rays and
     see where they land (`W.hit` per ray, print the ground point). The
     first fix here was a far-ground slab that changed nothing, because
     the miss was never past the far lawn.
  3. Loosening a ray test changes what the whole list would clear (185 →
     202 views pass): the gate re-reads only the views already listed, and
     nothing is added to `wide_views.json` without a look at it wide.

### 2026-11-09 · a suite that stops at its first failure hides every gate after it (pass 314)

- **What happened:** three art entries lost all their surfaces in pass 307,
  and `meshy_pipeline.load_roster` (the Hero Studio's loader) exits on that.
  The gate that runs the loader, `prop_budget_audit`, sits near the END of
  `run_all_audits.sh` — and four runs in a row stopped earlier (winding,
  support, locale ambient), each fixed and only THAT gate re-run before a
  push. The broken roster went out behind them.
- **Rule:** every gate defers its failure to the end (`DEFERRED`); only the
  Drive gates stop the run. After fixing a failure, re-run the suite — or at
  least every gate after the one that failed — before pushing. A `grep` that
  prints a failing gate's lines gets `|| true` (under `set -e` a grep with no
  match exits the script before the failure is recorded).
- **Gate:** the suite's last line names every failed gate.

### 2026-11-09 · a depth floor is blind to THIN parts: ask the shape question instead (pass 309)

- **The blind spot.** prop_overlap_audit skips any clip under 4 cm deep
  (10 cm for anything named shelf), because touching parts read as clips.
  But a thin part's whole thickness is under that floor: a book through a
  2 cm board, a sign letter inside a parapet, a poster inside a wall, a
  clock's hands inside the wall all "overlap" by 1–3 cm. 53 signs stood in
  roofs, 158 details were wholly buried, 23 contents pierced their boards —
  none was ever reported. The user saw them ("the books are poking
  through", "sign text cutting through roof", "placeholders obstructing").
- **The rule.** For thin parts ask the SHAPE question, not the depth one:
  PIERCE — does it come out of BOTH faces of the board inside its outline?
  BURIED — is it inside the host by more than 2 mm on every side?
  sign_roof_audit — does a roof part span the sign's whole thickness over
  15 % of its face? A part mounted into its backer (its back in it, its face
  proud) passes all three.
- **Read between true boxes.** A cylinder's, sphere's or sloped quad's
  recorded box is only its bounds (a label on a round jar, dashes on a
  draped road quad, a sign under a sloped awning all read as buried).
  `locale_geometry_audit.TRUE_BOXES` names the plain make_box parts; the
  BURIED check reads only those.
- **Copied builders copy bugs.** The Gas&Go's brand panel sat inside its
  wall exactly like the Kwik Stop's, and two builders still read a wall
  thickness that had since changed (the chapel's lancets, the saloon's
  windows): when a wall is thickened, grep for things placed "on its face".

### 2026-11-05 · the establishing scan (pass 293): a second wide stands where a tree or a canopy is not

- **What happened:** every preset wide and `shot_establish` marker of
  vols 5–7 rendered and read. Three second wides were wrong the same way:
  a lens 1.2–1.6 m from a trunk, a crown or a flowering shrub, which the
  obstruction gate passes (a tree is "distinct geometry", and a canopy's
  underside 1.3 m overhead is above the frame's median-depth ray) while
  it fills a third of the picture as a black or red slab.
- **Rule:** an establishing lens keeps 3 m from any tree part (trunk,
  crown, canopy) and any shrub taller than the lens, and the first thing
  to check in a re-place is what stands between 0 and 2 m of the new
  spot above eye height — `near()` with `c[1] > 2.2`.
- **Also:** the survey's preset renders carry no chapter mood, so a day
  preset of a dusk-lit scene reads as its dusk (the cabin porch): judge
  the frame's geometry there, not its light. A locale whose GLB is not
  built in the container renders nothing and the loader says "preset did
  not load" — build it with the headless Blender (the cathedral was the
  one). And markers a sibling preset inherits from the shared .tscn
  (the NexCorp restroom's `establish_b` is the pumps) are harmless only
  while no such cue plays under it: check the chapter before fixing.

### 2026-11-04 · the closeup scan (pass 292): sculpted figures are invisible to the gates; a speaker's stand-in doubles the portrait

- **What happened:** the closeup frames of vols 5–7 rendered under their
  presets. Three generic pairs were wrong in ways no gate saw: Bianca's
  kitchen's pair sat a metre under the table pendant (its shade filled the
  top third of both frames); the accretion basement's pair stood at ground
  level, 2.8 m above the basement floor, one looking at the void past the
  set; the county line station's pair looked away from the station down
  the empty highway. Each frame was CLEAR and UNOBSTRUCTED by the audits'
  measure — the obstruction gate reads fill fraction and median depth, not
  whether the thing in the frame is the room.
- **Rule:** a generic closeup pair is checked by eye like an insert, under
  its preset: eye height for the room's posture (1.15 m seated at a table,
  1.45–1.6 m standing), on the preset's floor (not the scene's ground
  plane), looking INTO the room's furniture.
- **Also:** `human_sculpt` figures (graustark's 53) are meshes, not boxes
  — `geometry_godot` and every box-based gate never see them, so a frame
  can carry a stand-in that no audit reports. Check a frustum against the
  builder's spawn table (NPC_SPAWNS, the named figures) when a frame shows
  one. And when a speaking character's figure comes out of a set, its cue
  word falls to the next part that carries it: `frog` found the Frog Knows
  Best shop 437 m away the moment the Frog King's parts were gone. Add the
  EXCLUDE entry in the same commit.

### 2026-11-04 · the insert survey (pass 291): what a render of every cue teaches that the gates cannot

- **Method:** every `[shot:insert X]` of vols 5–7 rendered under the view
  its line plays in (782 frames, contact sheets of 20 at a third scale),
  every sheet read by eye, every suspect probed: the marker's transform,
  the cue's matching parts nearest the lens, the chosen subject, and the
  LINE the cue sits on. The aim and obstruction gates were green on
  nearly all of them. What they cannot see:
  - **The subject is a person.** "Hans was in the apron", "Doyle holds up
    the badge", "a hand flat over Roy's bowl", "Maya in the passenger
    seat": the cue finds the apron, the badge, a chair leg, a seatbelt
    buckle. Some seventy such cues came out with their markers. The rule
    stands: a cue on a person's body, hands or clothes is removed, not
    framed. The same for journeys ("the five-minute drive"), figures of
    speech ("nothing on paper", "the small window between the heat and
    the dark") and objects in another set (the strip-mall unit cued in
    the garage, Lena's door cued on the street).
  - **The nearest part is the wrong part.** The entrance leaves had no
    "Door" in their names, so the restroom door was the door; the sink's
    rug ring was the sink; the paper-towel roll was the paper; a lot
    stripe was the substation; the fill panel beside a door was the
    door. Fix the NAMES (`Entrance_Door_Leaf_*`, `DR_Doorside_Fill_E`) or
    the EXCLUDE / SYNONYMS tables in `shot_marker_audit.py`, then re-run
    the full suite: a new exclusion moves OTHER markers' anchors (the
    door-bell rule moved two door inserts 8–11° off and stopped the
    suite at a hard gate).
  - **Dark is not an aim fault.** A frame 50 cm from an unlit car door at
    night is black whatever the lamp does. See the lighting playbook's
    2026-11-04 lesson.
  - **The survey renders the preset, not the chapter's mood.** A night
    chapter on a day preset (the strip mall under `[mood:night]`) renders
    in daylight here; judge the geometry, not the light, on those.
- **The scratch helpers' body regex swallowed the NEXT node's comment
  lines** on every re-place and delete (`(.*?)(?=\n\[)` runs past a
  blank line and the following `;` comments). 21 scenes were repaired
  from git. A marker body ends at the first blank line, `;` line or
  `[node`: `(.*?)(?=\n\n|\n;|\n\[|\Z)`. Check `git diff` for removed `;`
  lines after any scripted marker edit.
- **A lens placed by hand lands inside things.** Three of this pass's
  re-placements sat inside a wall, a shelf of books and a car's body box;
  the obstruction gate caught each ("camera INSIDE"). Run it before the
  render, not after.

### 2026-11-04 · a builder helper built on `_gen_prism` must survive the audits' stubs (pass 287)

- **What happened:** the skate pool's sloped wall-base curves use a local
  `make_sheared_prism` built on `_gen_prism` + `_fix_winding` +
  `_finalize_mesh`. Under `install_stubs()` `_gen_prism` is a stand-in that
  does not return `(verts, faces)`; the helper raised inside `main()`, the
  recorder fell back to running each `build_*` on its own, and everything
  in `build_features()` after the pool (the rails, the stairs) was never
  recorded. marker_aim then reported the stair rail's two inserts as aimed
  at nothing — and only once the builder changed, so the full suite was
  clean the day before.
- **Rule:** a builder-local mesh helper that composes the private geometry
  helpers catches `(TypeError, ValueError)` from them and falls back to the
  nearest public helper (`make_prism`, `make_box`) so the recorder still
  gets a box. Check with `P.A.install_stubs(); P.record_builder(path)` —
  `err` must be None and the count must match the plain run's.
- **Also:** `HandRail` is one name part to the cue matcher's CamelCase
  split only when the camel case is clean; `Hand_Rail` is what a cue
  `hand_rail` finds. Name multi-word parts with underscores.

### 2026-11-03 · two families that never share a view: EXCLUSIVE, checked against the strip list (pass 285)

**Context:** vol1 ch11's all-night drugstore turns the pharmacy's parking lot into water, in a new view (`drugstore_purgatory`). It needed a fuel dock, a torch and Judgement Day afloat exactly where the lot, its stall lines and its parked cars sit. The view strips the lot and the waterfront is tagged to that view alone, so the two never render together. But prop_overlap_audit reads every box in the builder at once: it reported the dock lamp inside a parked car and the car on the asphalt.

**Rule:** for families of one set that never share a view, add an entry to `prop_overlap_audit.EXCLUSIVE`: `{builder: [(prefix_a, prefix_b, view)]}`. Pairs across them are not clips.
- An entry is honoured only when Background3D's `view` really strips `prefix_b` (`_strips()` reads the preset's strip list). A stale or wrong entry silently stops excusing anything.
- Don't use it for anything a view shows together.
- Don't reach for it before trying to place the new family clear of the old one.

### 2026-10-30 · a builder that builds half its set, and every gate passes it (pass 240)

**Context:** the vol 1 Club Sharp arcade view rendered BLACK four times,
through lights, ambient and framing. It was not the lighting.
`build_atrium_and_arcade(); build_bowling(); build_outside()` sat on the
`print(...)` line of `join_stock()`'s `except` branch, so they ran only
when the join FAILED. From the set's first commit, the club shipped with
no arcade, no lanes, no rail and no ground. The text names "a gigantic
arcade downstairs ... and a bowling alley".
- **Every gate passes what was never built.** The audits record the same
  `main()`, so nothing missing can float, clip or misplace.
  `preset_vantage` saw the club's walls and called the arcade view "not
  blind".
- **When a view renders empty, check the GLB before the light.** List its
  node names from the glTF JSON (a 10-line read of the GLB header) and look
  for the parts the view is meant to show.
- **The scan:** run each builder for `def build_*` that its own file never
  calls. On 2026-10-30 it found only Club Sharp's losses. The others
  (foxhole dressing room's green-room furniture, centro's old round table
  and dock infill) were retired on purpose, and their docstrings say so. A
  retired builder says so in its docstring, or it goes.

### 2026-10-30 · the same bug, one gate lower: music_coverage; and a poisoned box cache

**Context:** pass 238 fixed the suite stopping at `vn_story`. Pass 239 ran it
again and it stopped at `music_coverage`, ten gates later. That gate fails on
the user's music catalog, so it fails in every container run and on the Deck
until every chapter has a track. Below it, support_audit had ~1,650 floating
parts across twenty vols 1–4 sets that no run had reported.
- **A gate whose failure only the user can clear DEFERS** (run_all_audits.sh):
  music_coverage, audio_reference and page_length add to `$DEFERRED` and the
  suite exits 1 at the END. A geometry gate may still exit on the spot.
- **Read the gate headers after every full run.** Compare them with
  `grep -c '^echo "──' run_all_audits.sh`. A short list means it stopped.
- **The box cache is shared state.** `VO.boxes_for` writes whatever it
  recorded to `.box_cache`. Called without `install_stubs()`, the recorder
  sees no `_props` part, and every later audit read that thin record. A
  scratch probe (`near.py`) did it. `boxes_for` now installs the stubs
  itself (`locale_geometry_audit.STUBS_ON`). If counts jump after a probe,
  delete `.box_cache/<locale>.*`.

### 2026-10-30 · a non-gate step that exits stops every gate after it — for a month

**Context:** pass 238 ran the full suite and found 727 prop-overlap clips
(baseline: zero everywhere since 2026-09-24), 8 blocked doorways, a
blender_dryrun failure and an obstructed preset — none of them reported.
`run_all_audits.sh` ran `vn_story_audit.py` early with `|| { ...; exit 1; }`,
and the story audit fails on MISSING ASSET files: the .mp3 bgm are
git-ignored, so a fresh checkout never has them. Every run in the container
exited there, and the doorway, dry-run, overlap, obstruction, furniture,
expression, space-map … gates below it never ran.
- **A missing asset is reported, not a stop** (run_all_audits.sh, 2026-10-30):
  "file missing" lines are counted, the ones git does NOT ignore are listed
  (`MISSING assets/cg/...` — pictures for the user to make), and every other
  story PROBLEM still fails the suite.
- **When a suite prints fewer gate headers than it has, it stopped early.**
  Read the last `── name ──` line, not just the exit code.
- **The clip debt is per locale in the roadmap (pass 238);** never raise
  overlap_baseline.json to make the gate pass — fix the clips.

### 2026-10-28 · "sees its subject" is not "frames its subject" (passes 205–206)

**Context:** marker_aim_audit's 38° cone passed 223 inserts whose object
sat at the edge of a 35° lens, or under the reading box. On top of that,
every insert kept the portraits standing over the object.

**Rule:** an insert marker aims at its object within 6°. Write it with
text_focus_pass's search, or fix it with `marker_reaim.py --tight`. The
director does the rest at play time:
- it lifts the aim point to 36 % from the top (`INSERT_CENTER`);
- it fades the portraits while the insert holds on narration.

A tight re-aim must never touch closeups. A face frame named for a person
whose name also tags geometry ("Lena_Phone_Screen") would be turned toward
the prop.

### 2026-10-27 · an insert lens must stand in the reader's room (pass 203)

**Context:** text_focus_pass's first apply framed Lena's Pendleton blanket
from the porch, looking in through the south window. Every gate passed:
- the occlusion test lets glass through;
- the bounds test takes the whole set, porch included.

**Rule:** a candidate lens must have no structural part between it and the
view's own preset camera. Structural means wall, glass, window, door,
partition or roof, with glass counted as a blocker (`same_room`).

Also: search outward from the preset camera's side and stop at the first
clear lens. marker_reframe's full ring search costs about 20 s a subject,
which is hours for a volume.

### 2026-10-27 · a script that calls the audits must install the stubs first (pass 192)

**Context:** a search for the nearest passing pose of 8 face frames called
`vantage_obstruction_audit` from Python. It reported that 5 of them already
passed, while the audit's own command line said they were obstructed. The
builders had recorded only part of their geometry, so every ray escaped.

**Rule:** before `boxes_for` / `record_builder`, call `P.A.install_stubs()`,
as `main()` does. When a scripted result disagrees with the CLI, trust the
CLI and find the missing setup step.

### 2026-10-27 · a drip hangs from rock that isn't its assembly

**What happened:** The full suite ended red on one FLOAT: Sapo Falls'
`Alcove_Drip_0`, a water thread hanging from the falls face (Face_Upper's
underside at z 4.5, which is the drip's top). The grammar's HANGING rule
credits only a SIBLING above, so a drip from another assembly read as
floating over the mist below. Its two neighbours passed only by touching
other water parts.

**Rule:** water that hangs (drips, like streams and spray) is mounted by
name. `_drip_\d` joined MOUNTED. It is exact, so a coffee dripper or a
drip tray still has to stand on something. Don't move geometry to
satisfy a gate when the gate's grammar is what's missing.

### 2026-10-19 · the recorder's boxes are HALF-extents — and a tool that forgot shipped 710 half-size pictures

**What happened:** `hero_art_candidates.py` (10-13) read `P.A.BOXES`'
third field as the box's size. It is the half-extent (locale_geometry_audit
halves on record). Every art `apply` row it drafted laid its picture at half
width and half height over its stand-in, and the stand-in was hidden: the
diner's BBS screen 0.14 x 0.11 m over a 0.28 x 0.22 face. 534 entries, 710
rows, most of them installed on the Deck. Two subagents writing new entries
caught it by measuring the builders' make_box calls.

**Rule:** anything that reads `BOXES` names the field `half` and doubles it
before it leaves the tool; a new tool's first check is one known box measured
against its make_box call. Detection thresholds tuned on half-extents may stay
(the candidate tool's do, with a comment); every SIZE handed on is full.
`fix_art_sizes` (pass 129) measured every row against its hidden stand-in and
doubled only the rows at 0.4–0.6 of it on both axes; the 68 that fit neither
pattern are in `godot/qa/art_size_check_2026-10-19.json`.

### 2026-10-18 · the marker pass judges a shot by the geometry its own view loads

- wagner_home's draft 3 added a front door standing open only in `wagner_house_steps`. The
  `--markers` pass saw that leaf between the skateboard insert's lens and the boards, but in the
  room's own view the leaf is stripped.
- A box named `<Name>__<preset>…` is now kept for a marker only when its presets include the
  marker's view: the marker's own suffix, or else the locale's preset of the same name.
  Unsuffixed boxes and locales with no same-named preset are judged as before.

### 2026-10-18 · a helper that returns DATA must be recorded, or what it feeds vanishes

- `geometry.rolling_heights` returns a height grid. The recorder's stub returned a `_StubVal`,
  `make_heightfield`'s recorder failed on it, and the riverbed's whole sand plain was missing
  from every gate. vantage_obstruction read the view as "EMPTY: 96% of the frame sees only
  fill/sky" while the render showed sand to the horizon. `_rec_rolling_heights` now hands back a
  grid spanning the same envelope (base ± amp).
- When a gate's verdict contradicts the render, print the recorded boxes near the camera
  (`boxes_for(locale)` after `install_stubs()`) before moving the camera. A short box list
  means a stub ate something.
- A heightfield's recorded box is its full envelope, so props set INTO sand (the dig, the car
  in it) clip it. Give the dig a real hole: flat sand boxes round it, and dunes only where
  nothing stands (build_sea_cave's riverbed).

### 2026-10-13 · scope the suite to what changed

- **An hour of gates for a prompt edit.** run_all_audits.sh records every
  builder several times (the marker sightline gate ~40 min); a roster,
  tool, portrait-shader or docs change cannot move a box. 
  `run_changed_audits.sh` runs the full suite only when a changed file is
  outside its LIGHT list, and seconds of file-level checks otherwise.
  Keep the LIGHT list honest: a file goes on it only if no gate reads it
  (hero_art_candidates.py lives in audit/ and so still triggers the full
  run — correct, if conservative).

### 2026-10-12 · named closeups, round three (the bakery, Lena's)

- **Read seats from the RECORDER, never from a builder's literals.** The
  bakery's communal table is authored at (0, 2.3) and built at (0, 3.5):
  the group moved +1.2 when the room grew and every literal in
  `build_communal_table` is in the old frame. Five closeups aimed at
  the wrong row passed the aim audit (no named prop to miss) — only
  Roy's named chair caught it. Before placing a marker, run
  `marker_aim_audit.geometry_godot(locale)` and print the `*_Seat` /
  `*_Top` positions (Godot → blender: (x, −z, y)); aim at those.
- **A chair named for the character IS the subject, legs and all.**
  `shot_closeup_roy` resolved its subject to `Roys_Chair` and the
  obstruction audit then asked whether every part of that chair is
  visible — the legs under the table top are not, so a frame from
  across the table is "OCCLUDED: Communal_Table_Top stands between the
  lens and Roys_Chair_Leg_3". Frame a named chair END-ON from the
  table's side (the legs clear) or from close above the top's edge.
- **"fills 56%" is the counter behind the chair.** A seat framed from
  2.6 m with a kitchen counter behind it is a frame of counter. Bring
  the lens to about a metre; the person fills the frame and the audit
  stops counting the wall.
- **Hand-prints named for people hijack their closeups** (the pass-81
  lesson, third time): `Hands_Print_Marit` made the aim audit point
  Marit's closeup at the flour. Index such props (`_A`, `_B`) and say
  whose they are in a comment.
- **Never kill by pattern, even through `xargs`.** `ps | grep [p]attern
  | awk | xargs kill` matched the shell that was running it (its own
  command line carried the pattern's text in the restart clause) —
  exit 144, the third time this session. Kill the two PIDs
  `ps -eo pid,args` showed, by number, in a separate call, and nothing
  else.

### 2026-10-11 · a character's name in ANY prop name answers that character's closeup

- Adding `shot_closeup_tem` to the cabin resolved "tem" to
  `Wear_Tem_Path_Seg0`, then `Wear_Tem_ChairSpot`, then `Wear_Tem_MugRing`
  — three wear props named for whose chair they were under. `Finn_Truck_*`
  answered `closeup_finn` from the yard; `Bens_Phone` answered `closeup_ben`;
  `Finns_Toyota` and `Tems_Wagon` (pass 69), `Walt_Poster` (pass 64) the
  same. `marker_aim_audit` picks the nearest geometry whose name contains
  the cue's word, so a possessive in a prop name is a closeup target.
- Rule: name props by WHAT and WHERE, never by whose (`Wear_Stove_Path`,
  `Toyota_Truck`, `Island_Phone`, `Station_Wagon`). The owner belongs in
  the comment. Before adding a named closeup, grep the builder for the
  name and rename what it finds.
- A named closeup that is plain (`shot_closeup_tem`) wins over another
  area's suffixed `shot_closeup_person__<preset>`: the porch's "closeup
  tem" pulled inside to the table. Every area with its own person pair
  needs the names copied with its suffix (`shot_closeup_tem__cabin_porch`).


### 2026-10-10 · a prop named for a character answers that character's closeup cue

`marker_aim_audit` and `vantage_obstruction_audit --markers` resolve a
cue's subject by matching GEOMETRY NAMES. A closeup of a person ("closeup
lena", "closeup finn") has no geometry of its own, so the audits pick up
any part whose name contains the person's name. In the Daily Grind,
`Lena_Canvas_2_Card` came out "91° off" `shot_closeup_lena`, and
`Finn_Duffel_Strap` was "occluded" from `shot_closeup_finn`.
`HotWater_Tower_Spout` answered `shot_insert_tower` ahead of the real
`Watch_Tower`.

**Rules.**
1. Name possessions by WHAT they are (`Painting_k`, `Duffel`) and put the
   owner in the comment.
2. Give an insert's subject the only part carrying that word. The
   hot-water "tower" became `HotWater_Dispenser`.
3. `NEAR_MAX` is 40 m: an insert subject further out is a miss. A
   cutaway to something on the horizon (the tower on the hill) takes its
   marker out to within 40 m of the subject, not a long lens from the
   room.

### 2026-10-09 · buried_decor_audit: decor must sit IN FRONT of its wall

- A room read bare because its dressing was inside its walls. A 20 cm
  wall's room face is at `ROOM_W/2 - 0.10`; a poster placed at
  `ROOM_W/2 - 0.06` is invisible. Support is satisfied (it touches the
  wall), overlap is satisfied (it is in its own wall), window_backing does
  not look at it. Three dozen builders carried it.
- The gate: any DECOR-named part (poster, board, sign, mirror, clock,
  calendar, pennant, foam, flag, jersey…) whose box lies ENTIRELY inside
  a wall part's box. Hidden-by-design backs (`*_Back`) are excluded.
- A fix moves the whole cluster (board + pins + text) as one, then
  re-seats any text or tool that the move left hanging off its board (the
  support gate flags those).
- The same error hides DOORS and WINDOWS in solid walls. A door needs to
  sit proud of the room face; a window needs a cut opening, which is
  a different fix.

### 2026-10-08 · a sloped prism records as its bounding box: split it at the wall line

- The recorder stores `make_prism` (and `make_rot_box`, `make_tube`) as an
  axis-aligned box. A gable roof slab from eave to ridge therefore "clipped"
  the north wall, the pot-rack straps and the oil lamp's chain 0.27 m deep,
  though its underside only touches the wall's top edge. Do not excuse
  roof-vs-wall in the gate. Split the slab where the real geometry meets
  the wall: an eave piece outside the wall's outer face and a main piece
  whose underside starts AT the wall top over the wall's outer corner. Each
  piece's box then touches and never sinks.
- The same holds for a tube that turns a corner: a stovepipe out of a wall
  and up past an eave records as one box spanning both legs. Build the
  horizontal stub as a tube and the rise as a cylinder.

### 2026-10-08 · seat_clearance_audit: a seat faces away from its back

- The user, on the new hospital waiting room: "Chairs facing each other
  with no room between seems a big problem." Two rows meant back to back
  were built facing — a sign flip in `face=` — their seat fronts 14 cm
  apart. New gate (in the suite, ceiling 0): every `<stem>_Seat` takes its
  facing from its `<stem>_Back*` parts; two seats facing each other across
  their width need 0.75 m between their fronts unless a table, desk,
  counter or booth table stands between. Its first sweep over 122
  builders found exactly that room — every other facing pair has its
  table. When a helper takes a direction argument, gate the RESULT, not
  the argument.

### 2026-10-07 · solid stair steps are not wall slabs

- placement_audit's HALF_SLAB test flagged the Centro office's ship
  stair: 17 solid steps, each 18 cm thick and up to 3 m tall, one end
  on no wall. A step is a legitimate tall thin solid — `step|stair|
  tread|riser` joined NOT_SLAB. When a new shape trips a slab test,
  name the class in the exemption regex; don't rename the parts.

### 2026-10-07 · a gate that does not call install_stubs() audits nothing shared

- window_backing_audit's first version ran the builders against REAL
  bpy (6 minutes) and recorded only the boxes a builder laid itself —
  every make_wall in _props.structure was invisible, so it passed
  rooms whose windows sat on solid walls. With P.A.install_stubs() it
  runs in 9 s over 122 builders and found 17 more. Every new gate:
  call install_stubs() in main, then make it FAIL on a known-bad
  locale before trusting a zero.
- Its second test: a thin part named *Frame* that spans most of a
  pane, in its plane, is a solid BOARD over the opening (20 windows
  had one — Pit Stop's pattern). `structure.make_frame_ring()` takes
  the slab's (center, size) and lays head, sill and jambs instead, with
  depth so the glass that leaned on the board still touches; set `bar`
  to the board's margin round the glass or the pane floats.

### 2026-10-07 · window_backing_audit: a pane on a solid wall is a gate, not a habit

- New gate (run_all_audits, ceiling 0): every thin upright *_Glass /
  *_Pane / *_Warm / *_Glint_N part is tested against the full-height
  Wall* parts in its plane (0.35 m); a wall that covers the pane's
  centre is a SOLID BACKING. Its first run over 122 builders, after the
  three hand batches, still found Kwik Stop's two storefront windows
  (make_box walls, never cut) — the canopy, the pumps and NexCorp
  across the intersection had never been seen from inside.
- DELIBERATE holds what stays solid on purpose: Ember & Ash's
  CornerAcross (a liminal threshold) and the Roberts house (no camera
  reaches it). Mirrors, cases, frames, screens, kiosks are excluded by
  name (NOT_WINDOW).
- Cutting a wall opens air under what hung on it: Kwik Stop's hose
  reel and a decal's sign floated at once. Run support_audit on the
  locale right after any cut.

### 2026-10-06 · a ROOM module shared by two locales is invisible until it RUNS

- Graciela's kitchen is one room dressed for two locales, so its
  geometry lives in `_props/ramos_kitchen.py` and both builders are
  three lines. The first gate run said "clean (0 objects)": the
  recorder stubs every `_props.*` module to no-ops unless it is in
  `locale_geometry_audit`'s real-module list, and a builder's own
  `make_box` rebinding never reaches an imported module. A green gate
  on a NEW builder is a reading to check — look at the object count.
- A composite / room module goes at the END of that list (it imports
  the helper modules above it). `_finalize_mesh` is not recorded: raw
  quad meshes (the Saltillo tile, four meshes of quads) are invisible
  to the gates, which is right for a floor and wrong for anything that
  can clip — keep solids on make_box / make_cyl.
- The support audit counts foliage as no support: blooms resting in a
  `_Leaves` blob float unless they are named foliage themselves
  (`Geranium_Leaves_Bloom_k`); cut flowers get stems to the vase.

### 2026-10-04 · the ground under the hero props: check it, then place on the MESH

- Graustark's ruin quarter — every prop of four chapters — was built at
  z 0 on top of the bayou CHANNEL (terrain −3..−4.5). No gate reads
  props against a terrain grid: the recorder sees boxes, never the
  district's bpy-built ground. Before a pass on any open-air locale,
  sample the ground under the hero props (the builder's own elevation
  function) — four metres of air is invisible to every audit and
  obvious in the first render.
- **Place on the triangulated mesh, not the analytic field.** A 6 m
  grid interpolates between vertices; wherever the field changes inside
  a cell (a carved bank, a fill edge, a void's lip) the function names a
  height the ground is not at. `terrain_surface_z()` in
  build_graustark returns the triangle's height (faces [a,b,c]+[a,c,d]).
- **A preservation zone can bury what it preserves.** The district's
  flat z 0 over the riverfront zone covered the riverfront's river at
  −2.5 — D'Ambrosio's boat on dry land in every district view.
- **A sloped heightfield's box swallows what stands on it.** A mud
  mesh on the bank put the Child, the footprints and the wildflower
  inside its AABB (17 clips); colour the terrain's own strata instead
  (graustark_color now gives carved banks the tidal/bed colours).
- **Capped solid cylinders are not a pit.** The sinkhole's four rings,
  widest on top, rendered a raised lid; a void is open bands wound to
  face up and in, with the terrain cut below them.

### 2026-10-02 · the marker audit judges by CUE WORD — name parts for what they are

- `vantage_obstruction_audit --markers` picks a marker's subject as the
  nearest part whose name matches the marker's cue (`shot_insert_door`
  → any part with "door" in it). A floor-wear strip named
  `Lane_Door_Sink` became the door shot's subject, lay under the
  camera, and read as OCCLUDED by the island top — two rebuilds chasing
  geometry before the name was the fix (`Lane_Entry_Sink`). Name wear,
  lanes and stains for the place, never for the thing they lead to.
- Second collision the same day: `Natalies_Phone` claimed the
  `shot_closeup_natalie` cue in `marker_aim_audit` ("140° off axis") —
  a hero prop named for its OWNER carries the owner's close-up cue.
  `Her_Phone` keeps the `phone` cue and drops hers.
- A slab CENTRED on a counter's returned top_z (`make_box(…, top_z)`
  with a 6 cm size) stands 3 cm above the counter it joins, and
  everything placed "on top_z" is inside it (Natalie's phone, mug and
  ring). make_counter's top_z is the SURFACE; a joining slab's centre
  is top_z − half its thickness.
- The grammar gate's OUTSIDE check knows floors by NAME (FLOORISH:
  floor, ground, gravel, deck, lawn …). A wagon parked on a slab called
  "Street" "touches no floor"; the same slab as "Ground_Street" is a
  floor. Name every walk-on exterior slab with a floor word.
- The doorway gate treats any door-sized leaf near an opening as a
  door and wants BOTH sides of its swing clear — a hall table, boots
  and a window frame all count. A door that cannot be hung honestly
  is better absent (hinges on the jamb say where it went).

### 2026-09-30 (later) · a name can hide a building from the audit; `--propose` can pick the wrong room

**What happened.** Two of draft 43's four frames were authored by the
audits themselves. The cabin bedroom's camera came from the 09-03
`vantage_obstruction_audit --propose` grid search — it passed its own
test standing in the MAIN room behind the bedroom partition, pitched
at the ceiling; nothing in the search knows which room the prose is
in. And the cedar tower's floors, named `Tower_Band_*`, matched the
audit's far-band pattern (`band`), so the tower counted as sky: a
frame of nothing but the tower read EMPTY, and a frame of spruce
3 m off the lens passed.

**Rules.** (1) A `--propose` result is a candidate, not a fix: check
the camera is in the room the preset's comment names before keeping
it. (2) Never name a building part after a horizon pattern — `band`,
`far`, `sky`, `horizon`, `haze`, `void` all make a mesh invisible to
the vantage audit (IGNORE / SKY in vantage_obstruction_audit.py). (3)
The EMPTY test also treats `Ground_Far` as nothing, so an exterior
camera must stand on the locale's own ground, not past its edge.

### 2026-09-30 · the sky and the fog are geometry too, and they float

**What happened.** Four of the worst establishes on the 09-26 sheet
failed the same way, and every audit passed them: sky and fog meshes
the support audit skips by NAME (Cloud, Fog, Moon, Horizon) sat where
no weather sits. Cloud cards 24 m out read as black bars (a thin
card darker than a fogged sky); a fog box stood a metre over a
platform (vertex alpha is ignored — it rendered as a white table);
fog blobs floated with their bottoms over the ground (pale boulders
in the sky); a Ground_Far and a headland plane ran over a bluff drop
and buried the sea.

**Rules.** Weather meshes are exempt from the support gate, so the
builder owns them: (1) a cloud is FAR (100+ m, so the fog blends it)
and LUMPY (blobs, never cards); (2) a fog bank's bottom is never
seen — sink it into the ground or the water; (3) nothing here is
transparent, so a "translucent" fog mesh is an opaque solid and must
sit below every walkable surface; (4) a Ground_Far covers the LAND
only — a 1080 m square under a sea puts a strip of sand on the
horizon or a lawn over the water. A useful check before a sheet: for
every exterior, is anything named sky/fog/cloud below the eye line
and nearer than 50 m?

### 2026-09-27 · a diff of zero is a finding; a fixer never runs on --help

**What happened.** The 09-26 sheet against the 09-25 one: 6 frames
changed, all memory_warm grain — after two road drafts that added a
truck, a sedan, reflectors and a glow band. Both GLBs had grown. The
props were real and OUTSIDE every frame: the truck up the drive is
behind the establish's shoulder, the sedan 190 m out is a few pixels,
the glow is west of a camera looking north. `contact_diff` proving
nothing changed is the sheet saying "your draft is invisible" — the
next move is to look at the frames by eye and ask what IS in them
(a house insert aimed at grass; two boxes under the tin; a fog line
brighter than the sky).

**The clock.** Eleven kitchens showed a ring of six black dots on
the wall. The kit clock's face was there — off-white on a cream wall
under a warm practical is the same colour. A prop reads by its
CONTRAST EDGE, not its parts: the dark rim is the clock. When a kit
prop appears in many frames, fix the kit, not the locales.

**The tool that acted when asked what it does.** `marker_reframe.py
--help` was an unknown flag, so the tool ran its full pass and wrote a
marker into cabin_road.tscn (reverted; the suite had been green
without it). Every fixer must answer `--help`/`-h` with its docstring
and exit before touching anything; the audits already do. And
`pkill -f <pattern>` with a pattern that matches your own shell kills
your own shell (exit 144) — anchor it (`^python3 …`) or use the
background task's id.

### 2026-09-25 (later) · placement: against the wall, or dropped

- **A template offset is a defect in every room built from it.**
  Seven kitchens put the counter run at ROOM_D-1.0 with a 0.7 m
  counter and a 0.2 m wall: 0.55 m of air behind every counter and
  stove, in every kitchen, since the template was written. Nothing
  caught it: support passes (the counter stands on the floor), clip
  passes (nothing touches), doorway passes. `placement_audit.py`
  OFF_WALL is the check: a wall-class piece whose back is more than
  12 cm from every wall and that leans on nothing. When one class of
  fix repeats across builders, look for the template.
- **Walls are not all named Wall_.** The first FREE_SLAB run said 59
  door-shaped polygons stood in rooms; 58 were walls called Hull,
  WallSeg, Lobby_Wall, VestHallPartition, Case_Back, Cub_Part,
  BlockFreezer_Back. Any audit that reasons about walls needs the
  wide regex (`wall|partition|part|wallseg|hull|_back$|facade…`),
  and the union AABB of a multi-part piece, not its biggest part
  (natalie's bookshelf read 0.84 m off the wall by its side panel).
- **Moving a piece moves its dressing, and the dressing is literal.**
  Every wall-ward move this pass left something behind: drawers and
  a phone on a dresser, a helmet on a crate, cans and a console on a
  TV stand, a cord and an outlet, a corkboard's cards. `shift_names.py
  <builder> <axis> <delta> <name-regex>` (scratch) moves the named
  calls; the `"%d" % i` name form escapes it and needs sed. The real
  fix is anchors: dressing keyed to the piece's variables.
- **Read the geometry before calling something wrong.** Natalie's
  sink "stood 0.3 m in front of the counter" — it was IN the west leg
  of an L-shaped counter. One print of the boxes along that wall would
  have said so before the sink moved twice.

### 2026-09-25 · the scene that would not parse; the doorway gate

- **A locale skipped on every sheet with its GLB present is a .tscn
  that failed to PARSE.** highway_101 and small_wood_road: one line
  each, `background_color = Color(0.62, 0.66, 0.72)`. Godot's
  VariantParser wants exactly four arguments for Color (and 3 for
  Vector3, 12 for Transform3D…); on a miss the whole resource fails
  and `load()` returns null with a one-line warning nobody reads.
  Background3D now records `last_load_error` and the sheet writes it
  to `_report.json` as `skip_reasons` — read that first.
  `tscn_syntax_audit.py` checks constructor arity, declared
  ExtResource/SubResource ids, ext_resource paths (GLBs excepted)
  and node parents across every .tscn/.tres; a gate at zero.
- **doorway_audit is a gate (0 / 0 from 59 / 194) — the rules that
  got it there.** A door set INTO a solid box that spans it laterally
  and stands taller (a motel wing, a shed, a house body) is HOSTED:
  the box is its wall (not ADRIFT) and the side whose zone centre
  lies inside a host is the building's interior nobody built (not
  BLOCKED). No prefix skip when finding hosts — HouseW_0_Door's host
  is HouseW_0_Body. Roads, curbs, driveways, parked cars (pan,
  wheel, tire), hanging cloth (robe, coat, towel) and sheets under
  12 mm (paper, posters, decals — but not glass, fences, grilles) do
  not block. Armoire/wardrobe/cupboard doors are furniture parts.
- **What the residue looked like once the noise was gone** (30, all
  real, all moved): furniture set against a door's wall INSIDE the
  door's width (a bench, guest chairs, a display tower 0.6 m inside
  the front door), wall-mounted things ON the leaf (an extinguisher
  case, a bulletin board), a door straddling two massings' seam, a
  lectern 3 cm inside 0.9 m, "open" leaves modelled as flat boxes
  standing in the field. The 0.9 m clearance is the right number:
  everything it caught reads wrong on the sheet.
- **A door can pass ADRIFT and still be misaligned**: Lena's front
  door (0.9 in a 2.0 opening) had a header spanning it, so the
  header hosted it. OPENING (report, same day): the nearest wall
  ends either side of the leaf in its plane; a gap over 12 cm that
  no box ≥ 0.3 m fills is daylight. Ten on the first run, four real
  interiors filled. Swung leaves (`open|swing|ajar`) and doors whose
  only hosts are massings are skipped — they have no wall ends.
- **A frame that screens black or flat on every sheet is one of five
  things** (2026-09-25, the seven stable ones): the lens BEYOND a
  wall (miller office, outside the N wall); the lens looking THROUGH
  glass at its subject (montreal's drainpipe — glass is opaque here);
  a subject too small to see (1 cm dust motes); a dark subject on a
  dark wall at 1 m (the barn's leaning plank); a far dark decal
  (centro's ridge band 24 m off). Three are marker moves, two are
  builder changes (a hot colour, a bigger band). `contact_frame_screen`
  finds them; `vantage_obstruction --markers` does NOT — a lens in the
  dark outside a wall casts rays that hit nothing.

### 2026-09-22 · THE SUPPORT GATE — everything stands on something

- **The question is connectivity, not height.** `support_audit.py`
  unions every recorded box with every box it touches (3 cm on all
  three axes, overlap allowed) and grounds a component that holds a
  shell piece (floor · wall · ceiling · ground · road · slab) or a
  box whose underside is at z ≤ 0.03. Everything else floats. The
  report names each component by its lowest member, its z span, and
  the gap to the nearest shell — a 0.03–0.10 gap is a cord or a
  fixture built short; a 0.5+ gap is a thing dressed by coordinate.
- **The furniture gate's FLOAT rule was three lies.** Prop-sized
  only (a cabinet run off the wall passed), MOUNTED by name (a lamp
  named Lamp could hang anywhere), and EMBEDDED-in-a-solid counted
  as held. Keep FLOAT for what it does; the support gate is the one
  that answers the user's sentence.
- **The recorder had a hole a wire wide.** `catenary` is pure math
  in geometry.py; the stubs replaced it with 0.9, so every
  `make_tube(catenary(...))` recorded as a point at (0.5, 0.5, 0.5).
  Fence strands, power lines, chains: unmeasured by every gate for
  a month. Any helper that RETURNS DATA (not geometry) needs a real
  stand-in in the recorder, not the generic stub.
- **Regex parts, never substrings.** "ridge" ate the Fridge, "smoke"
  ate the Smokers_Tin, "floor|ceil" in the vantage IGNORE list ate
  the very shells this gate stands on. Anchor on `(^|_)word(_|$)`.
- **Baseline, then only down.** `support_baseline.json` holds each
  locale's count; the suite fails a locale that floats MORE. After a
  pass, `--write-baseline` lowers the line. Terrain locales are
  skipped (their floor is a heightfield the recorder cannot see).
- **"On what?" — dump the region before moving anything.** A float
  with a 0.3–1.2 m gap is usually not short, it is placed against
  a thing that is not there: the kwik stop's ATM detail dressed a
  machine removed in v2, the diner's Hierophant hung where a wall
  was removed in July, the bayou lighthouse's calendar and life
  ring hung at r 3.2 in a 2.4 m tower. List every recorded box in
  a metre around the float (`VO.boxes_for(locale)`, filter by bbox)
  and read what the builder THINKS is there against what is.
- **The foliage list must not name furniture parts.** "crown"
  (tree crowns) dropped Candelabra_Crown and Register_Crown, so
  their candles and finial floated no matter what the builder did.
  Whole-name parts are not enough when the word is shared;
  `TREE_CROWN` requires a tree word ahead of `_crown`. Same trap
  waits for "cap", "arm", "leader", "spray" — check the dropped set
  when a fix does not land.
- **Two clean model chapters set the kinds.** With the kwik stop and
  the diner at zero, the remaining 913 floats sort into four kinds
  seen there: dressed a phantom · off the counter's end · a hair
  short (2–6 cm: coin slots, LEDs, rope ends, spray heads) · the
  audit's own blind spot. Fix the third kind in the kit when the
  same helper made it (sprinkler anchors, fluorescents), in the
  builder otherwise.
- **Never borrow another audit's drop list.** The support audit
  used the vantage audit's IGNORE, written to keep floors and far
  bands out of obstruction counts: its `plinth$` dropped the
  sundial's plinth (so the dial floated), its `band` dropped the
  cedar tower's floor bands (so every glass band floated), its
  `far` substring was the only thing hiding FarTown_E0 as sky.
  Each audit owns its own lists, part-anchored, with a comment
  naming the thing each word is FOR. Each time a word came off a
  list here, one or two real floats appeared behind it.
- **A variable named like a coordinate is not one.** The riverboat's
  notices computed `px` from the board's X and passed it as Y —
  eight papers hung in the next room for a month. When a float's
  gap is "in another room", read the placement's arithmetic before
  its numbers.
- **The gates were forgiving where the eye is not (2026-09-22, user
  after five passes: "still getting pillows floating away from beds
  … not seeing much difference"; "objects inside other objects,
  too").** Two causes. (1) The GLBs are not in git: nothing changes
  on the Deck until `list_stale_builds.sh`'s printed rebuild line
  is run there — a pull plus a contact sheet renders the OLD builds.
  Say this in every report that touches builders. (2) The
  tolerances: a 3 cm touch let 1,644 gaps of 1–3 cm through (a
  pillow 2 cm over its sheet, a smoke detector 2 cm under its
  ceiling in 22 rooms, a register 5 cm over its counter in 8, fence
  boards 2.5 cm off the ground in 3 — kit helpers, all); the
  overlap grammar's embed 0.14 / tuck 0.30 / flex 0.30 / contents
  0.25 let a chair back 12 cm into a wall pass. TOUCH is 1.2 cm
  now, the grammar 0.06 / 0.20 / 0.15 / 0.15, and BOTH gates hold a
  per-locale baseline (`support_baseline.json`,
  `overlap_baseline.json`) that only comes down. A tolerance is a
  claim about what the player can see from a Deck seat; 3 cm was
  never true.
- **A subject marker judges a cluster centroid.** shot_insert_*
  markers cast at the centroid of the cue's parts near the nearest
  one; lowering a part (the jukebox's quarters onto its marquee)
  lowered the centroid under the bar top and failed a shot that
  had passed by a hair. When a support fix moves a hero prop's
  part, re-run `--markers` for that locale before the suite.
- **A name with "case" in it is not a container (eighth pass).** The
  overlap gate's contents rule exempted any pair where one name was
  container-ish and the other's CENTRE fell inside it — with no size
  test. So the grocery's 2.4 m meat case swallowed the checkout lane
  (the queue posts, the candy rack and the card terminal all stood
  inside it), the deli case swallowed the bakery counter, and the
  gate reported both rooms "clean". Contents are now under 1 m in
  every dimension and must FIT the container. When a gate says a
  crowded room is clean, dump the room's big boxes and look for two
  fixtures sharing a footprint.
- **The assembly key: an index joins it, a part name does not.** The
  same gate paired any two names sharing their FIRST segment as one
  assembly, so `Aisle_2` (a 4.4 m gondola) sat bodily inside
  `Aisle_0` unreported for its whole life. Keying on the first two
  segments over-fired the other way (Radiator_Fin_4 x Radiator_Body,
  Spinner_Tier_1 x Spinner_Pole — 1,361 clips). The rule that holds:
  when the second segment is an integer it is a family index and
  joins the key (`Aisle_0`, `Cooler_3`); otherwise the first segment
  alone is the assembly. 247 under that rule against 208 under the
  old — and the 39 were real.
- **Compile every builder after a batch, not just the ones you
  meant to touch.** Replacing the front of a one-line make_* call and
  appending a `# comment` swallows the rest of the arguments into
  the comment: three builders (school field, cedar tower, cosmic)
  went to SyntaxError this way in one session, and a fourth
  (vehicle cab) to NameError, and the audits reported each as
  "partial" or ERR — which a skim reads as a clean row.
  `python3 -m py_compile locales/build_*.py _props/*.py` before any
  audit; put the comment on its own line above the call.
- **A region dump cut by `head` is a lie about what is there.** The
  deli's second home was chosen from a W-wall dump truncated at 50
  lines — the produce island and the dry-goods run were below the
  cut, and the case landed inside both. Filter the dump by NAME
  (the big fixtures: Body, Base, Bank, Shelf_0) rather than by
  count, and read the whole thing.
- **Hangers must reach the head, not just the wire.** A stoplight
  whose stub stopped 6 cm above its top lens floated even after the
  pole and the arm were built; a planter whose wire stopped 3 cm
  above the pot rim floated with all six leaves. After tethering a
  thing from above, check the LAST link (stub → head, wire → rim,
  cord → device) before the first.
- **"Approximate" in a comment is a float waiting to be found
  (ninth pass).** Simon's armchair wear sat 1.5 m west of the
  armchair ("Approximate armchair at (-1.0, +2.0)" — it is at
  (0.5, 2.4)); the asylum's boarded cupola pane stood at the
  room's SOUTH end ("cupola at (0, 0) … we approximate") while
  build_cupola put it at the north; the non-renewal form lay on
  a kitchen counter at (+2, 0.6) in a room whose kitchenette is the
  west wall. A dressing pass that guesses another function's
  anchor is placing against a thing that is not there. Read the
  anchor from the function that built it, or dump the region.
- **A fix can UNCOVER floats the wall was hiding.** Simon's coat peg
  sat inside the south wall (embedded = "touching" = grounded), and
  its hanging boot swung outward THROUGH the wall — grounded by the
  same embedding. Moving the mount onto the wall's face turned the
  boot into two new floats, then a lace loop 10 cm short of its
  hook. When a fix raises the count, the new rows are usually the
  old defect's children, not a regression — chase them in the same
  batch.
- **A wall gap is a shell the audit cannot see.** The Roberts
  kitchen's south wall halves stopped 40 cm short of the door header
  on each side, and the door hinges hung in the hole; the bindery's
  Borges sign hung at y 7.8 where the west cases end at 6.9. Before
  moving a prop to "the wall", check the wall's box spans the spot.
- **The recorder could not see spheres (tenth pass, 2026-09-23).**
  It rebinds a hand-rolled builder's own make_box / make_cyl /
  _finalize_mesh, but not its make_sphere_low / make_sphere — so the
  diner's 27 spheres, the roberts house's bird and knobs, and harmony
  terrain's every canopy, globe and shrub were measured by no gate.
  The cost was concrete: asset pass 3 saw the diner's six booth
  lights "floating bare" and built a table lamp for each — INSIDE the
  ceiling pendant that was already there, whose shade centre sat
  exactly on the light. Once seen: 15 floats in the model chapter
  (bulbs 2–4 cm off their cups and shades, candle flames off their
  wicks, the expo bell off the end of the expo), a lamp pole planted
  in a berm tree's trunk, a stop sign inside a conifer, a lamp globe
  inside a street tree, a flower bed in the church's parking stalls,
  and a whole HOUSE standing in the middle of the skatepark (its
  body was never flagged: the skatepark's floor is a mesh). Any new
  vendored primitive helper needs a recorder hook the day it is
  written; grep `^def make_` in a builder against the hook list.
- **Judge a sphere as a sphere.** Recording a sphere as its cube
  fills the corners: a grass tuft outside a canopy's ball but inside
  its cube read as a clip. The overlap gate now measures sphere
  pairs by centre distance and sphere-box pairs by the nearest point
  of the box — exact, not an exemption. Prefer a sharper test over a
  new name rule whenever the false positive is geometric.
- **A kit's return value is a placement for everything after it
  (twelfth pass).** `make_counter` returned its top as base+height
  +0.04; the slab ends at +0.06. Every register, bell and paperback
  dressed from it in 22 builders sat 2 cm INSIDE the counter, and
  neither gate could see it: the support gate calls embedding
  "touching", the overlap gate forgives 10 cm of "resting on a
  surface". When a helper returns a surface height, test it against
  the box it built — `top_z == box top` — the day it is written.
  Fixing the return lifts exactly the things placed from it; the
  few hand-tuned to the wrong value then hover, and the support gate
  names them.
- **A kit's axis is not the caller's assumption.** The counter kit
  runs its length along Y; chillwave dressed it as if along X — the
  register stood off one side, the bell off the other, the kick
  scuff ran across the counter's body. When a float sits a fixed
  distance off BOTH sides of a fixture, check the fixture's axis.
- **A wall can be holding things up that should not need it
  (thirteenth pass).** The pit stop's lot cars sat 10 cm INSIDE the
  building's west wall from outside; moving them clear made them
  float, because they had no wheels — the wall was their support.
  Same for the courthouse wainscot (built inside its walls) and the
  bungalow's closet boxes. When a clip fix turns into a float, the
  clip was hiding a missing support.
- **A scan finds candidates; each one still needs its room read.**
  A static scan for "a slab centred on the height its dressing is
  placed from" found seven builders. In two the dressing really was
  buried half a slab deep; in five the author had already added the
  half-thickness, and "fixing" the slab left everything hovering 3
  cm — the support gate caught it and the five were reverted.
- **Dressing placed for a fixture's OLD position survives the move.**
  Diego's desk moved to the north wall on 09-07; the laptop and the
  letter "on the desk's SE corner" stayed at the old coordinates in
  mid-air for two weeks. When a fixture moves, grep for everything
  that names it in a comment.
- **Compile inside the batch script, not after it (fourteenth pass).**
  The trailing-comment trap struck twice more; a batch's `rep()` now
  runs `py_compile.compile(path, doraise=True)` after every file it
  writes, so a broken builder stops the batch at the line that broke
  it. And a text block inserted into a loop must match the loop's
  indentation: an 8-space legs block dropped into a 12-space chair
  loop gave only the last chair legs and moved its back into the leg
  loop — the support gate caught it as "chair 0 still floats".
- **Furniture without an underside is the commonest float left.**
  Chairs as a seat and a back (cafe olimpico), shelves without sides
  (new orleans office), a rack's shelves without a frame (gym), a
  pedestal seat with no pedestal (pulldown), a guitar stand that is
  only a foot. When a float's lowest member is a seat or a shelf at
  its working height, the fix is the missing part, not a nudge.
- **A tabletop is not sky.** `template_land|template_sea` sat in the
  support audit's SKY list, so every model on the estuary 7 diorama
  (cedars, rivers, labels, the cursor) read as floating. A drop list
  entry needs the name of the thing it is FOR; that one had none.
- **"Into the wall" can mean "facing the wall" (fifteenth pass).** The
  overlap gate reported the Centro break room's fridge 16 cm into the
  N wall. Looking closer: the counter, the upper cabinets and the
  fridge all put their doors and pulls on the WALL side (`cx - 0.24`),
  and the whole run stood 8 cm inside the W wall. When a clip says a
  fixture is inside a wall, check which side its fronts are on before
  nudging it out.
- **A solid block with something inside it is a case with no inside.**
  The crumpled barn's automaton cabinet was one `Cab_Body` box, 1.9 m
  of solid wood with Jiggles hanging inside it — eight clips. The fix
  is to build the case hollow (base, back, sides, head), not to move
  the puppet.
- **`make_rot_box` pitch turns about local Y.** Sam's skateboard used
  `pitch` to "lean on the wall" and tipped over sideways instead, 10 cm
  off the wall with its trucks on air. To lean something against a
  wall that runs along X, use `roll` (about X); along Y, `pitch`.
- **When the prose names a surface, check the surface was built.**
  Finn's crow sat "on the south sill" with five sill marks around it;
  the window kit had built a frame in the wall and no interior sill,
  so the crow's marks were on air. New Orleans room's letter, pen and
  envelope sat at the desk's old x after the top moved 1.1 m.
- **A kit with a fixed build direction is right for half the walls
  (sixteenth pass).** `make_window` built from its anchor toward −Y
  (or −X): toward the room on a north or east wall, INTO the wall on
  a south or west one. Callers anchoring on the wall's centre line
  buried theirs on any wall. 43 windows in 34 rooms were invisible
  from inside — no gate could see it, because windows are WALLISH
  (embedded on purpose). The scan that found them asks a different
  question: is any window's GLASS wholly inside a wall solid? A kit
  that places things relative to a wall takes the room side as a
  parameter (`room_dir`), never assumes it. And a window on a solid
  wall is a panel, not a view: when a shot is written THROUGH a
  window (the cabin crow), the wall needs a real opening — and the
  lens audit must treat glass as see-through, or the first honest
  window reads as an occluder.
- **"clean" over a broken builder.** When a builder's main() raises
  under the recorder, it falls back to running each build_* alone —
  coverage survives, every part is recorded twice, and the gate said
  "clean". The riverboat's main() had a NameError from a renamed
  variable; the Deck build would have died. The suite now fails on
  any `(partial: …)` line. Watch the object count: it doubled.
- **An assembly key must survive both naming habits.** Index second
  (Aisle_0, Drum_0_band) and index last (NapkinDispenser_Slot_8) both
  occur. The ≥3-segment rule made two-segment siblings one assembly
  (blind to Aisle_0 inside Aisle_2) and a numbered whole a stranger
  to its own parts (Drum_0 vs Drum_0_band, a false clip). The fix
  pairs a BARE numbered whole (X_N) with any part carrying N, and
  checks the repo-wide deltas for both a rise AND a suspicious fall —
  a first try hid two real Kwik Stop clips by matching the upright's
  own index.
- **Once a kit is caught hiding things in walls, scan its siblings
  (seventeenth pass).** The window kit's fault had a twin in the
  wall kit: the baseboard was 6 cm thick centred 6 cm off the wall's
  centre line, so it sat inside every 20 cm wall — 398 of them, in
  79 rooms, since the kit was written. The scan is the same shape:
  "is `<X>_Base` wholly inside `<X>`?" And the fix has the same two
  halves: the kit puts the part ON the face, and a side check
  (room centre vs wall centre) flips every call whose sign points
  out of the room. Hand-copied patterns (the 0.06/0.06 baseboard in
  the kwik stop and three spandrels — and one written this session)
  need a grep for the old numbers too.
- **A re-aim tool aims at the nearest NAMED part, not the prose.**
  marker_reaim.py swung the vanity-mirror insert down 57° onto a
  drawer pull because the pull was the subject it resolved. Read every
  re-aim diff; revert the ones whose new subject is not the shot.
- **Two builders, one spot (eighteenth pass).** The kwik stop had
  two Slurpee machines — the coffee station's twin barrels and
  build_slurpee_fountain — built into each other, and an end-cap
  pyramid built on the aisle's end-cap shelving. Each "held the other
  up": remove one and the other floats (the fountain was 27 cm over
  its counter). When a clip is between two things of the same KIND
  from different build functions, one of them is a duplicate.
- **An exemption written for one pair excuses every pair (nineteenth
  pass).** "Closet tools lean together and against the bench" let a
  broom or mop overlap ANYTHING by 20 cm — so the kwik stop's broom
  stood through the break bench unflagged. Write an exemption for the
  pair it was meant for (tool vs tool), and name the new ones narrowly
  (creek_stone, not stone; sprinkler vs lawn, not sprinkler).
- **A ground sheet can hide what is cut into the ground.** New Auburn
  Road's 2.6 km far-ground sheet at z -0.06 lay over both roadside
  ditches (which bottom at -0.40) — the ditches were never visible. The
  overlap gate called it "ground x ditch, 7 cm". When a depression
  clips a ground plane, the plane is on top: cut the plane.
- **Record the shape the kit BUILDS, not the one its name suggests
  (twentieth pass).** make_blob recorded as a round ball of `radius`;
  the kit squashes it (default 0.8) and pushes noise outward. Two
  failures from one stub: false clips (a flat duffel "13 cm into the
  floor") and hidden floats — every blob seated at centre = radius
  hangs radius x (1 - squash) over its ground, and the ball's extra
  height was "touching" it. The recorder now runs the kit's own vertex
  ring. When a stub approximates a kit, check it against the kit's
  vertex maths once.
- **A gate that stubs the engine cannot see the engine fail.** Every
  audit ran builders under recorder stubs that take any arguments, so
  two builders that died in Blender (a mid-call comment swallowed
  make_cyl's colour) passed everything for eight passes while the Deck
  quietly skipped their GLBs. blender_dryrun_audit runs the REAL kits
  against a stand-in bpy and fails on any exception. And an automatic
  "re-vantage" can pick a spot outside the building — no obstruction
  out there; read what it chose.
- **A drop list hides a kit's bug in every caller at once.** The first
  read of the contact sheet showed flat slabs floating in the sky; the
  support gate said zero, because "far" was in its SKY list. The far-
  band kit had passed half-extents as sizes since it was written: every
  horizon band on 37 exteriors stood a quarter of its height off the
  ground, every crown hung over its band. Read the frames — a gate
  that exempts a word is blind to everything named with it. And when
  you ground something that used to float, check what it now stands
  in: the riverfront's grounded north band was a wall across a road.
- **"Wholly inside one segment" misses windows at a segment's end.**
  Elicia's SE window ran past Wall_S_E's end into the door opening, so
  the first buried-window scan passed it. The scan that holds: glass
  inside the wall's THICKNESS and overlapping it along the run and in
  height. Three more found.
- **Move the light with the lamp.** Jesse's bedside lamp moved 1.3 m;
  its practical OmniLight in the .tscn would have lit an empty corner.
  orphan_practical_audit catches it — and it also caught the reverse:
  a practical authored on a KELP float, because the name had "Bulb".
- **A back bar is not a block.** The riverboat's back bar was one 2 m
  solid with the mirror on its face and sixty bottles inside it; the
  overlap gate never saw them, because bottle and body share the Bar_
  assembly. When the object count of a family is high and its
  container is a single solid, look inside.
- **A key light is a direction, and nobody reads it (twenty-second
  pass).** 32 key / sun / moon / overhead DirectionalLight3Ds in 31
  scenes shone UPWARD — the transform's forward (−Z) had a positive Y
  (in a row-major .tscn basis the light's Y travel is −m12). They lit
  ceilings and the undersides of things; floors and faces went dark,
  and the night mood's 9-level quantise crushed those rooms to black
  frames on the contact sheet. light_direction_audit.py now gates it
  (nonzero on any key-named directional with Y travel > 0.05).
  contact_frame_screen.py (report only) lists near-black and one-flat-
  colour frames from a sheet, so the next read starts from a list.
- **"Offset from the wall" means from its FACE.** ~15 hand-built
  windows in 14 builders set frame and glass a few cm off the wall's
  CENTRE line — inside the wall, invisible (the window kit had been
  fixed in the sixteenth pass; these were hand-built). And a SOLID
  frame slab in front of the glass reads as a blank panel (the New
  Orleans office): frame a window with four bars, glass just in front.
  When a window moves, move what hangs off it (Faust's curtain rod
  was left standing 8 cm off the wall — it has brackets now).
- **A gate's exit code is the last command in its pipe.** The suite's
  marker_aim block was `AOUT="$(audit | grep -v …)" || fail` — grep's
  status, so it could never fail, and four misaims rode through two
  suites. Capture the audit's status first, filter second (fixed there
  and in orphan_practical). Test a new gate by making it fail once.
- **Cameras do not follow props.** The twentieth pass moved cedar
  tower's ESTUARY 7 poster onto the E wall; its two markers kept
  filming the door gap where it used to hang. Moving a hero prop: grep
  its shot markers. And marker_reaim aims at the nearest NAME match —
  read the story before trusting it (the riverboat "card" is Dean's
  calling card on the helm desk; the audit's nearest match was table
  14's reserved tent).
- **An audit must not see through what the renderer cannot (twenty-
  third pass).** On 09-23 the obstruction audit was taught that "a lens
  sees THROUGH a window" (glass and `_warm` panes passable). The
  pipeline has no alpha: both render opaque. The cabin's crow insert
  passed while its frame showed a grey pane and no crow. Glass is solid
  for the lens again; the window is `see_through` instead. Before
  teaching an audit an exception, check the frame on the sheet.
- **"Horizontal" is not "up", and keys are not the only lights.** The
  first light gate asked only "is the key pointing up?" — 22 keys at
  the identity matrix (level) and 39 backs aimed 45° up passed. When a
  gate is born from one sign slip, sweep the neighbouring cases (level,
  other roles) before calling it done.
- **A solid box hides its contents from every gate.** Shelves floating
  4 cm over nothing, pans overlapping pans — all inside solid case
  bodies, invisible to support and overlap alike (contained = fine).
  scratch glass_scan (pane + what lies within 0.6 m behind it) found
  the cases; open them and the audits measure what is inside.
- **Before blaming the last change, correlate (twenty-fourth pass).** The
  sheet came back with 30 white rooms right after two passes of light
  re-aims; the obvious suspect was wrong. Old-vs-new brightness per room
  against "which lights changed" showed no pattern (identical changes,
  one room white, one untouched); against "which GLBs were rebuilt" it
  was one-to-one. The frames said it too: white desks, white walls —
  albedo, not light.
- **A stand-in must model the NEW version, not the one it was written
  against.** The dry-run bpy offered `export_colors`, so every builder
  "exported colours". It now models the current exporter (no
  export_colors; export_vertex_color defaulting to MATERIAL) and checks
  what each export actually asked for.
- **Rebuild on dependency, not on file.** list_stale_builds compared a
  builder's own commit time: every KIT fix since the kits existed
  reached a caller only if the caller's file also changed.
- **Look at a frame before naming the fault (twenty-fifth pass).** "White
  rooms" was read as "no colour" and fixed as such; the frames showed
  faint distinct colours all along — WASHED, a gamma flip. When the fix
  depends on a fact only the Deck holds, ship the fix that MEASURES the
  fact (read the file back) and a diagnostic that reports it
  (_glb_diag.txt rides back with the sheet), not a guess.
- **…and the measurement overturned the guess (twenty-sixth pass).** The
  diagnostic showed the file colours were exactly right; the washed
  rooms were Godot's import default ignoring them. The control case was
  in the data all along: one room (the diner) on the same exporter
  stayed in colour — find what the working case does differently
  before theorising about the broken ones.
- **A decal inside its host is invisible, and no gate looked (thirtieth
  pass).** The overlap audit waves thin objects through; the support
  audit counts a decal inside a wall as supported. A 6 mm-and-thinner
  object lying wholly inside a thicker box can never render: 1351 of
  them. The worst was one kit — every wall clock's rim was a solid disc
  in front of its dial. Read a kit's layer order (what is in front of
  what) the way you read its extents.
- **"Furniture on ceilings" was a decal (thirty-first pass).** The user
  reads the frame, not the names: three dark 0.8 m ceiling stains per
  room read as boards. Before hunting objects by name and height, look
  at the frames and ask what reads as what.
- **A door is only as good as its opening.** Doors "misaligned" were
  0.9 m leaves in 2–3 m wall gaps (template rooms cut one gap for every
  door); a leaf that does not meet the wall on both sides is ADRIFT.
  doorway_audit also checks the 0.9 m of clearance each side.
- **Signs by coordinate are guesses.** The poster kit chose the ink's
  side by the sign of x — right for half the walls, and wrong on south
  walls at y 0. When a kit needs "which side is the room", take it as
  an argument.

### 2026-09-06 · a builder that raises under the recorder is dropped without a flag

- **"0 flagged" can mean "not measured."** locale_geometry_audit runs
  each builder under the stubs; if run_path raises, the builder goes
  to an `errs` list and is skipped — it never appears in the table,
  and nothing in the summary says so. The DINER, the quality bar, had
  been in that state for its whole life: its vendored helpers raised
  under the stubs. The make_box delegation shim (detail draft 3C)
  happened to make it runnable, and the FIRST measurement flagged it
  ("exterior view stops at 69m" — the storefronts across River Road
  and then nothing). A river-town horizon fixed it in one call. Two
  builders still record zero boxes (harmony_district, harmony_terrain
  — heightfield terrain through bpy directly); they are unmeasured,
  not clean. Print the errs. Treat an absent row as a failure.
- **The chamfer policy lives in ONE make_box; vendored copies must
  delegate.** Fourteen builders carried their own make_box. Until
  they routed through _props.geometry, the de-blocking policy could
  not reach the model chapters — the sets players see most. A
  vendored helper is a fork of the pipeline; keep the fork as a
  fallback and the shared function as the path.
- **Kit swaps must keep the marker names.** The furniture kit names
  its parts <prefix>_Top / <prefix>_Leg_N; calling it with the old
  prefix ("Table", "Chair_2") keeps Table_Top and Chair_2_Seat, so
  every existing marker and synonym still lands after the swap.

### 2026-09-03 (evening) · the obstruction audit; the roads; cars were invisible

- **"Sees its locale" is not "sees the set."** preset_vantage_audit
  counts geometry inside the cone; a wall IS geometry, so the cabin's
  opening wide (camera inside the bed alcove, the partition across
  75% of frame) and Elicia's bungalow (a closet across 60%) both
  passed. vantage_obstruction_audit.py casts a 9x3 ray fan and fails
  a vantage on near-fill (a third of the frame within 1 m), a single
  surface owning the middle row within 2.6 m, or a camera INSIDE a
  box. 21 of 153 presets failed on its first run. It is a suite gate.
- **The "just inside the door" template put three kitchens inside
  the fridge.** kowalski / caldwell / ramos share a plan (fridge on
  the E wall at x 2.1..2.8) and all three presets copied the same
  "SE quadrant" origin at x 2.1. When a vantage is copied between
  sibling sets, cast it — a copied comment is not a survey.
- **The proposer needs an escape penalty.** The first --propose pass
  maximized depth and picked "median 200 m, 0 distinct" for half the
  flagged presets — views through a doorway into the void. Depth
  counts only where a ray lands on something; escaped rays cost.
  Even so, read every proposal against the preset's comment: three
  presets (the cab's dash, the rear bench, the dock end) are near-fill
  on purpose and live in the audit's DELIBERATE set.
- **A new _props module is invisible until it is whitelisted.**
  make_car() lived in _props/vehicles.py for a day without being on
  locale_geometry_audit's recorder whitelist: no car clipped, no
  marker could aim at one, and the substation truck marker found a
  van 200 m away. Add the module name the moment a helper is
  promoted.
- **One road per region, and a different camera per stretch.** vol1,
  vol2 and vol6 all rendered the vol5 Louisiana swamp road from one
  breakdown-lane vantage. The split (louisiana / new_auburn /
  small_wood / highway_101) is only half the fix; the other half is
  that every preset on a road set is a different place, height and
  lens — hood-low behind a car, seated in a lot, handlebar height on
  a verge, the ditch, the gate. A road preset at eye 2.3 looking
  north is the default that made them all the same.

### 2026-09-03 · re-homing draft 2: four locales from prose, zero-clip first pass

meadowlark_circle, vehicle_cab, lake_palestine, estuary_7_template —
each authored in one sitting against the zero-regression ceiling.
Lessons:

- **Hollow bodies are a stacking exercise: every plate TOUCHES its
  neighbor, nothing intersects.** The cab was designed on paper as
  z-bands first (pan 0.30..0.40, floor 0.40..0.46, belt line 1.20,
  roof 1.72) and x-bands second (shell ±0.90, skins ±0.90..0.925,
  glass ±0.905..0.925, wheels ±0.94..1.20). Write the bands down
  before the first make_box; the audit is EPS 1.5 cm and a 5 mm
  overlap is a clip. The lake's truck, dock and cleat were checked
  the same way on review and four latent clips (headlight inside
  the grille, stringers through the abutment, rust decal under the
  cleat base, rope through the plank) came out before the build.
- **Water is a slab; ground goes UNDER it, shores go BESIDE it.**
  A lake at z −0.10..−0.02 over a Ground_Far at −0.09..−0.07 is a
  full-plate clip. Stack them: Ground_Far below the water bottom,
  the two shores as separate plates at water height on either side
  of the cove, pilings and boat hulls standing ON the water top.
  Trees on the shore plates, not over the water.
- **make_gable's `center` is the bounding-box center, not the base.**
  The diorama's ridge at center z = land top sank half its height
  into the land and the plinth (2 clips). Roofs on named bodies are
  forgiven by the natural-contact grammar, which is why the same
  mistake on Cabin_Roof / Marit_House_Roof never showed — lift them
  anyway.
- **Never re-serialize a scene JSON to re-point it.** json.dumps
  with the file's apparent indent rewrote four vol6 scenes wholesale
  (3,800-line diffs). Splice the literal `"3d:<preset>"` at the nth
  occurrence in the raw text; verify with json.loads and a bg-node
  read-back. Inserting a node the same way (the submission's cabin
  bg) means copying node 0's raw block, not dumping.
- **The godot z sign flips on the way back from a builder.** The
  meadowlark van marker was authored at godot z −22.5 for a van at
  blender y −26 (godot z +26): 46.8 m away, aimed at nothing. Convert
  every marker from blender coordinates on paper — godot z = −by —
  and read the reaim distance line: anything over ~10 m on an insert
  is a sign error, not a long lens.
- **Off-frame subjects get a glyph, not a blind.** Eugene and Bandon
  are "off the template's frame"; the substrate-lines run to the
  frame edge / the ridge foot and end in a glyph named for the cue
  (Foundation_Glyph, Cove_Glyph), so the insert has a thing to
  frame. Bern (the press) has no line in the prose — deliberate
  blind.
- **A re-point can land a cue in the wrong room.** ch22_foxhole 168
  looked like a Civic beat ("he gets in the Civic") but its cue is
  the strip-mall unit across the lot — read to the next bg before
  re-pointing, not just the first line.
- **A blind cue on a fresh preset may be the scene's fault, not the
  set's.** meadowlark_circle_night showed three new blinds (map,
  Polaroid, envelope) the moment the codas landed on it; the fix was
  not three props on a sedan dash but a bg node — ch3_coda's
  interlude line is the street, and everything after it is Rick at
  the Cosmic Comics desk. When a new blind cue names something that
  does not belong outdoors, grep the segment for a room before
  modeling.
- **Parked vehicles want a helper, not a copy.** meadowlark's
  make_car() (body / cabin / glass plates outside the cabin /
  wheels outside the body, pickup + light-bar variants) is the
  third hand-built car in two days; the cab, the lake truck and the
  vigil sedan each re-derived the same non-intersecting bands. Next
  car goes through the helper or promotes it into _props.
- **A hole is a grid with a cell left out.** There is no subtraction
  in the builder; the tide pools are a 5x5 cell grid with two cells
  missing, each hole floored below and skinned with a 12 mm water
  plate at the top, the creatures standing on the floor UNDER the
  skin. Nothing sits inside a water box, so nothing clips, and the
  camera reads a pool through a translucent surface.
- **A wedge is its bounding box to the audit.** Anything resting on
  a slope — a rock on the drop wedge, a groove on the ramp slab — is
  inside the wedge's bbox and reports as a clip. Dress slopes with
  decals ON the flat neighbor, or don't dress them.
- **Two scenes over one glb need the tools to know it.** A second
  tscn (tideline_survey_second) over a shared glb was invisible to
  marker_aim + reaim because they resolved the builder from the
  scene's basename; geometry_godot now falls back to the tscn's glb
  reference. Use the pattern whenever one cue id must frame two
  different objects in one locale.
- **Name the cue's neighbors away from it.** The basement door's
  jambs were Basement_Door_Frame_L/R, so the "door" cue's NEAREST
  hit was a jamb 43° from where the door was; renaming them
  Basement_Jamb_* made the door itself the nearest hit. When a cue
  id is a common noun, keep it out of the names of the parts around
  the hero.
- **A blind cue over an existing prop is a matcher miss, not an art
  gap.** [shot:insert wooden_box] sat blind for a month while
  PersBox_* stood on the bakery bench: "wooden_box" is a multi-word
  stem, so it substring-matches "woodenbox" and nothing else. Run
  `shot_marker_audit.py --props` and READ the builder for the noun
  before modeling; a synonym line and a marker is the whole fix.
- **A slug line is a bg node that hasn't been written yet.** The
  interlude's "[ LENA — apartment above The Salty Tome ... ]" was the
  cue that the location changed; the scene never carried the bg. When
  a chapter uses bracketed slugs, every slug wants a bg after it.
- **The exterior threshold is a bbox, not a sky.** locale_geometry
  calls a locale outdoor when its bbox exceeds 40 m on a side and
  then wants a 120 m horizon; a 40.6 m hallway-plus-basement got
  the "exterior view stops" flag. Keep interiors under 40 m or give
  the audit a ceiling test (queued).

### 2026-09-01 · the blind-cue hero-prop program (six locales, 324 → 277)

Board Lords, lena_apartment, hans_bakery_back_kitchen, graustark
(star night), miller_kitchen, ramos_kitchen_morning — one method:
grep the cue's prose anchor, build the prop with names the matcher
hits, append transform-format markers with rotation zero, run
marker_reaim, run the suite. Lessons:

- **position-format markers are INVISIBLE to the marker tools.**
  `parse_markers` requires a `transform = Transform3D(...)` line;
  a `position = Vector3(...)` node is skipped silently — no aim
  audit, no reaim. lena_apartment carried five legacy markers the
  audit had never once checked (bakery has brotchen/mixer/establish
  in the same state). Author new markers transform-format ALWAYS;
  a repo-wide conversion of the legacy position markers is queued.
- **Synonym ties need decisive placement.** "window" accepts the
  stem `win_`, which matches `WinChair_*`; the bakery window
  marker's nearest-match race came down to 0.84 m vs 0.85 m and
  aimed at the chair. When a cue's synonyms are broad, place the
  marker so the intended subject wins by half a meter, not a
  centimeter.
- **Human contact renders as residue, not figures.** "hands"
  cues (five of them across three locales) became floured
  handprints on the baker's table and hand-worn patches in two
  family tables' finish — use-state grammar (D4), zero figure
  geometry, and the marker aims at the exact spot the beat
  happens. Name the residue with the cue's token (`Hands_*`).
- **A shared-world tscn clears sibling presets at once.** The
  four graustark star-night markers took the repo count down 11,
  not 7 — wall/crow markers also unblinded the chalk-wall and
  ruins presets that stage the same objects.
- **Check tower footprints before dressing a deck.** The
  lighthouse's ground segment owns a 3.6 m square of the deck the
  dump's center coordinates don't advertise; the desk vignette's
  first placement put both brick stacks inside it (7 clips).
  When placing near any tall structure, read its BASE extents
  from the builder, not the audit's center-point dump.

### 2026-09-01 (later) · eleven more waves; the matcher's exact-part rule

The program continued to 213 blind (from 324 at start of day):
pit_stop_interior, kwik_stop, daily_grind, houston_office,
graustark world-shore, nightmare_cell, nexcorp_gas_go,
sam_bedroom, school_field_evening, miller_back_porch,
henderson_garage. New lessons:

- **matches_for compares name PARTS exactly** (split on `_`);
  multi-word stems substring the flattened name. `HouseDoor` is
  ONE part and invisible to the "door" cue (renamed House_Door);
  `Finn_Toyota_Body` had no "truck" part (renamed Finn_Truck_*).
  Name every prop so the cue's word is its own `_`-separated
  token — or add a SYNONYMS entry (steamship→minstral,
  folding_chair→eileen_chair, drum_kit→kick/snare/hihat shipped
  today).
- **reaim's 1.6m cluster centroid can drag an aim sideways.**
  The kwik stop window marker's cluster swallowed the WinChair
  backs ("win_" synonym) and yawed the camera 90°. When synonyms
  are broad and furniture crowds the subject, park the marker
  close (0.3-0.5m) and, if reaim still fights, hand-set the
  rotation — the aim audit only checks the NEAREST hit's cone.
- **Respect explicit negative canon.** The nightmare cell's
  window cue tempted a dream-window; the builder docstring says
  "The room has no windows." A cue whose beat happens ELSEWHERE
  (a memory, another city) stays deliberately blind — VnDirector
  holds the wide. closeup_douglas and the cell window are the
  precedents.
- **human_figure geometry is invisible to the audit stubs** (all
  53 graustark NPCs record zero objects). A figure placed for a
  closeup needs audit-visible RESIDUE beside it (the Child's
  footprints/stick/crawdad hole) or the marker has nothing to aim
  at in-container.

### 2026-09-01 (sixth) · re-homing: the road aggregates were hiding real rooms

- **Survey by bg segment, not by cue.** Splitting each scene at its
  `bg` nodes and reading the first two prose lines of every
  road-staged segment sorted 61 segments into: real rooms that
  already existed (bakery, cabin, cedar tower, henderson porch,
  cosmic front door), one preset that already existed and nobody
  was using (salty_tome_alley — vol7's climax wall), two places
  worth building (Cape Perpetua, Main Street), and honest drives.
- **Presets are cheaper than locales.** Main Street is a camera on
  the Board Lords set's existing street plates plus one dressing
  pass; the alley was a preset with no scenes pointed at it. Check
  Background3D for a usable preset before opening a new builder.
- **A re-point moves its cues.** salty_tome_alley went 0 → 16 blind
  the moment nine scenes landed on it; budget the prop pass with
  the re-point, not after.
- **make_blob radii lie by ~30%.** Salal mounds placed at nominal r
  clipped the trail and the platform edge (five clips); keep blobs
  a full radius clear of anything you care about.

### 2026-09-01 (fifth stretch) · the 1-cue tail; the program's end state

Seventeen single-cue presets cleared (blind 85 → 68). Every
remaining blind cue is now one of three deliberate kinds:
(a) the two fallback-staging aggregates — cabin_road 43 and
louisiana_road 18 — which are a RE-HOMING decision, not a prop
wave; (b) cast closeups of characters with no char id
(coach_dale x2, douglas x2); (c) beats that happen in another
locale or on a person (the cathedral charcoal, the bar tattoo,
the cell window). The shot_marker count will not go to zero by
building props, and should not.

- **Seven of seventeen were already built** (the open book, the
  tower, the camera, the mirror shard, the set list, Mister the
  cat, the paper coffee cup) — three needed only a synonym
  (mirror → mirrorshard, photograph → print). Survey first.
- **A solid vehicle cabin puts the phone on the hood.** When the
  prop's true seat is inside a solid body and the body is not
  worth hollowing for one insert, put the prop where the insert
  can see it and say so in the docstring.
- **Shared-builder locales (diner = dambrosios_formal) map through
  Background3D, not by preset name** — the mapping regex in the
  survey script is the only reliable way to find the tscn.

### 2026-09-01 (fourth stretch) · cabin, the 3-cue and 2-cue tails

cabin_interior (15 cues), henderson kitchen, finn apartment, six
3-cue presets, twenty 2-cue presets — blind 171 → 85. Lessons:

- **Adding a far prop can flip a view into an EXTERIOR.** The
  stockroom's dock preset passed the stump hunt for a month; one
  translucent smear band 60m out made the audit class it exterior
  and demand a horizon ("view stops at 76m"). Any distant-band
  prop needs the full exterior kit with it: Ground_Far + receding
  make_far_bands on the open side.
- **NEAR_MAX is 40m for inserts.** A "far horizon" subject must
  still sit inside 40m of its marker or the aim audit calls it a
  miss (the smear went from 60m to 34m).
- **Hollow bodies for vehicles with visible interiors.** A seat or
  a dash inside a solid car box is a clip; build pan + sides +
  hood + roof as separate boxes and the interior props sit in
  real air (Doyle's sedan dash, the Subaru's quilt seat).
- **Half the tail was already built.** Fifteen of the thirty-eight
  2-cue cues had their prop standing under a name the matcher
  couldn't see (Guitar_ for telecaster, Bench_ for workbench,
  MorseKey_ for radio, Helm_CallingCard_ for card). Survey
  matches BEFORE writing geometry; a synonym line is the fix.
- **The stub can't see human_figure, so a figure's closeup needs
  residue** — and a cast closeup of a character with no char id
  (coach_dale) stays blind on purpose, like douglas.

### 2026-09-01 (third stretch) · the tail waves; four more tool truths

Eleven more presets cleared (natalie, bianca kitchen, montreal,
maya bedroom, new orleans bar, centro break room, kowalski, jesse
bedroom, both salty tome presets, the bakery's hidden three, the
cathedral) — blind 213 → 171. New tool truths:

- **The default cue listing truncates at SIX per locale.** The
  bakery "cleared" wave left three cues standing (brioche /
  coffee / bag) that only `--all` shows. Always open a locale
  with `--all`.
- **"tv" is under the matcher's 3-char stem floor** — the bar's
  existing Bar_TV was invisible to its own cue; a duplicate TV
  got drafted before the cause surfaced. Short cue ids need a
  SYNONYMS entry (tv → bar_tv), not new geometry.
- **Existing props answer more cues than expected** — the
  Telecaster was Guitar_*, the folding chair was Eileen_Chair,
  the floorboard station was already built in maya_bedroom, the
  salty tome cat was Cat_Loaf. Grep the geometry before building;
  five synonyms shipped today instead of five duplicate props.
- **The model chapter's builder (tools/blender/, BUILDERS_ALT) is
  invisible to geometry_godot** — cathedral markers must be
  hand-aimed and cannot be aim-audited. Teaching the recorder
  that path is queued.

### 2026-08-19 · a marker IS a camera; three blindness bugs in one day

- **A vn_shot marker's transform IS the camera pose** (VnDirector
  assigns `marker.global_transform` to the camera; Godot cameras
  look down −Z; yaw 0 faces −Z, yaw π faces +Z). A whole wave of
  hand-authored insert markers shipped with INVERTED YAW — the
  miller phone marker faced 180° from the phone, the eviction
  notice 179°, both crows ~170° — framing the opposite wall on
  every cue. Hand-deriving yaw from coordinates was the failure;
  `marker_aim_audit.py` (now a suite gate) computes each marker's
  forward cone against the recorded geometry and found 22 real
  misaims across 11 locales. A re-aim pass recomputed every bad
  rotation from the subject's actual position. Never hand-derive
  a camera angle again — author the position, let the tool aim.
- **The audit's own first verdicts were wrong twice.** (1) BOXES
  rows are `(name, CENTER, half_sizes)` — reading them as
  `(lo, hi)` and averaging halved every coordinate, so the first
  run measured a world at 50% scale and called well-aimed markers
  190m off. (2) Substring matching let "crow" match "Crown" and
  picked wrong subjects. Exact-part matching + center fix took the
  misaim list from 44 (half phantom) to 22 (all real).
- **record_builder never patched IMPORTED build_* modules.**
  graustark does `import build_harmony_terrain as ht` and runs
  most geometry through `ht._make_box_local` — the g-rebinds only
  touch the exec'd builder's own globals, so graustark recorded
  114 of its 8,641 objects for its whole audited life. Patching
  every `sys.modules` build_* entry opened the eyes a THIRD time:
  graustark 114 → 8,641 objects, 0 → 89 clips → triaged to 0
  (a power pole inside the Lacombe garage, the rectory ON SR12,
  the garage parcel ON the SR12 centerline, two ruin shells in
  the truss-bridge corridor, a palm through the courthouse, the
  statue on its own lamp ring, the cane plot swallowing the
  Lovers chapel, herbs through the lighthouse deck). Rule 2 now
  has three known scopes: function, module, AND import.



### 2026-08-12 · the audit could not see the SHARED modules (rule 2, at module scope)

- **Core rule 2 said "hook every geometry helper." It was true at
  FUNCTION scope and false at MODULE scope.** `install_stubs()`
  executed only `_props.detail` and `_props.trees` for real;
  everything else in `_props/` was replaced by `_Any`, whose
  `__getattr__` returns a recorder only for the eight primitive
  names. So every COMPOSITE helper — `make_wall`, `make_floor`,
  `make_window`, `make_counter`, `make_bottle`, `make_cooler_row`,
  and (once written) `make_drone` / `make_crow` — was a silent
  no-op. **The audit had never seen a single shared-module wall.**
- Discovered by accident: three crows placed in three locales left
  the object counts unchanged (76 → 76). Widening the whitelist to
  every composite module took finn_apartment from 76 to 195
  recorded objects and the repo from 18 clips to 286.
- **What that blindness was hiding:** eleven `make_window` calls
  passed `center_z = 0` — the helper's anchor is a CENTER, so those
  windows sat half-buried in the floor, spanning ankle to knee, in
  eleven rooms including three kitchens and the cabin. Also: the
  whole centro grocery was double-booked (bakery counter inside the
  chest freezer, aisle 2 through the checkout, meat case inside the
  cooler run, endcap shelves inside the card bale), and today's own
  drone sat 1.27m inside a Sitka spruce.
- **New construction classes the visible walls demanded:** openings
  installed in walls (window assemblies occupy the full thickness),
  fitted cabinetry backing into its wall (≤0.40 — a counter run is
  authored from the wall's centerline), fixture bases/kicks abutting
  (≤0.22), neon letters through their raceway, tipped furniture
  below the floor plane, and `floor`/`_slab` added to the
  grounded-object name list.
- **The rule: when a tool's coverage changes, RE-BASELINE loudly.**
  The holdout table in `run_all_audits.sh` now carries a dated,
  commented triage baseline (24 locales, 111 clips) with the debt
  written next to each name — not a budget, and never to be raised.



### 2026-08-12 · never-built beats stale: enumerate BOTH

- **The first Deck run of `list_stale_builds.sh` found six
  builders with NO GLB at all** — ben_bedroom, bindery,
  centro_stockroom, henderson_garage, miller_garage (five live VN
  backgrounds across 8 chapters) and ember_ash_office (the
  Chariot gauntlet board). All had been rendering the 2D fallback
  indefinitely.
- **The lesson: a missing artifact and a stale artifact present
  identically in-game** (fallback / month-old world), but only
  staleness gets talked about. Any build-freshness tool must
  report NEVER BUILT as a separate, louder category — and
  rebuild priority goes to never-built first, since those scenes
  have no correct version at all.



### 2026-08-11 · the founding day

Everything above was learned in one arc: 1,693 trustworthy clips
at dawn (the first full-coverage run) → 18 by night (the barn's
designed crumple + the diner's ticket tucks), across ~45 locales
of triage in eleven grammar drafts. The costliest single lesson:
**two independent failures mask each other** — graustark's stale
GLB hid the blind camera preset, and fixing either alone left the
scene identically brown. When a fix "doesn't take," enumerate the
failure paths separately before concluding anything.

<!-- TEMPLATE
### YYYY-MM-DD · title

- **What broke / what was learned.** Specifics with names and
  numbers. Graduate to Core rules once it has held across
  multiple sessions.
-->

### 2026-09-07 · the Deck session · markers were never checked

- **Read every marker form or the gate is a fiction.** 198 of 589
  vn_shot markers used `position = Vector3` and both marker tools
  read only `transform = Transform3D`; a third of all shots had never
  been aimed or seen. Rule: a parser over authored data must count
  what it SKIPPED and print it; a green audit over a silent skip is
  worse than no audit.
- **Name matching must split CamelCase.** `WallClock_Face` never
  answered to "clock". Parts are now split on "_" AND on case.
- **A fallback that passes is a hole.** Unresolved insert subjects
  fell through to "anything in a wide cone" — a blank wall qualifies.
  Unresolved now fails; a KNOWN_UNRESOLVED table prints WARN with the
  reason.
- **Judge a marker by its SUBJECT, not by fill.** The first
  marker pass flagged 374 of 589 because an insert of a mug at 0.8 m
  is "near" by construction. The right question is the
  cinematographer's: can the lens see the thing? Five rays
  lens→subject; blocked by a non-subject = OCCLUDED. That cut 374 to
  128 real defects (and the user had been looking at those 128).
- **Reframe, don't just reaim.** Turning a camera that stands inside
  a bookshelf does nothing. marker_reframe searches rings around the
  subject for a position that is not inside anything and sees it
  unoccluded, nearest the author's original — 96 of 128 fixed
  mechanically; 22 STUCK are content problems (the prop is behind a
  wall from every side).
- **Same-prefix exemption hides intra-assembly clips.** The overlap
  gate's assembly rule is right for wheels in bodies and wrong for a
  pillow through a mattress. furniture_grammar_audit reports INTRA
  separately, skipping structural joints (wall corners, crown mitres,
  roof/chimney) and contained parts (drawers in pedestals).
- **Dict literals keep the LAST duplicate key.** SYNONYMS had
  duplicate keys; the later, weaker entry silently won for
  speak_and_spell and radio. Lint for duplicate keys in any hand-
  maintained table.
- **This pipeline has no alpha.** A (r,g,b,0.35) "translucent" slab
  renders as an opaque slab. Water, glass, spray: model the THING
  (thin tubes, frames), never a tinted plane.

### 2026-09-07 (later) · working the queue · the furniture grammar's first real pass

- **Verify a new heuristic numerically before mass-fixing.** The
  chair check said 36 chairs faced away. Three were checked by hand
  (seat / back / table centres) and confirmed; the fix wave was then
  safe. But the KT chair was flipped on the audit's word alone and had
  to be reverted — it belonged to the kitchen table, not the desk the
  matcher picked. Rule: spot-check three, then batch.
- **"Nearest table" is the nearest EDGE, and a chair may face any of
  them.** Centre distance let a bar 1.5 m behind a meeting ring claim
  the ring's chairs; the ring's own coffee table was the real target.
- **Embedding is not occlusion.** A subject set INTO another surface
  (glass in a wall, a board on a floor, an envelope in a desk top's
  box) is hit "through" its mount from every angle. An 18 cm
  tolerance on the blocker distance freed 8 of 19 stuck markers.
- **Lots are not lanes.** The first LANE run flagged nine cars parked
  in parking lots (the diner, Lake Palestine, the strip-mall
  frontage). Any place-a-car-belongs word (lot, apron, frontage,
  driveway, garage, pad) excludes the surface; cul-de-sac bulbs are
  measured radially.
- **Desks off the wall are sometimes the point.** A judge's bench, a
  ship's helm, a newsroom island, an executive desk centred on the
  door. Allow-list by name AND by locale with the reason written down,
  never by loosening the rule.
- **A shared builder must keep the story's sightlines.** Swapping
  Maya's open bed frame for a solid platform occluded the three
  inserts that look UNDER her bed (the loose floorboard, the envelope,
  the photograph) — the marker gate caught it within the hour. When a
  kit replaces bespoke geometry, run the marker gates on that locale
  before moving on; the kit's default shape is not the author's.
- **Regex-anchored doc edits fail silently.** Two playbook lessons
  were "written" against an anchor this file never had and vanished.
  Assert the anchor, or append.

### 2026-09-07 (late) · raw meshes and what a bounding box is good for

- **Hook every geometry entry point, including raw meshes.** The
  recorder rebinds make_box / make_cyl / the vendored locals — and
  missed `_finalize_mesh`, the verts-and-faces helper eight builders
  use for terrain-following ribbons, ponds, ramps. Six presets on a
  Deck-verified stage audited against nothing for weeks. Rule: grep a
  builder for every function that ends in `bpy.data.meshes.new` and
  make sure the recorder answers to each name.
- **A mesh's bbox is a RAY fact, not an OVERLAP fact.** A 50 m sloped
  ribbon's box is a wall to a ray fan (right: it blocks the view) and
  a clip to every prop standing on the slope (wrong: the prop stands
  on the surface, not in the box). Raw-mesh boxes stay in the ray
  audits (ribbons themselves as fill) and are excluded from the
  overlap check. Do not "fix" this with a ceiling.

### 2026-09-10 (iv) · orientation is grammar too

- **A swap keeps the old origin.** The make_bed swaps of 2026-09-07
  reused each room's `bx, by` — mid-room values from the first
  draft — so eight beds stood a metre off their walls with perfect
  legs and pillows. Replacing a prop is the moment to re-place it.
- **Which end is the head is a check.** The ward bed's pillow was at
  the foot; Finn's lay along the long side. The BED rule reads the
  pillows' centroid against the mattress's long axis; if the two
  disagree the pillow is wrong before the wall is.
- **A moved bed drags its markers.** The hospice closeup framed the
  old pillow; run `--markers` on any room whose hero object moved.
- **Absolute-coordinate parts betray a moved top.** The New Orleans
  desk's legs stayed at x 0 when the top moved to 1.1 — the overlap
  audit only saw it once the bed slid into them. When moving any
  assembly, grep its sibling parts for literals.

### 2026-09-11 · a comment that says "copy this by hand" is a bug waiting

- **Every hand-synced duplicate rots, and the comment saying to sync
  it is the tell.** The gauntlet's standalone vantage mirror carried
  "when you update a host's SPACE_MAP, copy the change here too" and
  had five missing stations, two swapped booths and a stale podium.
  When you find that sentence, write the audit instead of trusting it.
- **Pair tables by CONTENT, not by name.** The diner's host is
  DinerGauntletHost and its location id is "dambrosios"; matching on
  key overlap paired all 23 correctly and, better, told the truth
  about the three whose host serves a different board.
- **When two tables disagree, ask the builder.** Booth_1 was at +3.75
  in one and −3.75 in the other; build_diner.py's boxes settled it in
  one query. The geometry is the source; the tables are copies.

### 2026-09-10 (iii) · the claim is in the source; audit the source

- **The phantom-surface bug is findable statically.** Every detail
  pass writes `foo_x = n`, `foo_y = n`, `bar_z = n` within a few
  lines; that triple IS the claim. `phantom_surface_audit.py` pairs
  them (stems need not match) and asks the recorded boxes whether a
  top exists under (x, y) near z. Eighteen locales, one query each.
- **The same room gets the same wrong bar twice.** Daigle's bar was
  authored at the south wall by two different passes months apart;
  the "approx" comment in the first was copied into the second. When
  one pass is wrong about a surface, grep the file for every other
  pass that names it.
- **A pass that draws a prop's FACE draws it on the prop's face.** The
  static-TV overlay was a second screen on a wall; the shirt "on the
  rack" was inside the rack's solid body. Look up the real object's
  orientation (thin axis) before placing a decal or a hung thing.

### 2026-09-10 (ii) · read the claims, not the counts

- **Thin, mounted and legged props hide from every geometry gate.**
  Six phantom passes survived FLOAT, POKE, OUTSIDE and the overlap
  gate because a paper label, a chart pocket, a jury seat with legs
  and a name card are all "held" by something. The only audit that
  found them was reading the docstring's "approx at (x, y)" and
  querying the builder's boxes at that point.
- **One query answers all of them.** `boxes_for(locale)` filtered by
  the real object's name and by "within 1.2 m of the claim" shows
  the real surface and what was authored at the phantom in one
  print. Do this for every location claim before trusting it.
- **"Ward 4's window" was a door.** A pass can be wrong about what
  the thing IS, not just where it is; check the name of what stands
  at the claimed spot.

### 2026-09-10 · OUTSIDE: legs to the floor hide a prop in the parking lot

- **A phantom surface with legs passes the float audit.** Daigle's
  "your stool" stood at y -3.5 with four chrome legs to z 0 — outside
  the south wall — and no gate saw it. The class is "touches no floor
  box" in interior locales, with exterior views (thru-window trees,
  facades, cars, docks, stairs leaving the slab) excluded.
- **"approx at (x, y)" in a detail-pass docstring is the bug's
  signature.** Eight locales now. The fix is always the same line:
  read the surface from the builder's constant, never from a comment.

### 2026-09-09 (night) · the residue is the vocabulary

- **When a count stops shrinking by class, the rest is vocabulary.**
  The last hundred floats were forty kinds of thing the grammar had
  no word for. Reading them one by one and naming each class
  (MOUNTED / hanging) is the work; there is no rule that finds a
  towel. Keep the MOUNTED list honest — every entry is a thing that
  really hangs.
- **A cone's bbox ends at its tip.** A cross set 0.30 m above a
  spire's bbox top is 0.30 m above the spire. Crosses, finials and
  beacons sit ON the tip; lower them to touch.
- **Stacks: spacing equals height.** Traps, ice blocks, comics,
  brochures: the tell is a uniform 5–10 cm gap in every layer.
- **A stair on a post is radial.** Square treads at a fixed radius
  can never touch the post; make_rot_box planks from the post out
  are the honest spiral (bayou lighthouse, riverboat).

### 2026-09-09 (later) · the phantom-surface query; rule ORDER is a rule

- **Query the residue for the pattern, not the count.** "gap between
  0.55 and 1.2 m over a floor-class support" is the phantom-surface
  signature; one query found four more locales the class lists had
  hidden among ropes and antlers. Every detail pass that wrote
  `desk_x =`, `counter_z =`, `mid_y =`, `bar_top_z =` from a comment
  is suspect until the builder's own box is under it.
- **A rule placed after an early `continue` never runs.** The EMBEDDED
  check sat below the "support tops out within 0.25 m" filter, so a
  bottle inside a 1.8 m vending body was "floating" for a week.
  When a rule seems not to fire, read the loop above it before
  loosening it.
- **Support is four things.** Under (a top within the gap), sibling
  running past (post through a face), hanging (body over a leg, rail
  over a bar) and backed (a wall face within 3 cm). The float audit
  needed all four before its residue was real.
- **"Only the display holds the head up" is a class too.** The Kwik
  pumps had base, display, head — no body. Look for the missing
  middle whenever a top part floats over its base by a round number.

### 2026-09-09 · solid things are solid; a phantom desk is a pattern

- **A shelf is a carcass, a freezer is a shell.** Anything the player
  is meant to see INTO must be built as back + sides + boards. A solid
  block with the contents authored inside it hides the contents and
  reads as floating to every audit. Maya's paperbacks and Christian
  Ice's blocks were both invisible in the GLB.
- **A stair is a solid, or it has stringers.** Slabs at rising z with
  air between them are a ladder of shelves. Either extend each step
  to the floor (kitchens, gym, lobby, Montreal rows) or model the
  structure that carries it (the spiral's radial planks from the
  pole). Then move whatever was tucked under the old air (the gym's
  deadlift platform).
- **The phantom-desk bug is a PATTERN, not a courthouse quirk.** The
  lighthouse's detail passes did the same: a hard-coded desk origin
  that never matched the builder's. Any pass that writes `desk_x =`
  from a comment must read it from the builder's constant, and the
  FLOAT audit's "0.79 m above the floor" is the tell.
- **A sibling that runs past you holds you.** A sign face beside its
  post, a mullion inside its frame, a leg under a body: support is
  not only "something topping out just under me". Check the sibling
  window before the top window.
- **Fix your own regressions before the class you came for.** Solid
  steps hit the platform under them; radial treads reached the wall;
  ziggurat steps nested. Three edits, three new clips, all caught by
  re-running the touched locales — never commit a class fix on the
  class audit alone.

### 2026-09-08 (night) · a class of 82 is a builder habit, not 82 bugs

- **Group floats by part class before reading one.** 1408 FLOAT lines
  were unreadable; 82 'seat' lines were one sentence: chairs get built
  as seat + back and nobody adds legs. Fix the habit with one patcher
  (seat centre ± offset, four posts rooted 2 cm) across sixteen files,
  not sixteen hand edits.
- **A prop "on a table" is on whatever the coordinates say.** Two
  courthouse detail passes wrote `pt_y = 2.50` for the plaintiff's
  table from a comment ("approximate") while the table stands at 5.5.
  Every hero object of that chapter — caption, pen, folder, motion,
  briefcase, two coffees — sat on a pew. When a detail pass hard-codes
  a surface, derive it from the builder's own constant.
- **Embedded is held.** A book inside a one-box bookshelf, a comic in
  a rack body, a deck on a wall board: the solid spans the underside,
  so it is not a float. Whether the embedding is ugly is the overlap
  audit's question.
- **Heightfield locales cannot say "nothing under it".** The terrain
  is a raw mesh the recorder never boxes; skip that verdict there and
  keep the sibling-gap one.
- **Moving a hero object moves its insert.** The folder's marker was
  framed at the pew; after the props moved, the pew back stood in the
  lens. Re-run `--markers` on any locale whose named subjects moved
  and reframe before commit.

### 2026-09-08 (later) · overlap inside an assembly is the grammar; POKE-THROUGH is the defect

- **Inside one named assembly, overlap is how parts are joined.**
  Rooted posts, mullions in rails, a head on a body, a door in its
  wall: 4544 INTRA findings were 95 % the rooting rule working. The
  defect the user sees is a member that comes out the OTHER side —
  a leg proud of its seat, a back panel to the floor, a hi-hat stand
  up through the snare. Measure that (top above AND bottom below),
  not penetration depth.
- **Thin in ONE plan dim is a sheet; thin in BOTH is a member.** A
  shelf-unit back panel, window glass, a jamb, a door frame all
  "pass through" shelves and slabs by design. Only members (and a
  chair back through its own seat) count.
- **A post through the slab it stands on is rooted, not poking.**
  Exclude ground-class solids (slab, deck, dais, platform, porch).
- **A stack of boxes sharing a plan overlap needs a slot each.** Le
  Roulant's letters sat inside the cornice because the neon disc
  owned the only free band above it; re-space the whole stack, don't
  nudge one element into the next.
- **When a chair is "on the wrong side", check which side the person
  sits.** The judge's chair stood in FRONT of the bench on the floor,
  passed the chair-facing rule (freestanding by name) and only the
  poke class caught its back running to the ground.

### 2026-09-08 · park against the ROAD, not along an axis; a bbox cannot see a diagonal

- **A fixed pull-out along the house's axis is a car in the street
  whenever the road is diagonal.** harmony_terrain's driveway cars
  sat 2.7 m past the garage face along ±X/±Y; on Phase II's winding
  road that axis met the asphalt after 2 m. The fix is a clearance
  function handed to the house builder (`road_edge(px, py)` → metres
  outside the road band) and a walk-back loop over the four corners.
  No driveway long enough → no car. Say so; don't fake it.
- **A bounding box cannot measure a diagonal road.** P2Road_1 is 7 m
  wide and its bbox is 15.6 m tall; the lane check read a car 0.5 m
  clear of the asphalt as 2.2 m inside it. Roads with a short bbox
  side over 10 m are now skipped — the honest gap is boulevards wider
  than that, which no locale has yet. When a class hits zero and the
  last two findings are on diagonal geometry, suspect the box before
  the builder.
- **Zero is when a class becomes a gate.** CHAIR · DESK · LANE were
  informational at 5 · 1 · 13 and gated the moment they reached 0.
  INTRA and FLOAT stay counts until their classes are worked the same
  way. Never raise a grammar ceiling; fix the builder or extend the
  grammar — the same rule as prop_overlap.

### 2026-09-07 (night) · the chair-back class; a helper's "facing" is a lie until checked

- **Classify before fixing, then fix the CLASS.** 1737 FLOAT findings
  were noise until grouped by part class: `back` above `seat` was 29
  real chairs — the user's "chairs not fully assembled" — and one
  patcher lowered them all. The rest of the class list (hub, cab,
  body) was vehicles, excluded as assembly.
- **A helper's facing argument means what its code does, not what
  its name says.** harmony_commercial's `_make_car(..., facing='+X')`
  lays the car's LONG axis along Y. Read the helper's size swap before
  trusting the word; the recorder's dump (`Car_Kwik_Body h=(0.9, 2.1)`)
  told the truth in one line.
- **A building can stand in the street too.** The Kwik Stop's front
  half sat inside the arterial's 16 m plane because its centre was
  authored before the lot edge was. When a car keeps ending up "in the
  road", check whether the road is where the building is.
