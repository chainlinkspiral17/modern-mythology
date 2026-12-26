# SET DETAIL PLAYBOOK — how a draft-1 set becomes a location

Created 2026-08-03, the same day as THE DRAFTING PROGRAM (see
CLAUDE.md + `lore/_IMPROVEMENT_ROADMAP.md`). This is the METHOD for
the "dozens and dozens" of passes: what each detail pass actually
adds, in what order, within the honest constraints (no textures —
vertex color + geometry + real lights only).

## Why sets read as primitive

A draft-1 build is: flat single-color walls, a flat single-color
floor, template furniture, and prose props floating in clean space.
Real rooms read differently because every surface carries HISTORY
(wear), every object carries INFRASTRUCTURE (cords, outlets,
fasteners), and every cluster carries USE (asymmetry, mid-task
states). The model chapters (diner, kwik stop, cathedral,
henderson) got there by accumulating exactly these layers.

## The five detail passes (run in order, one per visit)

### D2 · SURFACE BREAKUP — no surface is one color
- Walls: wainscot line or color band; slightly darker band at the
  top 30 cm (ceiling shadow gather); per-wall ±0.02 tint variance.
- Floors: traffic-path darkening (a slightly darker ribbon from
  door to counter/table — where feet actually go), 2-3 stains near
  work zones, thresholds at doorways.
- Ceilings: slightly darker than walls, never the same tone.
- Big furniture: top surfaces lighter (dust/light), kick zones
  darker (scuff), edges a contrasting worn strip.
- Tool: `_props/detail.py` (`make_traffic_wear`, `make_floor_stain`,
  `make_scuff_band`, `make_wall_tint_band`).

### D3 · INFRASTRUCTURE — rooms are plugged in
- Outlets + switch plates at real heights (outlet 0.30, switch 1.20,
  by the door).
- Cords: everything electric gets a cord to a wall (lamp → outlet,
  register → floor, neon → junction). Sagging cord = two-segment run.
- Fasteners/joins where two materials meet: door hinges, corner
  guards, counter edge strips.
- HVAC: registers low on walls in old buildings, ceiling vents in
  commercial; a thermostat.
- Tool: `make_wall_outlet`, `make_light_switch`, `make_cord_run`,
  `make_thermostat`.

### D4 · USE STATES — mid-task, not showroom
- Every work surface gets one task IN PROGRESS (a half-wiped
  counter with the rag still on it; an open ledger with a pen).
- Asymmetric multiples: chairs at angles ≠ 90°, one stack leaning,
  papers fanned not squared. (Rotation isn't available from
  make_box — fake it with offset stacking and off-grid anchors.)
- Containers open: one drawer ajar, one cabinet door open, a lid off.
- The trash tells the truth: crumples near the bin, not in it.

### D5 · DEPTH BANDS + EDGES — the set never ends at the walls
- Interiors: something THROUGH every window (a wall, a car shape, a
  tree band, a lit window across the street) at believable distance.
- Exteriors: three bands — playable detail (0-30 m), silhouette
  band (30-150 m: massed simple shapes), horizon band (150 m+:
  berms/treelines/rooflines + fog). The Highway 9 rule: geometry
  runs PAST the frame in every direction a camera looks.
- No raw world edge may be visible from any vn_shot or preset
  camera. Check every camera, not just the default.

### D6 · COVERAGE + LIGHT (the cinematography pass)
- Per the lighting playbook: practicals tied to the fixtures the
  detail passes added (that task lamp now casts).
- vn_shot still setups for every place a scene lingers; camera
  motion where action moves (see the Highway 9 workstream).
- Deck screenshots → reframe. This pass repeats forever.

## Rules

1. **One pass per visit.** Don't smear D2-D6 thin in one session;
   run one deep and record the next.
2. **Helpers over one-offs.** Any detail used twice goes into
   `_props/detail.py` so it costs nothing the third time.
3. **The wear must agree with the fiction.** The diner's wear is
   30 years of boots; Cale's shop is tidy-worn; NexCorp spaces are
   unnervingly wearless (that IS their detail).
4. **Budget**: a detail pass should roughly double a build's
   mesh-object count, not 10x it. Silhouette bands are cheap quads,
   not modeled buildings.
5. Update the DRAFTING PROGRAM ledger row after every pass.

## Recent lessons

### 2026-12-26 · a clerk stands with the wall behind and the store in front (pass 856)

- A shop counter is placed by where the clerk STANDS: between the counter and a wall (cigarettes,
  lottery, the back bar behind them), facing the door and the floor, the register's screen and drawer
  to the clerk. Never the clerk's back to the aisles, never the register looking at the front glass.
- The text's sightlines decide which wall: the Gas & Go's "counter window" had to stay at Skip's hand,
  so the counter runs off the east wall by the east picture window, not along the front.
- Turning a counter moves everything framed on it: the camera presets, the inserts on its top, the
  faces across it, the practical over the clerk, the hero art spots beside it.
- `tools/audit/clerk_back_audit.py` reports each register's clerk side and what is behind them; a
  stool near a register can be a customer's, so read an OPEN by eye before moving anything.

### 2026-12-20 · real dimensions for the things people use; nothing hangs off glass (pass 798)

**What happened.** The user, on the first renders of two pass-797 sets:
"Parking spaces too tight. The awning supports don't look
connected/can't be structurally attached to glass."
- The Centro lot's stalls were 2.7 m on centre, so the cars stood 0.9 m
  apart, door to door.
- The Houston tower's canopy had its back edge against the lobby glass,
  and its tie rods ran up into glazing seven metres up.
The geometry gates passed both: nothing clipped and nothing floated.

**The rules.**
- A parking stall is 3.0 m wide (ten feet; built BIG over the 2.6-2.75 m
  code minimum) and 5.5 m deep. Each car stands in the MIDDLE of its stall.
  Write the stall pitch as a named constant with a `stall(k)` helper, so
  moving the row moves every car and every stripe together.
- Anything cantilevered (a canopy, an awning, a sign arm, a balcony)
  attaches to structure: a pier, a lintel, a slab edge, a column. Never a
  pane or a mullion line. If a glass front needs a canopy, build the
  structure it hangs from (pass 798: a limestone entry portal, full-height
  piers and a lintel, the blade bolted along the lintel's face, the tie rods
  to anchor plates on the piers).
- When a set's cars or furniture move, move what is pinned to them in the
  same pass: the frames that look at them (the Altima's face frame shifted
  0.9 m west with the Altima, and the gates re-checked the aim) and the
  roster's picture slots, `apply[].center` in meshy_roster.json
  (hero_art_placement MISFIT caught the corral sign, then the Vestergaard
  plaque on the moved truck's tailgate).
- (pass 800) `stall_gap_audit.py` gates it now: two parked cars, parallel
  and side by side, under 1.1 m apart fail the suite. Its first run found
  the same row in harmony_terrain's shared lot helper (nine town lots), the
  big box lot, the Pit Stop (its stripes ran UNDER the cars), the Cape
  Perpetua pullout and the vol 4 garage, all now 3.0 m or more. The Kwik
  Stop's 2.8 m stalls hold single cars with empty stalls between, so they
  stay.

### 2026-12-17 · names do not find every leftover; place does (pass 740)

- Stems (pass 734) find a stand-in's drawn details when they share its
  name. Most do not: `BulletinBoard` left `Notice_0..7`, `Corkboard` left
  `Pinned_Photo_*` and `Pin_*`, `May_Calendar` left `Red_Dot_*`,
  `TV_Screen_Glow` left `TV_Shop_Price`. What they share is a PLACE: thin,
  flat on the face, wholly inside the picture's rectangle.
- What else lies there, and is real: a window's muntins (the WINDOW
  category is skipped), the substrate's void patches (VoidPass draws
  them), a crayon lying on a child's drawing, a shelf talker clipped over
  a comic bin. Name those in `REAL_ON_FACE` rather than loosening the
  geometry.
- The LOOK probe found both of this run's cases as "burns". A burn on a
  page that the light sum says is safe is a stand-in until a frame says
  otherwise.

### 2026-12-17 · a row that hides one part still has a stem (pass 734)

- Pass 733 widened `hero_art_placement_audit` LEFTOVER to the object's
  stem only for rows hiding two or more parts. Most rows hide ONE
  (`Menu_Board`, `Monitor_Screen`, `Marquee_Board`), and those are the rows
  whose drawn details were never listed: chalk bars, a monitor's waves, a
  locker's vents, fifteen box cards on a painted card wall. The stem of a
  single name is the name cut back to its last underscore. Nine pictures.
- Measure from where the picture IS. The quad stands `LIFT` (2 mm) off its
  row's centre; a part 1 mm proud of the centre is behind the picture. The
  audit counted 96 of those as in front.
- A picture can be BEHIND its own host: Diego's laptop screen was written
  17 mm behind the lid's front face, facing into its back. Nothing flagged it until the lid
  (12 mm thin, same stem) counted as a drawn detail in front. When a thin
  part of the same object stands a centimetre or more "in front", suspect
  the picture's centre, not the part.
- Not leftovers: a grille or a coil in front of a picture (real, see-
  through), and a part named for a view (`…__<preset>`: that view's own
  dressing, put there on purpose).

### 2026-12-18 · do not polish what a picture covers; render with the pictures in

- The user: "Not sure why working on areas that are covered up by
  generated art is a priority." The generated pictures (786) are on the
  Drive and the Deck. A cloud checkout had none, so every frame read there
  showed the box stand-ins, and passes went into signs, menus and boards
  the player never sees.
- `python3 godot/tools/art_placeholders.py` writes a placeholder for every
  roster picture that is not installed (the picture's shape, a tone for
  its kind, its name, PLACEHOLDER in the corner). HeroArt lays them as it
  would the real ones: the stand-in hides, and a frame shows where art
  sits. Run it before a render read on a machine without the art. It
  refuses to run where real pictures are.
- Before a detail pass on any surface, check whether a roster `art` row
  covers it (`hide` names it). If one does, the work is the PICTURE's:
  its placement, its light, what still pokes through it.
- What pokes through: a stand-in's drawn details (a box logo, lettering
  bars, a painted figure) are separate parts with their own names, and a
  row that hides `MenuBoard_BG` and `MenuBoard_Row_*` does not hide
  `MenuBoard_Logo_*`. `hero_art_placement_audit` now reports LEFTOVER by
  the object's stem (what the hidden names share) for any part under 12 mm
  thick lying on the picture; seven pictures had one.

### 2026-12-10 · the thing the prose LOOKS AT must exist, and the eye must reach it (pass 676)

- **What happened:** vol 7's hinge (ch12_morning n131-144, the figure in the
  yellow slicker on the second sea-stack) played over the hexagon at Finn's
  feet: the overlook had been built from the platform's description and nobody
  built what he looks out at. When the stacks went in, two Sitkas below the rail
  stood 3-4 m over the eye and walled the view; a row run straight away from the
  eye read as one block (no "water between the stacks"); and a closeup on a
  figure 3.5° over the eye framed the rock face (closeups are levelled to
  CLOSEUP_PITCH_MAX 0.035).
- **Rule:** for any line where a character LOOKS (out at, across, up to), build
  the object of the look and check the sightline from the vantage before
  framing: nothing between the eye and the subject, the subject spread ACROSS
  the frame when the text counts its parts, and a far, high subject framed from
  its bearing at its height (perspective from 150 m+ does not change). An event
  that comes and goes (the figure; "the fog closed") is a twin view
  (`view_twin.py`) entered and left with `[view:]` on the lines, the shared
  dressing in a VIEW_GROUP (`_props.view_tags.Views`).

### 2026-12-06 · a twin does not inherit a part tagged to its source by name (pass 589)

**What happened.** The Salty Tome's Monday view had parts tagged to it by
name (`Picture_Book_Third__salty_tome_interior`, the door sign). Twinning
that view for Roy's coat would have dropped them from the twin: a view tag
names exactly one view, and `view_twin.py` extends tscn nodes and groups
but only LISTS builder parts ("BUILDER ... tags FROM — add by hand").

**The rules.**
- Read view_twin's whole output, not its last lines. Every `BUILDER` line
  is a part the twin will not have.
- When a view gains its first twin, move its name-tagged parts to a group
  (`st_monday`: the view and its twins) in the same pass. Later twins of
  the same view join the group automatically (step 9).
- To check after the fact: list the builder's parts that are in FROM's
  view and not in TO's; the only ones left should be the difference the
  twin was made for.

### 2026-12-08 · a parked car is a fact of one scene (pass 619)

**What happened.** The cars at a curb were built once for the night they
are in the text and then tagged into every view of the street. The Chief's
patrol car — parked at the Hendersons' for forty seconds in one chapter —
stood there through six others; Sam's Corolla was there before Sam arrived.

**The rules.**
- A vehicle at a place is a STATE: list the lines that put it there (and
  the line it leaves on) before tagging it to a view. Default is absent.
- Arrivals in sequence ("X arrives first ... Y arrives second") are a
  twin per arrival, cut back on the line the next one arrives.
- A Blender empty whose name lists its views runs out of room at three
  (63 characters): give the group a short VIEW_GROUPS name instead.

### 2026-12-07 · an untagged prop is in every chapter before it (pass 608)

**What happened.** The four bowls "on the asphalt at the wall" were built
untagged for a late chapter, with each later view stripping them. The one
view that existed BEFORE that chapter — the plain alley of three earlier
chapters — never did: bowls in the alley a week before the story carries
them there.

**The rules.**
- A thing that ARRIVES in the story is tagged for the views from its
  arrival on. "Untagged, and the views without it strip it" is only safe
  for things that are in the place from the first chapter.
- When adding an arriving prop, list the set's presets in chapter order
  and check the earliest one by render.

### 2026-12-07 · stand a thing beside what it holds, and what it stands on (pass 604)

**What happened.** Pass 603 made Per's box the same box in three sets — at
30.5 x 15.5 cm, beside a bowl 24 cm across that the text lifts out of it.
On the alley crate the same four bowls were 9 cm drums, because four bowls
of the real size do not fit a 35 cm crate. Each prop had been sized from its
own line ("about a foot long and six inches deep"; "the milk crate") and
never against the thing it carries.

**The rules.**
- When the text puts A in B or A on B, the pair is one measurement. Write
  both sizes down before building either; the stated dimension is kept and
  the unstated one gives ("a foot long, six inches deep" says nothing about
  width — the bowl sets it).
- Decide WHICH of the pair is fixed before resizing anything. Here the bowl
  was: a user picture is fitted to its hollow (never resized), and another
  prop ("the small cedar bowl") is sized against it. Check the roster
  (`grep -n <Part> tools/meshy_roster.json`) before changing a hero prop's
  size.
- If the real container is too small for the text's arrangement, look for
  the real larger one of the same name (the long dairy crate is a milk
  crate) before shrinking the contents.
- A shared `_props` module is imported by dozens of builders: a set-specific
  variant goes in the set's builder, or every importing set turns stale for
  the user's rebuild (`stale_sets.py`).

### 2026-12-07 · a thing that appears in several sets is ONE thing (pass 602)

**What happened.** Finn's Toyota was built five times in five sets by five
passes: grey-green twice, red twice, beige once. Tem's brown wagon was a
green sedan at the bakery. Sam's Corolla, both Civics and BT's Altima each
had two paints. Every copy was right for its own frame; a cut from the porch
to the cab changed the truck's colour.

**The rules.**
- Before `make_car(...)` for a NAMED vehicle (anyone's), grep the builders
  for it (`grep -n "make_car(" tools/blender/locales/*.py | grep -i <owner>`)
  and take the existing paint and body type. If the text gives a colour
  ("a 2017, beige"), that is the paint everywhere.
- The same holds for any object the story carries between places: a bowl,
  a box, a coat, a bag. One palette constant, one silhouette.
- When unifying, the copy the most scenes see wins; say so, and say that the
  colour is the user's to change.

### 2026-12-07 · when a set stops doubling for another place, strip the other place out of it (pass 601)

**What happened.** Bianca's Texas back porch doubled for the vol7 cabin's
porch for a month. The cabin got its own. The Miller porch kept Finn's
truck in the yard, four cedar bowls on a milk crate, Tem's smokers' tin and
a crow on the rail through five vol6 chapters. The builder's header still
said "also reused as Tem's cabin porch in vol7".

**The rules.**
- A builder whose docstring says "doubles for", "also reused as", or "the
  vol N chapters this set stands in for": check whether it still does
  (`grep -l <preset> resources/scenes/vol*/`). If not, everything marked
  for the other place goes, and the header changes.
- Read every `build_hero_props_2026_09` (and any "HERO PROPS FOR THE BLIND
  CUES") block against today's chapters: each prop there was built for ONE
  cue. Either it is tagged to that cue's view, or the text has it there in
  every scene, or it goes.
- Where the text says where a thing is put ("on the table", in "the back
  booth by the window"), that is where it is built — not the nearest
  surface to the camera the cue was first tried from.

### 2026-12-07 · a hero prop outlives the staging it was built for (pass 597)

**What happened.** A Telecaster on a stand and a spiral notebook were built
into the Henderson kitchen for two insert cues, when the bridge scenes
played there. The scenes moved to Jesse's bedroom (which has its own guitar
and notebook); the kitchen kept both for three months, in nine scenes, and
two frames no cue reached.

**The rules.**
- When a scene is re-homed to another set, grep the OLD set's builder for
  the hero props that scene had there (its "HERO PROPS FOR ..." block) and
  take them out in the same pass.
- An orphan insert marker is a lead: `orphan_marker_audit` lists frames no
  cue reaches. For each, ask whether its SUBJECT still belongs in the room.
  The ceiling is not a budget to sit under.

### 2026-12-07 · a hero food is its own shape, and a meal is a state (passes 591-592)

**What happened.** The brioche four cues look at was three orange drums; the
kitchen table one family eats eggs, caldo and enchiladas at was laid with the
eggs for all three.

**The rules.**
- For every `insert <food>` cue, read the line for how the food is USED
  (sliced ten times → a loaf; poured over → a sauce; "a small bowl ... a
  piece of bread on the side") and build that, with `make_blob` / `make_lathe`
  rather than a drum: bread is rounded, a boule is a dome, a plait is lobes.
- A table that serves several meals gets one group per meal and one twin per
  serving ("She brings him ...": the view changes on that line). Before the
  serving the place is empty.
- Things the text ties to an hour ("the small bowl of fruit she eats in the
  late afternoon") belong to that hour's group, not to the room.
- When a line lists several things ("the seeded rye, the dark country, and a
  brioche"), the frame holds all of them.

### 2026-12-06 · before adding the prop a line names, list what is already on the surface (pass 589)

**What happened.** The bookshop counter had a `CounterBell` from its first
draft. A later pass, working from the line "the small brass bell on the
counter", added a `Brass_Bell` a metre up the same counter. Neither was
bell-shaped, and the new one sat behind whatever stood in front of it.

**The rule.** Before building a named prop, dump the parts already on that
surface from the GLB (name, x/y/z extents) and grep the builder for the
noun. If the thing exists under another name, improve and rename that one;
do not add a second.

### 2026-12-06 · a hero station built for one scene is in every scene that shares the room (pass 580)

**What happened.** Maya's loose floorboard — the rug pulled back, the board
out, the envelope and the photograph lying on the planks — was built for
the one chapter where she lifts it, with no view tag. Ten scenes play in
that room. In nine of them a sealed envelope nobody has found yet lay in
plain sight on her floor.

**The rules.**
- The day a hero station is built, count the scenes that share its view
  (`grep -c "3d:<view>" resources/scenes/vol*/*.json`). More than one, and
  the station is a STATE: twin the view for its scene (`view_twin.py`) and
  tag the station's parts to the twin. The untagged room is the room as
  it is the rest of the time.
- A scene that changes the object as it goes (seated, lifted, put back) is
  several states; an inline `[view:]` on the line that changes it moves
  between them without a node.
- When a marker's subject gains a view tag, the marker takes the same tag.
  A plain marker whose subject has left the plain view resolves to the
  nearest thing of that name — a fence board in the yard.
- A hero picture on a state's stand-in is restricted with `not_presets`,
  never moved or resized.

### 2026-12-06 · a room the story sleeps in needs its own camera, and a bed is a state (pass 578)

**What happened.** Lena's one-bedroom had a bedroom — bed, nightstand,
thermostat, a ceiling crack built for one line — and no way to look at it
but two close inserts. Three chapters open with her in that bed; all three
played on the front room, where the bed is behind a closed door. And the
room had no window, in a chapter that begins "The bedroom at six was gray
with the rain-light".

**The rules.**
- Count the lines that play in each ROOM of a set, not in the set. A room
  with a dozen lines and no preset of its own is a missing view: twin the
  set's view, move the camera into the room, and give the twin its own
  `establish_b` / `establish_c` — the rotating establish angle otherwise
  falls back to the plain markers, which stand in the other room.
- A lived-in room is lit by something the text can name. If a line gives
  the room daylight, it has a window; build it before the light.
- A bed is furniture plus a state: made (the views where nobody is in it),
  slept in (the views that open in it), and who is beside her. Lay the
  covers by view (`make_bed(blanket=False)`), and keep the made state
  identical to what it replaced.
- The cast is not built into sets. A sleeper is her bedding; anything
  more (a head, hair, an arm) is the user's call, in the portrait's
  colours.

### 2026-12-06 · before inventing a fixture to fill a floor, grep the text for the room's own (pass 576)

**What happened.** Pass 479 doubled the Salty Tome's depth and filled the
new entry with "the new-arrivals table in the entry where everyone stops" —
a sensible bookshop fixture, and invented. The chapter that plays in that
room (vol7 ch8_monday) names the entry's furniture itself: "the
new-arrivals SHELF" (twice), "the small table by the window display"
(twice, in two chapters), "the children's section" with a carpet, and "the
CLOSED sign". None of the four was built; the invented table stood where
the shelf belonged. The cabin, the same day: "a small shelf by the door"
for the socks and "a small camp stove with a metal cone filter" were one
line each and neither existed.

**The rules.**
- When a pass enlarges a room or fills an empty floor, the first things
  built are the fixtures the text places there. Grep the room's chapters
  for the furniture nouns (shelf, table, counter, section, rack, sign,
  door, window, rug / carpet, hook, stove) BEFORE the first `make_`, and
  build those under the text's own names. Only then fill what is left with
  the trade's usual fixtures.
- The text's noun is the fixture. A "shelf" people walk is not a table; a
  "small table" people set a coat on is not a display. The wrong noun puts
  every later cue on the wrong object.
- Say in the roadmap which part of a placement is the text's and which is
  the reading (the third picture book: that Roy picks it up is the text;
  that it lay on the shelf's end is the reading).

### 2026-12-06 · read every line that names an object before dressing it (pass 575)

**What happened.** Eileen's "loaf of something wrapped in foil" (ch17 n20)
was laid on the table opened, two slices cut — from the one line that
introduced it and a later mention of "the coffee cake". Line 336 of the
same chapter says it sat on the COUNTER, wrapped, unasked-about all
morning, and was opened only after everyone had gone. And the cabin's table
lamp burned in every view; a breakfast line says "The lamp was not lit".

**The rules.**
- Before building a prop, grep the WHOLE chapter (and the chapters that
  share the room) for every word it goes by — loaf, foil, cake. The line
  that introduces a thing rarely says where it ends up; a later line does.
- A lamp is two things: the fixture (always there) and its burning (a
  state). Tag the glow, the flame and the fixture's light to the views
  where the text has it lit (`cab_night`), and leave the dark fixture in
  the rest. The same for a sink light, a porch lamp, an oven.

### 2026-12-05 · a door the text opens needs its open state and somewhere to open onto (pass 545)

**What happened.** "She opened the apartment door ... A figure arrived at
the landing" (vol5 ch18): forty-five lines with Natalie's door open, and
the set had one state, shut, and nothing behind it. The first open leaf
swung into the room and stood in the establish frame and beside Natalie's
closeup camera; flat to the wall it would have hit her coat on its hook.

**The rules.**
- A state that holds for a SEGMENT of lines is a view: `tools/view_twin.py
  FROM TO --scenes file.json:line` copies the rig, the ambient and the face
  frames and puts `[view:TO]` on the line; put the room's own `[view:]` on
  the line the state ends. Tag the old state's parts to the old views and
  the new state's to the twin.
- Swing a door where the room's cameras are not: check the establish and
  every face frame against the leaf before choosing in or out.
- The doorway now opens: build what it opens onto for every view (a landing,
  a stair, a hall), light it from inside (a bulb on the far side reads as
  the place being real), and check it head-on — an unlit hall renders as
  the same black as the void.

### 2026-12-05 · look at the hero object from its insert before building more (pass 542)

**What happened.** "Its front window features a painted mural of
Galactus" — four lines in three chapters lean on that window, and from
inside the shop it read as a blue board: a later pass had taped a 1.6 x
0.9 poster across the middle of the paint, and the paint itself was a
translucent slab with two smaller slabs on it. Natalie's ringing phone
("The phone rang four times") read as a paperback: it was built in its
lock state, a dim wallpaper inside a bright rim.

**The rules.**
- Before adding anything to a wall, a window or a table, check whether a
  line names something already there. A prop that covers a named object
  is a bug however well it is made (the poster now sits in the glass's
  low corner).
- A named object is a SHAPE first: a mural of a figure is the figure's
  silhouette (helm and fins, face, raised arms) with clear glass between
  the parts, not a tinted pane.
- An object's state is part of what it is. If the line says it rings, the
  insert shows the call screen; tag the state to the view the line plays
  in (`__natalie_apartment_night`) and leave the other views their own.
- A stand-in may carry the user's Hero Studio picture (the roster entry's
  `apply` block: centre, size, facing, the part it hides). Moving or
  resizing that part breaks the picture's fit (hero_art_placement_audit's
  MISFIT / OFF-FACE). Move the picture WITH it — the apply centre and
  facing in the roster, its size unchanged — and keep the stand-in the
  picture's size (pass 544: the hospice beach print's sky and sand went
  back over the bed; pass 542: the shop poster went to the east window).

### 2026-12-04 · an insert's subject must read at insert size (pass 496)

**What happened.** Two lines finally cut to their objects and the objects
did not read. Jimmy's "yellowed lace curtain" was one translucent sheet
the size of the window: at insert distance a flat yellow field between two
shutters. Bianca's "second pot" framed a coffee maker that was a black box
with a solid brown lathe for a carafe, lost in the box's own shadow.

**The rule.** A prop built for the wide frame (a colour block in the right
place) is not ready for its insert. When a line puts the camera on it, give
it the parts that say what it is at that size: lace has a rod, ribs, folds,
a hem and the half that was pushed aside, so the light through the gap
shows it is cloth over glass; a coffee maker has a glass carafe with coffee
IN it, a hood, a warming plate, a red light. Then frame it so it fills the
frame. A 50° lens across a room makes any window a small yellow rectangle.

### 2026-11-30 · read the WIDE frames for the world's edge, and check the resume before blaming the director (pass 486)

**What happened.** Three sets showed an empty plain and the horizon from
inside: Cafe Olimpico past the end of the facade across the street, the
Montreal flat through its own front doorway (a 2 m opening onto nothing)
and past the ends of a 7 m alley wall. Each was built for the one frame
someone looked through when it was made; a closeup or a new establish from
another corner looked past the edge. And a portrait from New Orleans stood
in the Roberts bungalow: not a director problem, the resume walk.

**The rules.**
- Every opening in a set's shell leads somewhere: a doorway gets the room
  or hall behind it (with its far wall closed by a door), a window gets a
  view that runs past every lens that can see through it — size street
  rows and alley walls from the widest angle in the room, not the main
  camera (72 m of street, a 26 m alley wall).
- A line about light needs the light: if the text says "a shaft of
  late-morning sunlight", the set is lit for late morning (a shadowed spot
  through the window, so the mullions draw the shaft on what it hits), not
  the mood the set was first built in.
- Things the text names that are tiny (dust motes) must be big enough to
  reach a pixel at the insert's distance.
- When a frame shows someone who should not be there, render it from a
  resume AND play to it before changing the scene: VnLineShot frames go
  through the save-resume walk, which can differ from play.

### 2026-11-30 · a builder's literal is not the world position; a cord is a box to the gate (pass 485)

**What happened.** Three lines framed the wrong thing (the preserves, the
kettle, Linda's radio); building the props was quick. The cameras were
not. Hans's table props are written at the old 5 x 5 plan's literals and
moved by `shifted()` (SH_TABLE = (0, 1.2)), so a marker placed from the
builder's (0.26, 2.47) looked at an empty stretch 1.2 m short of the jar;
marker_aim_audit caught it ("36° off, 1.6 m"). In Room 318 the new radio
lens sat inside the call-button cord's bounding box — the obstruction gate
reads a tube as its box, so one long diagonal cord blocked every lens on
that side of the bed though it crossed none of them. And a closeup cued on
Linda where no portrait is up framed an empty pillow.

**The rules.**
- Before placing a camera from builder numbers, grep the builder for
  `shifted(` / `SH_` and add the region's shift. Then let the aim audit
  confirm; `marker_reaim.py --tight <locale>` re-aims OTHER markers in the
  room too — restore the ones you did not mean to move (`git diff`).
- Route cords and cables along edges (down a gap, up a wall) rather than
  across a volume: shorter boxes, and the frame reads cleaner anyway.
- A per-preset marker (`shot_insert_kettle__henderson_kitchen`) serves only
  that preset; a twin view (`henderson_kitchen_supper`) needs its own.
- `[shot:closeup <name>]` only where that character's portrait is up; with
  nobody shown, hold the object that carries the moment (the radio).
- Flag-alternate lines (`when_flag` / `when_not_flag`) both need the cue.

### 2026-11-28 · a re-layout moves everything that points at the moved thing (pass 480)

**What happened.** The school field gained its track, which pushed the
lot, gate, field house, stands, poles, scoreboard and shed outward. The
geometry moved in one builder edit; what broke was everything that
pointed at the old places: the markers and lights in the .tscn, the
hero-art placements in the roster, the far treeline ring (it now ran
through the lot), a gate that had hung from a fence rail now split at
its opening, and a ch22-only bus that stood in ch13's dawn lot. And a
quick JSON fix-up script opened the chapter file for writing before the
line that failed, leaving it empty (rebuilt from git with the two edits).

**The rules.**
- Before shifting a region, LIST what references it: markers and lights
  (`grep 'name="' *.tscn` with positions), hero-prop instances (`HP_*`
  nodes in the .tscn — pass 481 left the six shelf figures and both Speak
  & Spells 8 m from their stand-ins; hero_prop_standin_audit caught it),
  roster `apply` centers for the locale, far bands, wear paths, and parts
  that lean on another part for support. Move them with the same delta in
  the same pass.
- Shift literals in the builder, not objects after the build: the
  audits record the builder's calls, so a post-build move desyncs them.
- A second view of the same set: `view_twin.py FROM TO --scenes …`
  (copies the frames the moved lines cue, tags the lights, carries the
  hero-art skips, view groups and the ambient entry). Then re-aim the
  copied frames into the new view's area: closeups within 12 m of its
  camera (wrong_room's FAR).
- A prop a single chapter needs (Vinton's bus) is tagged to that
  chapter's view, or every other chapter in the set shows it.
- Write a file as the LAST step: compute the text, check it, then open
  for writing. `open(p, 'w').write(f(...))` truncates before f runs.

### 2026-11-28 · the close-up's preposition names a second object; build it (pass 479)

**What happened.** "She looked at the bell over the door for a long count."
The Salty Tome had a good bell — and no door: its shop front was a 2 m hole
in the wall under the bell. Every gate passed (the bell was aimed at, lit,
supported) and the stranger test had passed the bell close-up, because it
asked only "is this a bell". The shop was also 8 x 6 m, an office of a
shop, with ~850 lines of play in it.

**The rules.**
- Read a cue's whole phrase: "the bell OVER THE DOOR", "the cup BY THE
  SINK", "the crow ON THE DASH". The second noun is part of the subject;
  frame both, and check the set HAS both before re-aiming.
- A doorway the text walks through gets a door: leaf, frame, hardware on
  both faces, the casing on the wall. An empty opening reads as a set.
- When a hero object hangs or sits near the camera's eye line, pull the
  camera back across the room rather than under the object: from under
  it the frame is the object against blank plaster; from across the room
  it is the object in its place.
- A much-played room gets the BUILD BIG check first: move the wall out and
  furnish the new half from what such a shop keeps between its door and
  its counter, before detailing what was already there.

### 2026-11-27 · a forest is rows deep; a facade the text describes is built face by face (pass 476)

**What happened.** The cedar tower's clearing: one ring of tall cedars let
the low sun through between every trunk — bright slots round the frame
that read as windows; the tower's seven alternating cedar/glass bands read
as a parking garage although the text says cedar on stone below and
smart-glass rendering the setting above; the top-floor close-up lost its
top floor to the director's insert lift.

**The rules.**
- A forest edge needs DEPTH: two or three rows, young trees in the gaps
  (their crowns start low), undergrowth blobs, and a treeline wall behind.
  A single ring of mature conifers is a row of poles under a canopy.
- Build a described building face by face from its sentence: what the
  ground floor is made of, what each upper face shows, what the doors are
  made of and how they hang. A "smart-glass face rendering its setting"
  is drawn as the image on the glass with the seams over it.
- See-through needs something to see: plants set back in a room under a
  glass wall are invisible from the ground; set the leaf against the glass
  where the text puts it.
- Inserts are tilted ~7° (fov-dependent) by the director so the subject
  sits above the text box: pitch a tall subject's marker up by that much,
  and render it in game before calling it framed.

### 2026-11-27 · a coast road must show its coast: check the eye line, not the plan (pass 475)

**What happened.** "More detail on the backgrounds" on highway_101. The
plan had a sea, a bluff and a headland; no frame showed any of it. The
ground plane ran a kilometre out over the water, so the sea never drew;
once cut back, the LEVEL bluff top still hid every metre of water from
the truck's hood (1.15 m): a ray that clears a level edge 17 m off falls
only 4 degrees, and the sea 23 m down is not reached for 300 m — by then
the headland is in the way.

**The rule.** For an exterior whose text names a view (the ocean on the
seaward side), work out what the preset's eye actually sees: the near
edge's depression angle against the far thing's. Fix it with the ground
(the bluff top falls away past the rail; the headland stands farther off
so a cove of water shows between), not by moving the camera off the
text's position. Then D2-D6 in order: the road's history (patches,
sealed cracks, reflectors, wheel paths), the verges to the rail, the
infrastructure (poles, delineators, milepost), the big plain surfaces
broken (the rock cut: ledges, drill lines, boulders, talus, trees on its
top), and the canon objects told by the text (the chain hung loose on one
side; the old road paved, aged, climbing, cedar both sides).

### 2026-11-16 · a driveway is finished where it meets the STREET, not the walk (pass 421)

**What happened.** The user: "Curbs and driveways look broken or
incomplete." Meadowlark's eight drives began inside the walk, 4 cm under
it, so each vanished at the walk; the curb ran unbroken across every
mouth; the cul-de-sac's ring was rotated boxes, saw-toothed at the outer
edge, meeting the straight walk in a notch; its asphalt disc drew black.
Nine more sets had the same mouths (Nick's house, the Kowalski front,
Wagner and Jacob's block, the Caldwell cul-de-sac, Gallatin, the roadside
chapel, New Auburn's street), New Auburn's drives ran to the middle of each
house instead of its garage, the Gas & Go and Kwik Stop lots had no way in
at all, and two country roads' ditches fell to an outer edge that met
nothing (a black band the length of the road).

**The rule.** Build the street edge as ONE path: asphalt edge → curb →
walk → drive or lawn (`_props.streets`: `make_street_edge` for paths and
curves, `make_cut_curb` for box curbs, `make_view(drives=…)` for window
views). Every drive: from the walk's back edge, flush with the walk, to the
garage slab; a curb cut at its mouth (a 2 cm lip, a transition each side);
an apron where a shoulder lies between. Every lot: its entrances. A ditch is
a V that comes back up to the field. Then `driveway_audit.py` (zero).

### 2026-11-15 · a thing that moves needs its HOME built too (pass 408)

**What happened.** Pass 402 put Eddvard's small bowl on Tem's table for
ch4's night, the one evening she takes it down. The text says where it
lives the rest of the time: "the shelf above the kerosene lamp", "where
Eddvard's bowl has been since '11". Neither the shelf nor the bowl on it
was built. ch4's day line "He lifted the small cedar bowl off the shelf"
cut to an empty table, and no gate could see it: the cue's word matched
the table bowls in other views.

**The rule.** When a timeline pass gives an object a moment somewhere,
read where the text keeps it the rest of the time, and build that place
with the object on it, tagged to every view where it is home (a group:
all the set's views minus the ones where it is elsewhere). Then give the
home its own frame in the views whose lines go to it.

### 2026-11-15 · a home base's table is a TIMELINE: read it chapter by chapter, then twin the views (passes 397 - 401)

- **What happened:** pass 396's rule, applied room by room, kept finding
  the same thing: Finn's table (a plate, a stick, the wood at every
  stage), the truck dash (a map that is "in his glove compartment"), Lena's
  table and Tem's cabin table (the hexagon, three sticks, a package, eggs,
  a disc-case, a headset — ~30 segments, everything at once). A room many
  chapters return to accumulates each pass's "this chapter needs X".
- **Rule:** for a room the story returns to, list its segments in order
  and what the text puts on each surface (a reader agent with node
  citations is fine; spot-check its quotes). Then one view per state with
  `godot/tools/view_twin.py FROM TO --scenes file:node` — it copies the
  preset, ambient, wide entry, rig, frames, picture skip lists and judged
  frames the same way every time (each hand copy in 396-399 lost one) —
  and tag the state's parts to it (a VIEW_GROUP when two views share one).
  Put the rig on a group first (`cab_day`), so every twin keeps its hour.
- Read a cue for what it MEANT before keeping its frame: ch1's
  "charred_wood" lines were the wood stove; "insert stick" on a line about
  playing one framed an empty table.

### 2026-11-15 · one chapter's moment belongs to that chapter's VIEW, not to the set (pass 396)

- **What happened:** the Hendersons' pot roast, the four place settings
  and the table mug — vol 6 ch7's supper — stood on the kitchen table in
  every chapter that uses the room (seven), among them ch20's morning
  coffee over the contact prints. ch23 is the only other supper.
- **Rule:** when dressing is for one moment (a meal, a delivery, a mess,
  a car in the lot, a crowd), give it a view: tag the parts
  (`__<view>`, or a VIEW_GROUP for several) and point those chapters'
  `bg` at that view; everything else sees the room as it usually is.
  Copy the view's ambient bed and panorama entry with it. Before dressing
  a shared set, list the chapters that use it (`grep -l 3d:<view>`).
- A frame whose subject is that moment's dressing moves to the view with
  it (`shot_insert_fork__henderson_kitchen_supper`), or every other
  chapter's gate sees a frame aimed at nothing.

### 2026-11-15 · a prop the text describes is built from the text's words; a setting faces its diner (pass 387)

- **The flyer:** the text gives its size, stock and ink ("Half-letter,
  photocopied, two colors — black ink on a paper that is, today, a faded
  mustard yellow") and where it ends up ("on the workbench"). The prop
  was letter-size, cream, 2 cm thick, on the door jamb. Grep the chapter
  for the prop's noun BEFORE modelling it: size, colour, material and
  resting place are usually all there.
- **Paper is 2 - 4 mm in this pipeline**, never 2 cm: a sheet with a
  visible edge reads as a plate or a box in any raking frame.
- **The table:** a loop that lays every place setting with the same
  offset is right for one seat in four. A setting is laid from its
  diner: fork to their left pointing up the table, cup above the plate
  on their right. And a utensil that a close-up names needs its
  silhouette (shoulder + tines), not a bar.

### 2026-11-10 · a window is sized for its ROOM, not copied from the kitchen (pass 333)

- **What happened.** The user: "Look at windows, if they are too small."
  98 windows in 34 sets were — nearly all the same 1.2 x 1.0 m opening
  with its sill at 1.0 m, the template's kitchen-sink window, in bedrooms,
  apartments and a garage. Short windows high in a wall are a large part
  of why a room reads as a box.
- **Rules.**
  1. Sizes to start from (clear opening): bedroom / living double-hung
     1.5 - 1.8 wide x 1.45 - 1.5 tall, sill 0.70, head 2.15 - 2.2; over a
     counter or sink the sill stays at the backsplash (1.05) and the
     window grows UP and WIDE (1.5 x 1.25); a garage 1.3 - 1.5 x 1.2; a
     picture window 2.0+ wide. Under a tall ceiling the head goes up with it.
  2. `python3 godot/tools/audit/window_size_audit.py --plan <set>` before
     cutting: it reads what stands under the sill (a headboard, a mini
     fridge) and what hangs beside it, and gives the room it has.
  3. A window moves with everything hung on it: curtains and rods, the
     stool, string lights over its head, the practical light tied to
     them, markers aimed at it — and the ROSTER'S PICTURE ROW (centre and
     size; scratch `refit_rows.py`). An old-sized picture in a bigger
     opening leaves a gap of nothing around it.
  4. The exterior build of the same house gets the same window.

### 2026-11-10 · the brief is a guess until the frames are read (Board Lords, pass 329)

- **What happened.** The brief, written from the text and the builder's
  docstring, said "the plan agrees; a detail pass; add the bell". The bell
  was already there. The first contact sheet showed what the brief could
  not: dusk lighting, an opaque glass door, an office too small to stand in,
  and four shots framed on a ceiling, a wall, a stool and the wrong boxes.
- **Rules.**
  1. A pass starts with a contact sheet of the set's presets AND its most
     used shots, on real lines. The brief is revised from that.
  2. Name a part for what a line will call it. The counter was "Register":
     `[shot:insert counter]` found the stool. A cue resolves to the NEAREST
     part carrying its word — keep the word off hardware (the door's push
     bar), off other rooms' props (Devon's bearings), off a character's
     belongings (the truck).
  3. A scene of two people in a room needs a room: a desk, a chair, where
     the second one sits, a door to close, and a wall behind each of them
     that is not bare. 1.9 x 1.4 m is a cupboard.
  4. After moving a wall, look for what hung on it (six new decks were left
     in mid-air) and for old patches built to hard-coded coordinates (two
     wall slivers at the N wall's former line).

### 2026-11-10 · when the text names two rooms, a detail pass on one is the wrong pass (the bakery, pass 328)

- **What happened.** Five drafts had detailed a "back kitchen" — wear, wiring,
  kit chairs, lathed bowls — in which a dining table for thirteen stood beside
  a deck oven, with the shop behind a wall. The text has a main room (three
  long tables, the front counter and the belled door at one end, the back
  door at the other) and a back kitchen next to it. No amount of detail makes
  the wrong plan right; `Build BIG` had already enlarged it once.
- **Rules.**
  1. Before a detail pass, list from the text every ROOM the scenes name and
     which lines happen in which. A preset whose id names one room and whose
     lines happen in another is a plan defect, however good the props.
  2. A plan pass moves whole areas, not parts: `plan.shifted()` carries an
     area's furniture, wear and wiring to its new room in one line.
  3. A marker's name is a promise. `insert box` aimed at the wrong box,
     `insert sill` at the wrong sill, `insert bakery_light` at a shade indoors
     for a light seen from the street: after a plan pass run
     `marker_aim_audit` and READ each cue's lines, not only its geometry.
  4. A removed part can be another row's anchor: the canvas bag's art row
     moved with its bench; the front window kept its pane's name, place and
     size so the user's picture still fits. Grep the roster first.
  5. A picture window gets a real hole in its wall even when a painting will
     fill it (`window_backing_audit`).

### 2026-11-10 · lena_apartment draft 8 · the text has a floor plan in it: list the DOORS and the STORAGE first

- **What happened:** eight drafts in, the apartment had no bathroom door,
  no closet, no drawers and no cabinet — all of them named in the scenes
  ("Tem went into the bathroom"; "the crack in the ceiling above the
  closet"; "the second drawer down"; "from the cabinet") — while it had a
  SECOND thermostat the text does not, with the insert shot aimed at it.
  Earlier passes read the prose for hero objects (the stick, the hexagon,
  the letter) and never for the plan.
- **Rule:** before any detail pass, grep the set's scenes for the room's
  bones — door, bathroom, closet, stairs, hall, window, drawer, cabinet,
  shelf, "above", "behind", "outside" — and list every one against the
  builder. A room named in passing (a bathroom someone goes into) is a DOOR
  the set must have, even if no scene goes through it.
- **Rule:** count the fixtures the text gives ONE of (the thermostat, the
  clock, the phone). Two in the set means a shot is on the wrong one.
- **An artist's home has her work in it.** Pinned studies are a sheet, a
  blocked mark, four bits of tape and an art row — five of them cost 35
  parts. What they show comes from what the text says she makes.
- **A new part's NAME can steal a shot.** `Counter_Door_Sink_L_Knob` became
  the `insert sink` subject; `marker_reaim --tight` moved "table" inserts to
  the nearest thing called table. After adding parts, run marker_aim_audit
  and read WHICH part each marker now claims.
- **Don't cover a generated view to tick a target.** The draft-6 list had
  "the front window's blind"; the window carries a generated street view
  now. Dropped, and said so in the docstring.


### 2026-10-21 · re-plan by region: `plan.zoned`

**Context:** the Roberts house's four zones shared one 8 × 6 m box, and each
zone's things were spread through a dozen builder functions written over
many passes.

**Rules:**
- Draw the plan before moving anything. A top-down render of the recorded
  boxes, with walls dark and furniture labelled, shows the zones and the
  partitions in a minute.
- Grow the box, then move each zone OUT from the fixed middle with
  `plan.zoned` (first match wins). Keep the foyer and the partitions fixed;
  give each side its own region. Build the shell outside the block at the
  new size, and hand the block the OLD ROOM_W / ROOM_D, or the
  `ROOM_D + 0.12` pieces move twice.
- Draw region lines in free floor, never along a partition. Wall-hung
  frames sit 5–10 cm off their partition, and a line between them strands
  them. `support_audit` catches it.
- Lamps move by their fixture's zone. Shot markers move by their SUBJECT's
  zone, not their own. A lens in the living room filming the sink follows
  the sink.

### 2026-10-21 · "cramped and poorly arranged" is usually the ARRANGEMENT, and the prose has it

**Context:** the Deck: "Certain interiors look poorly arranged and cramped."
`room_crowding_audit.py` named Natalie's apartment the tightest well-played
room. Its four drafts had each polished the props in place.

**Rules:**
- Measure before re-planning. Run `room_crowding_audit.py`: under ~0.55 walk,
  or a pinch between two pieces that people use together, is a re-plan.
- Read the prose for RELATIONS before moving anything ("between the futon and
  the record player", "the cards on the table in front of her", "the record
  player in the corner"). The draft had every named thing and none of those
  relations: the reading table stood behind the futon, and an invented coffee
  table sat 11 cm in front of it.
- A room doing three rooms' jobs (living, kitchen, a bed behind a partition)
  gets the rooms: add a wing through a doorway. Don't shave the furniture.
  The doorway also gives the establish a second depth plane: the lit bedroom
  beyond.
- Re-author the markers' POSITIONS, zero their rotations, run
  `marker_reaim.py` then `marker_aim_audit.py`. Close-ups that face a person,
  not a prop, are aimed by hand.
- Move each practical light with its fixture in the .tscn, and re-run
  `doorway_audit` (a plant blocked the new bathroom door).

### 2026-10-09 · the wrong THING: a misread noun, a vehicle, a side of the field

Three more "the set is not what the prose says" cases. Each had survived
several drafts because each draft polished the props it found.

- **A misread noun.** The new_orleans_bar's "chalk table" (vol1) had been
  built as a pool table. But the crowd SITS at it ("pushes Margaret into
  the seat next to Faust", Emily's purse beside him, "cozy corner"), so
  it is a chalkboard-topped bench table. When a noun is ambiguous, read
  what the characters DO with it.
- **One set standing for several things.** vehicle_cab is "one cab for
  every vehicle". ch16's whole chapter is in BT's beige Altima, and its
  spread was dressed into Ben's pickup. When a shared set fakes a
  different object, give that object its own instance in the same set
  (`plan.shifted` with `prefix` and now `dz`) and its own preset. Then
  move the props the prose puts in it.
- **Geography between two named places.** "Third row, behind the home
  bench" puts the home stands on the home bench's side of the field. The
  field had them on opposite sidelines, so Eileen sat with the visitors.
  Check every relational phrase (behind, across, next to, by the gate):
  the gates measure distances, not relations.
- **Two parts the same cue matches.** `insert truck` framed Coach Dale's
  truck because both trucks were named "Truck". Name the hero by its
  owner (`CoachK_Truck_*`) and the other by its kind (`Dale_Pickup_*`).

### 2026-10-09 · one room, two sets: build one INSIDE the other from its own builder

- Cosmic's back office was a separate set and also a glimpse behind the
  shop's doorway, and the two disagreed (furniture, mirror side, no shop
  through the office door).
- The fix is not a third copy. The shop builder imports the office
  builder and runs its functions inside
  `plan.shifted(vars(module), dx, dy, prefix="XX_")`. The doorways align,
  the names cannot collide, and the office stays authored in one place.
  The office preset then loads the bigger scene, and its markers carry
  over with the `__preset` suffix.
- Verify by diffing the standalone set's parts against the prefixed copy:
  every one present and shifted by exactly (dx, dy).
- Audits that read a marker's or a light's NAME must strip `__preset`
  first. "Fill_Desk__cosmic_comics_back_office" was classed as a back
  light because of "back" in the suffix.

### 2026-10-09 · the wrong PERSON: read the chapters that load the preset, not the builder

- Two vol6 bedrooms had been dressed for people who do not sleep in them,
  and four drafts had polished the wrong room.
  - `sam_bedroom` was a boy's comics-and-games room. Every chapter that
    loads it is Sam MILLER's: "her cornflower blue bedroom", the
    clicking fan, the WEDNESDAY LIST, the Kwik Stop polo.
  - `maya_bedroom`'s docstring had "Maya Miller (Chief Miller's
    daughter)". She is Maya Daigle, living with her grandmother, and
    half her night happens in a room the set did not have.
- **Before a pass**, list the chapters that load the preset (`grep
  '3d:<preset>'`) and read their room sentences: who, what colour, what
  the window looks at, what she does there. The builder's docstring is a
  previous session's guess.
- **A cue with no home is a room to build.** `[shot:closeup grandmother]`
  cut to a substitute, and `insert hands` framed a stand-in crease on the
  wrong bed. Building the room across the hall fixed both.
- The other wrong-house cases are the 2026-10-08 entries below; the
  2026-10-09 docstring/title sweep found no third bedroom.

### 2026-10-09 · build big, THEN FILL: an enlarged room is an empty hall until it gets work zones

- Faust's studio, the Pit Stop kitchen and Hans's bakery each grew from
  their prose (8 x 6.6, 11 x 4.8, 9 x 7.6). The bakery, moved rigidly,
  first rendered as a hall: the same furniture with two metres of bare
  floor around it. A bigger plan needs a second, FILL pass:
  - a work zone in every new aisle (the baker's bench, the plating
    island, the dish pit);
  - wall treatment that breaks the big planes (wainscot, FRP, tile to
    2 m, a picture rail);
  - a ceiling that says what the room is (beams and pendants, not the
    office drop-tile grid).
- **The solid-frame class, again.** Racks, carts and shelving built as
  one box the size of the unit swallow their trays and loaves, and at
  1.7 m tall they fill a third of a frame. Build them as posts plus
  runners (or a carcass) on casters.
- **Split mixed functions by AREA before shifting.** The bakery's
  draft-4 pass held wear, D3 and D5 for five areas in one function. Split
  it, and move each piece with the furniture it belongs to. Then re-walk
  the wear PATHS on the new plan: a path joins two areas, so no single
  group shift fits it.
- **Verify the refactor with ZERO shifts first.** The diff must show only
  the deliberate changes. Then apply the real shifts and diff again;
  anything that moved by an unplanned amount is a constant the function
  reads (the bakery's pass window computed its x from ROOM_W).
- A helper the builder imports by name (`make_counter`, `make_wall_outlet`)
  is moved only if it is listed in `shifted(..., extra=...)`. The list is
  opt-in per builder, so builders that compensated by hand are untouched.

### 2026-10-09 · enlarging a hand-placed room: shift the GROUPS, verify by diff

- (Lena's apartment, the second room done this way.) The technique is
  `_props/plan.py shifted(globals(), dx, dy, ROOM_W=old, ROOM_D=old)`.
  Two traps:
  - a helper imported INSIDE a function (`from _props.furniture import
    make_bed`) binds the unwrapped original and does not move (the bed
    stayed in the partition). Import it at module level, or call it as
    `module.fn`;
  - the audit recorder stubs any `_props` module it does not execute for
    real. `plan` had to join its list, or `with shifted(...)` raised and
    the builder recorded only half the room.
- A marker that framed across a now-closed space (the bedroom's view of
  the main room, through where the new wall stands) cannot be shifted;
  re-author it inside the room it covers.

- Tem's cabin went from 6 x 6 to 8 x 8 without retyping its hundreds of
  literal coordinates. Each furniture group moves rigidly to its corner
  of the new plan inside `with _shift(dx, dy):` (build_cabin_interior.py).
  The context manager wraps the builder's geometry names, plus the helper
  modules that functions import locally, called as `module.fn` so the
  wrap reaches them. It also hands the block the OLD room constants, so a
  group's `ROOM_D - 0.1` pieces land on the new wall.
- Paths that cross groups (traffic wear) and shell openings are re-drawn
  by hand. Markers and practicals move with their subject's group, which
  preserves every framing.
- Record every part before the change and diff after: each part must
  have moved by exactly one of the planned shifts. The diff is the proof
  that nothing was left behind or moved twice.

### 2026-10-08 · a flat ground that ends at a wall reads as a plinth

- The user, on the cabin's new yard: "Why are the vehicles on a big block
  that sits above the bottom of the cabin." The yard was a flat slab out
  to a dark forest band, and in perspective its far edge sat at eye level,
  so the lit ground read as the TOP of a block. A pale, inked gravel disc
  on it read as a second, higher one. Run the ground UP into the set's edge
  (berm heightfields in a ring outside the action, so the recorder's
  bounding boxes never cover anything standing in the clearing). Keep
  surface patches within a tone of the ground they lie on.

### 2026-10-08 · a scene can be on the wrong HOUSE, and a set can need an outside

- Twelve vol 7 scenes on Tem's Oregon cabin porch were shot on the
  Millers' Texas back porch (`miller_back_porch`), the nearest preset
  with "porch" in its name. Check a preset against the chapter's
  geography as well as its room noun: whose house, which state, and
  which volume's cast stands there. Find the borrowed presets by listing
  each preset's chapters by volume. A preset used across volumes that
  never share a location is the tell.
- A locale can have NO outside: the cabin was walls with a flat lid on
  nothing. Before a porch, a stoop or a yard can be built, the building
  needs a roof, a foundation (and so a ground lower than its floor),
  exterior faces and a clearing with an edge. Build the exterior on the
  interior's set and give it its own preset with `__<preset>` markers
  (Background3D.find_shot_marker). Otherwise the plain interior markers
  cut every porch scene's establish rotation and closeups back inside.

### 2026-10-08 · read the chapter before the builder: a room can be the wrong room

- caldwell_radio_room_night was a broadcast booth with an ON AIR sign. Ch5
  says it is a grandmother's upstairs BEDROOM with a shortwave and a Morse
  key. Every detail pass since had dressed the wrong room. The porch was a
  walled room. A locale's first check, before any detail: who uses it,
  what floor it is on, what the prose says is in it (`grep` the scene
  JSONs for the locale id and read every line with a room noun).
- Template fingerprints show only on a contact sheet: the same three
  posters, the same potted plant in the same south-west corner, room
  after room. Fix them in the SHARED helper with a deterministic variety
  (`kind=` or a hash of the prefix), not room by room.

### 2026-10-07 · a department reads by ITS goods; a case is never generic stock

- The grocery's dairy case was the beverage kit (six-packs and cans
  under a DAIRY sign); its meat case was twelve red slabs. A
  department reads by what only it sells: milk by the jug and the cap
  colour code, half-gallons by the gable, eggs by the grey pulp; meat by
  the fat rim on a steak, the bone on a chop, the twine on a roast, the
  parsley line between trays and the price tag on its pick. Add the
  department's KINDS to the merch grammar and a plan, then let the case
  helper take `stock=` — never hand-stock one case.
- Shelf talkers are what make a lane read as a supermarket lane at
  distance: flags out of the price strip, face-on to the walker.

### 2026-10-07 · a cut window frames a few degrees: size the outside from the marker, not the plan

- From a booth marker 5 m back at eye height, a 1.3 m window spans
  about −9° to +6°. The Missing Link's 5.2 m treeline at 14 m filled
  ALL of it: rays out of the cut glass hit trees in ambient light,
  and the window read black even with a day sky behind. Put the far
  band where its top sits below the window's upper sightline (here a
  field and a 3 m treeline at 34 m): the top third of the pane is sky.
  Check by raycasting from the marker through the pane (bpy
  scene.ray_cast after running the builder in-process) before
  rendering.
- A window can only be cut once you have checked what the builder
  already puts outside: four of batch 2's rooms (cosmic comics, Finn,
  the Missing Link, the Salty Tome) had a D5 outside behind a SOLID
  wall. Cut the wall and keep theirs; don't add a second view.

### 2026-10-07 · stock reads by PACKAGING; a kit defect is fixed in the kit

- Solid saturated blocks on a shelf read as toys at any count. A shelf
  reads by its packaging grammar — a bag's band and crimp, a tray of
  bars, a can's label, a bottle's neck, a box's panel — in brand tints
  with one band colour, faced in rows of one product per section the
  way stores face them. `_props/merch.py` holds it; use `stock_gondola`
  for any aisle and `merch_section` for any single shelf.
- The same defect lived in a shared kit AND a vendored copy (the Kwik
  Stop's). Fix it in the kit, then grep the builders for the copy —
  `SNACK_TINTS[` finds every block-stocking loop left.
- Fixing a support can unmask a FLOAT: the aisle's fins had been the
  "support" under a produce stand's tiers and scale. When an old
  fixture changes shape, re-run support_audit on its neighbours.
- Thousands of packages are thousands of draw calls: join each
  fixture's stock into one mesh at export (`join_stock`) and keep the
  packages sharp-edged.
- A STORE IS WALKED. Lay fixtures out by the lanes between them, not
  by their footprints: ≥ 0.90 m between any two fixtures that are not one
  piece (1.1-1.4 m between gondolas reads as a real aisle), an endcap ON
  its aisle's end or in open floor with a metre round it, never a
  diagonal half-metre off a corner. `walkway_audit.py` measures it; the
  user saw "shelves blocking shelves" the first time the stock read as
  real — dense, legible stock exposes a cramped plan that blocks hid.
- A CASE IS OPENED. A reach-in cooler, a freezer, a display case needs
  0.9 m of floor in front of its doors — the swing and the person in it —
  and a lane measure between fixtures does not see that floor (the Kwik
  Stop's ice-cream chest sat 0.70 m in front of the glass doors and
  passed). `case_access_audit.py` checks it. When a gate is named by a
  list of fixture names, a fixture missing from the list is invisible to
  it: add the islands.
- BUILD BIG (the user, 2026-10-07: "Backgrounds always felt small and
  claustrophobic"). Size from the prose and the real place, then err
  larger. A supermarket is 25-40 m deep with 2-3 m between departments;
  a family kitchen opens onto the next room. When a gate says cramped,
  the first question is "is the ROOM too small?", not "which shelf do I
  shave?". Big stores need `lean=True` stock and the axis='Y' gondola.

### 2026-10-03 · a home is ROOMS, not a box with furniture in it (the Roberts house)

- The Deck, on the Lovers' domicile after a bones pass AND a proof-of-
  life pass: "still looking wrong … I want it to feel cozy, brimming
  with detail. Photos, and collections and comfy furniture and book
  shelves and lived in spaces, not antiseptic and sterile … a foyer, a
  living room, a dining room/kitchen, I want to have character." Two
  passes of props on an 8×6 box were still a box. Character comes from
  PLAN first: interior walls that make a foyer (walls either side of
  the front door, a cased opening north), a living room with its own
  paint, a dining room with a wainscot — and THEN each room's furniture
  and its collections. build_house_rooms_2026_10 is the model.
- What each room needs to read as itself: FOYER — the mat and the boots,
  the hall table, a bench with coats on hooks, a mirror, a ceiling
  fixture. LIVING — a window over the sofa, the sofa with a quilt and
  a throw pillow, an armchair with a throw, a coffee table with a book
  stack and a mug and the reading glasses, a rug with a border, a
  BOOKCASE with books of fourteen thicknesses and a collection among
  them (shells, sea glass, pinecones, a framed photo), a gallery wall
  of five mismatched frames, a floor lamp, a side table with a lamp.
  DINING — a table for four with chairs that do not match, a pendant
  over it, a rug, a HUTCH with the plates standing and the preserves in
  three colours, a sideboard under the window with standing frames and
  the garden's flowers in a jar and a bowl of fruit, cookbooks on a
  shelf, a wainscot and a chair rail. Every one of these is a box, a
  cylinder or a lathe; `_wall_frame`, `_book_row`, `_bookcase` make
  them cheap.
- Each fixture gets its practical in the tscn (the floor lamp, the side
  lamp, the pendant, the foyer's fixture) — a lamp with no light is a
  prop, a lamp with a light is a room.
- A sink is a basin CUT INTO the counter: four strips of counter round
  a hole, a steel floor and four walls 18 cm down, the base cabinet
  stopping under the floor. A white block standing on the counter with
  the faucet on its room side read as "sink on backwards".
- The same pass on three apartments the same day (Montreal, New
  Orleans, Elicia's): read the chapter for its NOUNS first, then build
  every one of them — a "cluttered archive of selves" is posters AND
  torn pages AND ziggurats on every surface; a "dumpster fire" is
  empties AND the pizza box AND clothes on the floor AND the duffel; a
  "ruined command center" is dead monitors AND the story-map
  whiteboard AND the prints she never hung. Twenty to thirty objects a
  room, each named in the prose or following from it.
- `make_tube` polylines are boxed WHOLE by the overlap audit: a cable
  that runs along a table and drops to the floor "hits" the stretcher
  under the table. Split it where it leaves the table.
- The audits catch what the eye forgives at montage size: frames
  standing 3–4 cm off their shelf, a switch floating off a thinner
  interior wall, a faucet handle not reaching its pipe, a soap bottle
  left over the new hole. Run support_audit after every density pass.

### 2026-10-02 · the Roberts kitchen · bones before props, and the lane of the camera

- The Deck: "the lovers domicile needs to feel domestic and lived in,
  proof of life, not a sterile empty thing." The D4 pass went in first
  (Philip under the sink mid-repair, two of everything drying, the
  returned casserole, breakfast interrupted, boots and gloves and the
  trowel at the door, the basil on the sill, her loom, the laundry, the
  crumple by the bin, the lane door → island → sink, TWO mug rings) —
  and the room still read as a cream box. The BONES were missing: a
  sink, a stove and a fridge standing apart on bare wall, no counters
  between them, no uppers, no backsplash, no window over the sink. A
  kitchen is its RUNS. Props cannot carry a room whose architecture
  says nobody built it. Run D3-bones before D4 on any locale that
  was placed from a template.
- WALL FACE ≠ WALL LINE. make_wall builds 20 cm thick on the line; the
  first backsplash and window sat inside the wall, invisible. Anchor
  wall-mounted things at ROOM_D − 0.10 (and check the locale's own
  earlier fixes: this file had learned it twice already, per window).
- A locale's establishing camera is PART of its set dressing. The old
  vantage (SE corner, across the island) put every bit of life out of
  frame; from inside the front door looking north, the chapter's
  geography — island, sink, window, loom — is one wide. Re-vantage
  BEFORE judging a props pass, or you will add props the camera never
  sees.
- The doorway (D5): the front door was a 2.2 m hole onto the void —
  `shot_insert_door` stared at nothing. The prose had the whole
  exterior: the screen door (a lattice of fine bars — it casts the
  grid of light), the porch under its eave, three steps, the gravel
  drive, the wagon at the curb, trees past it. The gates then taught
  two rules: a solid door LEAF anywhere near a doorway must have both
  sides of its swing clear (hall table, boots and even a window frame
  count), and a locale's background colour is the sky behind every
  window and open door — a dark interior brown reads as night outside.
- `TripPaintTest --marker <name>` shoots from a [shot:] marker through
  the real stack: judge inserts there, not from the sheet alone.
- Elicia's bungalow: the dresser hugged the bed's foot with its drawers
  14 cm from the mid-wall ("the wardrobe/drawer at the foot of the bed
  can't open"). Every container must have its open side on open floor;
  check this with the room's walls, not the furniture alone.

### 2026-08-19 · WEAR HAS AN AGE — the cabin's two inhabitants

- First full wear-personality pass (cabin_interior, the "land of
  milk and honey" heart). The finding that generalizes: **wear is
  not one layer, it is a TIMELINE, and the difference between two
  ages of wear is itself story.** Olaf lived here from '79: his
  wear is decades — the door→table→kitchen→stove path cut dark
  and wide, the Sunday carving spot scraped PALE by chair legs
  with a shaving crescent no broom ever fully got, the kettle's
  ring on the stove top, the flame-mark iron's scorch where it
  was always set down, the latch-hand patch, three ladder rungs
  worn at the grab line, the reader's un-faded rectangle on a
  shelf otherwise darkened since '46. Tem's vigil is WEEKS: a
  faint NARROW path to the chair beside the daybed and one mug
  ring. New wear is narrower and closer to the floor's own tone;
  old wear is wide, dark, or scraped pale. A visitor should be
  able to date the household from the floor alone.
- **The Lovers wear IN PAIRS** (pass 8, closing the arcana set):
  two knee-dents close together on the front kneeler, a narrow
  aisle walked slow and in step, rice ground into the threshold
  seams that no broom ever beats the next wedding to, the bell
  rope hand-dark at one height (rung once after each vow), the
  statue's foot rubbed bright by thumbs, and TWO wax colors at
  the altar's candle stations — two households' candles, burned
  down together. The eight-personality wear vocabulary is now:
  age (decades/weeks on one floor), width (family/alone), the
  material inversions (wood darkens, dust clears, wax dulls),
  both-ages-one-spot, the absence, appetite, the architect, and
  the pair. New locales should pick their personality FIRST and
  let it choose the marks.
- **Appetite vs. measure, and the architect's wear** (passes 6-7):
  Daigle's is the anti-Mixing-Glass — RINGS ON RINGS on the bar
  top, cigarette scallops, the dance patch worn to pale wood with
  a dark watchers' rim, and the belly lane running the bar's WHOLE
  length because at the Devil's everybody bellies up. The casino
  inverted the question a different way: its carpet lanes are the
  ARCHITECT'S wear — the house routes you, door → wheel → slots →
  cage, planned before any foot took it — with the users' tells on
  top (the rail bright only at the wheel end; the lucky third
  slot's floor worn double, and it is never lucky; the cage sill
  pale mid-span where forty years of chips slide under the bars).
  Ask WHO designed the traffic before asking whose feet took it.
- **Sometimes the absence is the wear** (Mixing Glass, pass 5):
  a bar kept in Temperance's measure has NO spill rings — copper
  that polishes bright in the nightly wipe-arcs, pale reach-wear
  under only the five working bottles, dust intact on the top
  shelf — and exactly ONE water-glass ring at the south end of
  the west arm, hers, because the one glass she doesn't measure
  is her own. Wear passes should ask what the keeper REFUSES to
  let happen, then break the refusal exactly once, meaningfully.
- **Waxed floors dull, they don't darken** (asylum ward, wear
  pass 4): institutional linoleum's traffic lane reads PALER and
  flatter than the sheen around it — the third material inversion
  (wood darkens underfoot, dust clears pale, wax dulls pale). The
  ward also carried the game's deepest single lane — nurses walk
  miles, station to every bay — with the gurney's two rubber
  wheel-lines over it and one swerve where it always misses the
  radiator. Vigil wear is OBJECT-anchored: four chair-foot marks
  that stay when the chair is carried back each morning, the
  hand patch on the bed rail near the head.
- **A renovation floor wears BACKWARDS** (ember warehouse D2):
  concrete dust settles everywhere, so the traffic lanes are the
  PALE-CLEAN part — boots clear the dust where the work moves,
  and the corners nobody works go gray. Plus the vocabulary that
  came with it: sawdust halo around the lumber, mortar dust
  around the brick pallet, the roll gate's rain band with two
  finger stains reaching in, damp-rise on old brick bases, and
  the GHOST WALL — a pale stripe across the slab where a
  demolished partition stood for decades. Ask what the surface
  was DOING before the story arrived.
- The triptych completed same day (Lena's three-years-alone, the
  Millers' family kitchen): a family walks WIDE where one person
  walks narrow; crowding too new to mark a floor shows in OBJECTS
  (a flattened cushion, a folded floor bed); and the strongest
  single wear mark so far is Mike's chair at the Miller table —
  his years worn PALE, and inside that patch one small NEW dark
  crescent, because "since June she has been sitting in Mike's
  chair." Both ages, one spot, no words. ALSO: read the builder's
  own docstrings before placing — the first draft of the chair
  stains used tx=0.0 against a table at tx=0.5 and missed every
  chair by half a meter.
- Vocabulary that carried the pass: worn-PALE for chair-scrape
  (wear lightens wood), worn-DARK for foot traffic (grime
  darkens), scorch rings as habit (one kettle ring from decades,
  one mug ring from weeks), and the negative-space wear of an
  object that never moves (the reader's shadow).
- Mechanical: the detail helpers import at FUNCTION scope in this
  file — a module-scope replace landed a column-0 import inside
  another function's body and broke the build until parsed. Match
  the file's import style before inserting.



### 2026-08-12 · HERO PROPS: build the thing the prose points at

- **`shot_marker_audit.py --props` measures the gap nothing else
  could see**: a chapter cues `[shot:insert x]`, and no builder in
  that locale emits anything named like `x`. 242 such cues across
  191 locale/object pairs on the first run.
- **Not every one is an art gap** — read the prose before modeling.
  vol7's `insert tide_pool` fires on cabin_road because Finn is
  playing a GAME with a tide pool in it; "douglas" and "coach_dale"
  are people; "prints" and "smear" are marks, not objects. The
  director's substitute/hold-wide fallback is the right answer for
  those. Model the ones that belong in the SET.
- **Built this pass, all from what the prose actually says:**
  Olaf's two carved bowls (21 cues — the volume's central image,
  same grain, same spiral, the flame-mark on the base); the
  Henderson pot roast (a MODEL CHAPTER — the dutch oven with its
  lid OFF, leaning, because that is what "she made it tonight"
  looks like); Lena's easel and half-finished board (she is the
  volume's artist and her apartment held none of her work — paint
  tubes stacked on the floor where a working painter keeps them,
  not in a tidy box); the eviction notice taped to Elicia's door
  (the detail that carries it is the SECOND strip of tape and the
  pale ghost where the lease renewal used to hang).
- **The test for a hero prop: name the one detail that proves the
  sentence.** Lid off, not lid on. Two strips of tape, not one.
  Paint on the floor, not in a box. Without that detail it is set
  dressing; with it, it is the shot the chapter asked for.



### 2026-08-03 · founding · first D2+D3 passes
Applied to pit_stop_interior + chillwave_interior (the freshest
re-themes) as proof of method, alongside Highway 9 draft 2 (action
dressing). What worked / broke goes here after Deck review.

### TEMPLATE for next session
### YYYY-MM-DD · <area> · <pass run>
- What was added, what read well on Deck, what to do differently.
