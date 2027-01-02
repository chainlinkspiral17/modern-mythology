# Gauntlet Design Playbook

Lessons for authoring TAROT GAUNTLET scenarios · the setup JSON,
the visitor casts, the win/loss conditions, the inertia curves.

Companion playbook to `_3D_MODELING_PLAYBOOK.md` (locale build) and
`_LIMINAL_PLAYBOOK.md` (station/threshold tagging). This playbook is
about **the scenario-level design work** · what happens inside one
`setup_<scenario_name>.json` and its visitors.

Read this before authoring any new gauntlet scenario. The Wave-2
28-scenario batch (2026-07-01) was the crucible for these rules.

## Core rules

### The three-scenario floor per arcana

Every arcana MUST ship with at least three scenarios: the canonical
(medium difficulty) + one easier bookend + one harder bookend. The
easier bookend gives new players a way in; the harder one gives
returning players a reason to come back. Wave-1 shipped this from the
start; Wave-2 shipped with 1 each and got expanded to 3 in the
2026-07-01 arc.

### scenario_visitors live inline on the setup file, not on visitors.json

The engine loader reads `_setup.get("scenario_visitors", [])` as an
inline array on the setup JSON. Do NOT try to put a scenario-scoped
visitor pool in `visitors.json` under a `scenario_visitors` key ·
that key exists nowhere the engine reads. Two authoring reasons this
is right:

1. **Colocation**: the visitor's role in the scenario (schedule,
   arrival space, tutorial note) is meaningful only in context of
   that specific setup. Splitting it forces cross-file lookup during
   authoring and playtest.
2. **canonical visitors.json stays small**: the visitors that appear
   across scenarios (the_dog_in_the_field, the_auctioneer, Pearl,
   Erica, Lou, Maddox, etc.) live in visitors.json; the one-off
   scenario cast lives inline.

Structure: `scenario_visitors` is an array of visitor objects with
the same schema as `visitors` entries in visitors.json. Fields:
`id`, `name`, `as_hand_id` (or null), `arrival` (`{kind, turn/pos,
from, to}`), `lore_token`, `lore_text`, `accent` (hex color),
`placeholder_name` (optional), `pre_arrival_hints` (optional array),
`mood`, `tutorial_note`, `steps` (`{greet, listen, deliver,
sit_with}`).

### The one-easy + one-hard bookend pattern

The two new scenarios per arcana in the Wave-2 expansion followed
this shape:

- **Easier**: earlier or later in the timeline than the canonical.
  Same location, same hand. Smaller cast (3-4 scenario_visitors).
  Lower `inertia_per_turn`, lower `tension_max`, shorter
  `max_turns` (8-10). Win condition is a couple of gentle-yet-real
  gestures; loss condition is one obvious mistake.
- **Harder**: adjacent to the canonical but under more pressure ·
  emergency, deadline, unexpected arrival, or (most powerfully) a
  reversal that forces the character to sit in a role they're not
  ready for. Larger cast (5-6 scenario_visitors). Higher starting
  inertia. Tighter `tension_max`. Longer `max_turns` (12-16). Three
  or four specific loss conditions instead of two.

**Difficulty in gauntlet is not health-bar difficulty · it's
role-difficulty.** The hard scenario is hard because the character
is being asked to do something harder emotionally or professionally,
not because the enemies are stronger.

### Time-of-day is the primary difficulty axis

Every gauntlet scenario is anchored to a specific hour and minute
(e.g. "6:14 AM early November" · "11:48 PM mid-August squall"). The
time-of-day IS the difficulty:

- **Dawn**: gentler. The world hasn't woken up. Fewer witnesses.
- **Mid-morning**: setup/handoff work. Public but forgiving.
- **Afternoon**: canonical for reflection/ceremony scenarios.
- **Dusk/early evening**: liminal · the canonical hour for the
  canonical scenario.
- **Late night**: hardest. Crisis, decompression, or vigil.
- **Post-midnight into pre-dawn**: hardest of all · the vigil that
  has become the room.

When picking a time for a new scenario, pick the hour first · the
rest of the scenario shape follows.

### Loss conditions should be specific and named, not vague pins

Bad: `loss: sanity_max: 12` alone. That's fine as a fallback but it
doesn't teach the player anything about the scenario's actual
question.

Good: `loss_conditions: {sanity_max: 12, chair_righted_first_night:
true, mother_call_missed: true, stayed_past_three_am: true}`. Each
of the three named losses corresponds to a specific choice the
scenario is testing. When the player triggers it, they know exactly
what they did wrong and why. The scenario TEACHES through its loss
conditions.

Every hardest-tier scenario should have 3-4 named loss conditions.
Every easy-tier scenario should have 1-2.

### The win-condition trio: mechanical + relational + restraint

Well-shaped gauntlet win conditions consistently have three parts:

1. **Mechanical**: a specific action taken (feed all tanks, sign
   the closing sheet, plant the sapling, pull the block).
2. **Relational**: a specific visitor connected via a specific
   action verb (SHORT REST with X, STAND GROUND with Y).
3. **Restraint**: a specific thing NOT done (didn't right the chair,
   didn't answer the age question, didn't apologize for closing,
   didn't double-check).

The restraint condition is usually where the arcana's actual lesson
lives. Wave-1 sometimes forgot the restraint condition; Wave-2 leans
on it hard.

### The scenario_visitor "connection through" pattern

Every scenario_visitor needs a `tutorial_note` that specifies THE
ONE ACTION VERB that connects them plus WHY. Example patterns:

- "Marisol connects through SHORT REST at back_room_door · the
  gesture is greeting her with the standard AA welcome as she
  arrives, giving her a Big Book and a meeting card, letting her sit
  closest to the door."

- "Cordelia connects through GARNISH at the bar_stool_w · the
  gesture is having her Negroni ready before she sits down."

- "Wilfred connects through STAND GROUND at the graveside · the
  gesture is walking the perimeter of the open grave at the right
  pace, which signals to him that you're doing the rite right."

The verb + location + gesture triple is the entire tutorial note.
Don't add more. Players learn what to do by reading it once at
scenario start; long tutorial notes get skipped.

### Named characters are more powerful than abstract archetypes

Wave-1 sometimes used "the auctioneer" or "the widow" · placeholder
naming that could be filled in at scenario time. Wave-2 gave every
visitor a specific first-name-plus-last-name plus an age. The named
characters land harder because the player carries them across
scenarios · Marcelle Bernard (Simon's mother) shows up in three
different Hanged Man scenarios and her personhood carries across.

Rule: every scenario_visitor gets a name. Every name has to sound
like it belongs to the parish (French-Louisianian, some Spanish,
some Anglo, some German-Alsatian, some Vietnamese for the
second-generation immigrants, some Zydeco-family names).

### The "hand" field can be a placeholder · use it

Wave-2 setup files use hand IDs like `tbd_devil` or `the_ensemble`
that don't have JSON files behind them · the engine falls back to
a placeholder character. This is fine and productive · it lets the
scenario ship before its hand's specific mechanical language is
finalized. Do NOT block a scenario on the hand being fully authored;
ship the scenario, note the hand as tbd, and finalize the hand later
when three scenarios have been played and the hand's role is clear.

### One arrival-space per visitor · reuse the location's canonical spaces

Every `arrival.pos` (or `arrival.to`) MUST be a space that exists in
the location JSON. Don't invent new spaces per scenario. If your
scenario needs a new space, add it to the location's json first,
then reference it. This is the same invariant as CommunityPlanned
BBS thread IDs: schema before content.

## Recent lessons

### 2027-01-01 (night) · A NIGHT IS A ONE-ACT PLAY · The Blackout, draft 1

Andy, after four nights in the room: "the gauntlet feels too samey", "too rote and predicable", "the timing feels too short",
"More to see, do, and consider", "I want each to feel like a living one act play." All four were the same escape: find the thing,
be seen by so many, reach a door. So a night now has its own rules file. `"rules": "play"` in its JSON hands it to
`PlayNight.gd` (rules), `RoomPlay.gd` (the room), `PlayHud.gd` (the pad), `RoomDark.gd` (the dark) and `PlayThings.gd` (plates, pans, slips).
Nights without that line play as before.

- **Ask one question per night, and make everything answer it.** The Blackout asks who put the lights out, and then what you will do with
  knowing. Dinner is where you learn what each of them orders, fears and hides, so the dark has something to work with.
- **Something different each time, decided before the curtain.** Five of six come; one did it, one was also up, one is being looked for, and
  whoever is outside means well or doesn't. Each leaves evidence (what Hector saw, what was heard go past, what is on the breaker). A careful
  evening can work it out; guessing can't.
- **No turns and no breaths: minutes.** Everything costs about one. The room goes on without you, and people talk to each other whether or not
  you stop to listen.
- **Dinner comes in waves.** (Andy: "greet, take order, deliver order in waves, if they order a lot of food".) Order, hand it to Hector, he cooks it,
  carries it over and slides it along to you; three things in two hands.
- **Inertia isn't a clock.** (Andy: it "maybe shouldn't always be a negative effect every turn".) It holds by itself; cold food, wrong bills and
  a brush-off raise it, really talking to somebody lowers it, and what the room does by itself may go either way.
- **The bill is a thing, not a button.** (Andy, all of it.) Printed only once somebody has ordered, true as of then, out of date if they order more,
  printed again if you like, and you can hand over the wrong one. Nobody warns you, but the slip can be read on your pad first. Each person takes
  an early or a wrong one in their own way, and a regular leaves cash and goes.
- **Nothing carries over but the card.** (Andy: "There doesn't need to be persistence.")
- **Endings are about what you decided**, not whether you got out: who you named, who you covered for, whom you let in. Some are neither won nor lost.
- **The paint has its lamps in it.** So the dark is laid over the finished picture (RoomDark.gd): every painted lamp is listed in
  `room_diner.json` under `play.glows` and goes out with the power, and only what a flame or the flashlight reaches comes back.
  People and plates are drawn after the paint, so each needs its `solid()` body or the dark takes them for the wall behind them.
- **Measure with `tools/gauntlet/play_bot.gd`** (careful, waiter, lost). Aim: careful wins about two thirds, never paying attention wins none.

### 2027-01-01 · THE ROOM: the gauntlet rebuilt from inside the diner, draft 1

Andy: "a rebuilt tarot gauntlet starting with the diner and using the newest assets … a streamlined and playable version of the
game with a FPS view, able to look around the fixed perspectives depending on the locale, with clear and and minimal UI to allow
for choices. Easy first scenario should be a guided tutorial showing how the systems work for a few turns, then letting the
players finish it. Any subsequent restarts will start fresh without the tutorial unless selected."

The older board (TarotGauntletGame) stays as it is beside it. Where the new one lives:

- `scripts/gauntlet/RoomNight.gd`: the rules, with no picture. `tools/gauntlet/night_bot.gd` plays 1,200 nights of it in a minute;
  run it after changing a number. Aim for the easy night: careful always gets out, plain about two in three, random never.
- `resources/games/gauntlet_room/the_leap.json` (a scenario: numbers, people, things, what the room does, cards, the guide) and
  `room_diner.json` (a room: where one stands, how far one can look, the ways walked, where people come from and sit).
- `scripts/gauntlet/GauntletRoom.gd` (the eye, hands on the controls, what each event looks like), `RoomHud.gd` (all that is drawn
  flat), `RoomSigns.gd` (what the room does, in the room), `FaithDog.gd`.
- `resources/scenes/gauntlet/gauntlet_the_leap.json`: every line, in a scene's shape, so the Voice Studio reads it (1d).

What holds:

- **One sentence a turn.** Three breaths; walking anywhere is one, doing anything is one; the room shows its next move and where;
  going there and putting it right is one; then inertia goes up by one. Whatever could not be said in that sentence went: dice,
  buying cards, sanity, the map, the log, the order queue, the turn limit. Threats became "what the room shows", the turn limit
  became inertia, greet / listen / deliver / sit with became coffee and a true word.
- **The room is the interface.** The grill smokes, the pane fogs, headlights come up, the tube ticks. The corner holds only a
  clock, the breaths and six small marks. A label shows for the one thing looked at.
- **The guide locks nothing away**: it only waits for the step it asked for, two turns long, and hands over in mid-night. A start
  after the first is plain; both are on the title, the rest page and the end page.
- **A person still on the way over is acted on by a dip of the lights**, never at the far end of the room.
- **An ending needs somewhere to end.** The vestibule past the front door was never painted. The way out dips and comes up on the
  dock, looking back at the lit boat with Faith at one's side. Only the view back at the boat is painted: keep the eye on it.
- **Nothing is faked**: every mark sits on a thing of the real set; the props and the dog are models.

- **A step of the guide stays until it is done**, says what to do and with which button, and an arrow points at it, up and down
  too (Andy, after playing: "tutorial zipping by, it should remain visible for players", "all the controls should be available
  with a mouse or joystick"). Nothing needs a key.

**The front page** (`RoomFront.gd`, `FrontTable.gd`, `Deck.gd`, `nights.json`): the 22 major arcana lie on the diner's counter, one
collected by winning any game of that card. `Deck.gd` is the one place a card's face comes from: a painted picture in
`assets/tarot/deck/ID.png` replaces the drawn one in every game at once. A new night is one line in `nights.json`.

**The second night, Full House** (`full_house.json`, `gauntlet_full_house.json`): twice as long, and the length is people, not turns.
Six come and go at their own hours, five have to have seen you, and there is not enough of you. What it adds to the first night,
each switched on by a word in the scenario and each shown by the room:

- some want a plate, not a coffee, and plates come from the other end of the room; one can carry one of each;
- whoever has seen you puts right what the room does at their own table, as long as they stay: so the order you see people in
  is the order the room gets easier in;
- from turn three the room does two things at once, in two places;
- somebody who leaves without having seen you costs one inertia;
- what you carry out is a choice of three, two of which only exist once their owner has seen you.

Aim for a medium night: careful nine in ten, plain about half, random never, nine turns or so. What both nights say is said in one
script (`"also"`), so nothing is recorded twice. The same person can have another seat on another night (`"place"`), and people who are
not in the novel's diner are fetched only on a night that has them (`"guests"` in the room).

**The third night, The Split Shift** (`split_shift.json`, `"words"` in the scenario; Andy, 2027-01-01: "Set them at night"): three people
who need a word from each other and won't cross the floor, and you carry it. Nobody has to be brought anything; a coffee only keeps them
longer. Two things at once is as much as one can keep straight, each answer is the next thing to carry, and what the room does can drive
the last one out of your head, so that it has to be asked for again. What one carries stands over the breaths, where the coffee stands.
About eight turns; careful nine in ten, plain about half.

**The fourth night, The Rush** (`the_rush.json`, `"orders"`): a plate is somebody's. Taking the order is the talk, the kitchen has it up
the turn after, it stays hot for three turns on the counter or in your hands, and then it goes back and costs one inertia. Two hands,
coffee included. Somebody who has ordered waits longer, so taking an order is also how one keeps people. The grill, left alone, sends
back everything that stands ready. About eleven turns; careful better than nine in ten, plain about one in four: the first hard one.

Each night adds one idea, says it in its three opening lines, and has no guide. Keep to that.

Next: Andy's notes from playing; John's own hands; a face that speaks for the patron; the nights after this one; then another room.


### 2026-12-23 (later) · the rooms and faces come from the visual novel

- **Andy's call:** "Use the most up to date versions of scenes and
  backgrounds from the visual novel" and "Portraits should be the 3D,
  using the style of the visual novel as well."
- **Rooms load through the VN's Background3D.** Where the VN has a preset
  for the place (`_LOCATION_VN_PRESET`: diner, cathedral_interior,
  bungalow_interior, riverboat_interior, chapel_exterior, carnival_lot,
  courthouse_chamber, parish_cemetery, simon_apartment), the gauntlet
  loads that preset, with its env, lights and post stack. Other rooms go
  through `Background3D.load_spec()` with their own scene, so they still
  get the VN's passes. The per-space `fp_cameras` retarget the same
  camera. Fix a room's look in its VN preset, not in the gauntlet.
- **Faces are VN portraits.** `GauntletPortraits.gd` renders each model
  once per session with the VN's Portrait3D (one alive at a time) and
  paints it into the texture the 2D face already fills; headless runs
  keep the 2D face. `GauntletCastSlots.gd` stands up to two people at your
  space as live Portrait3D busts over the room, the way the VN stages a
  scene. A visitor with no model keeps their 2D face.
- **Medium is tightened a little (Andy's call):** the bot now peaks near
  45% on medium, 31% on easy and 59% on hard.

### 2026-12-23 · the bot plays to win, and "hard" gets measured

- **The bot is the difficulty gauge.** `GauntletPlaytest --runs 3 --seed 1`
  now values cards by what their effects do (win conditions, deadlines,
  relief) and walks toward what's worth doing, so it wins most runs. Read
  its per-scenario "peak %" (how close a loss stat came to its max):
  under about 30% on a hard scenario means it's hard in name only. After
  this pass, hard scenarios peak at 72 to 92%.
- **`inertia_thresholds[].tick_per_turn` and `effects` do nothing.** Only
  `starting_state.inertia_per_turn` ticks. When free (0 Time) relief cards
  exist, the tick must roughly match the relief a turn can buy.
- **Don't run the bot and a route for one scenario at once:** a route can
  resume the bot's mid-run save from the shared user:// folder.
- **Every space needs its own camera,** including setup-added spaces
  (`scenario_spaces_additions`). The engine borrows a neighbour's and logs
  "no camera for" when one is missing.
- **Engine fixes this pass:** SIT WITH ends the phase through planning;
  step cards land on the visitor whose next step matches; step chains
  connect at 4/4; requirement kinds `turn_at_least` and `any_of`; the
  CLOCK line shows beats a card in hand waits on; threats.json is optional.

### 2026-12-23 · screen review · five routes played on screen, frame by frame

Five hand routes (THE LEAP, THE TASTING, THE SUPPLY SKIFF, THE LAST
SUNDAY, THE MATINEE SHIFT) replayed in the 3D view with a picture after
every command, read the way a first-time player reads them.

- **Take play-test pictures with a private user dir.** Godot's `user://`
  is shared by every process on the machine; a helper's bot wrote a
  mid-run save that a screenshot run resumed (THE TASTING started in
  DRIFT). Run picture passes with `XDG_DATA_HOME` set to a temp copy.
- **A RichTextLabel needs all four sizes.** Overriding only
  `normal_font_size` left `[b]` and `[i]` at 16 px, so every bold card
  name in VISITORS wrapped its row. `_rt_sizes(rt, n)` sets them together.
- **The coach lives bottom-left, above the LOG.** Centred under the top
  bar it hid the TURN / PLANNING banner and pushed toasts over the room.
  Banners and toasts own the top centre; the coach follows the dock.
- **Name things the way this run names them.** The goal said "inertia"
  where the top bar said Tilt or Loneliness; toasts said "next:
  DELIVER" on a riverboat with no DELIVER card; the Gravity popup said
  `the_kid_at_the_glass`. Use `_inertia_name()`, `_step_card_title(i)`
  and `_fx_visitor()` / `_fx_space()` in anything a player reads.
- **The whole hand fits.** Tiles shrink (96 → 62 px) to show every card;
  a long word drops the title's size instead of splitting mid-word.
- **A space without a camera borrows its neighbour's.** A setup-added
  space with no `fp_cameras` entry used to drop the run to the top-down
  map for that step; it now looks from an adjacent space and logs
  "no camera for X". Still give the space its own camera.

### 2026-12-22 (later) · middle pace, cameras per space, faces in the room

- **Andy's pace call:** an average run should win near the middle of its
  clock. Route win turn targets: easy about 50% of `max_turns`, medium
  60%, hard 70%, within one turn. A route that can win on turn 2 or
  needs the very last turn is a pacing bug.
- **Slow a scenario with story beats, not padding.** Move an arrival to
  the turn its clock time names, split one card into steps a turn apart
  ("lace the reel, then start the take-up"), or gate a card on an
  `after_flag` beat. Check every deadline's `by_turn` against the clock
  the setup states (start time plus minutes a turn).
- **Basic cards rest a turn.** A rite that must run every turn needs its
  own starter card, not a FOCUS override.
- **Majors need their own way to win.** Chapter-0 arcana are left out of
  STEP THROUGH, so each needs a LEAP card in the starting hand and a
  connect chain that works wherever the visitor stands. Gravity decks
  must use the key `"cards"` (three used `"deck"` and dealt nothing), and
  room-specific starter cards need `available_in_locations`. All 86
  scenarios with a finished setup now have a winning route.
- **Things don't walk.** Mark phones, letters, objects and moments
  `"stationary": true`; they don't drift and get no figure in the room.
- **Cameras come from data.** Each location JSON has `fp_cameras`
  (`{space: {pos, look_at, fov}}`, Blender Z-up coordinates) for every
  space, including spaces a setup adds. Aim so the subject sits left of
  x≈900 and above y≈520 at 1280×720, clear of the HUD panels. Check with
  `GauntletPlaytest --camera-tour arcana/id --hud off`; contact sheets
  live in the project files under gauntlet-playtest/cameras/.
- **`visitor_schedule` turn 1 means turn 1** (fixed 2026-12-23; before
  that it showed on turn 2).
- **Andy's calls (2026-12-22, later):** signing early in THE CLEAR MORNING
  is a red choice that ends the run; unfinished scenarios carry
  `"hidden": true` and stay off the spread (old_lacombe,
  sanctuary_on_cursed_ground); hard majors are "beatable but hard": the
  route peaks at 8 to 9 of 10 Stagnation and doing nothing loses by
  turn 4 to 6. The playtest state line now prints Stagnation.
- **Open engine wishes from the pace pass:** a `turn_at_least`
  requirement, an "any of" requirement group, `advance_visitor_step`
  picking the visitor whose next step matches, and showing card-gating
  beats on the CLOCK line.

### 2026-12-22 · Andy's rule calls, and every named rule wired

- **Andy's calls (2026-12-22):** THE LEAP needs the LEAP (`"shift_end_wins":
  false`); SIT WITH ends the phase only when it connects; WALK, FOCUS,
  SEARCH and SHORT REST come back but rest a turn after use; room attention
  raising Inertia in major-arcana runs is the intended pressure.
- **Every scenario needs a way to connect each visitor.** Wave-2 arcana have
  no GREET/LISTEN/SIT WITH, and their visitors' `tutorial_note` named a
  card nobody had wired, so before this round no Wave-2 scenario could be
  won. Scenario cards now `mark_connection` the way each note says.
- **Scenario cards live in the setup.** `scenario_action_cards` (override an
  arcana card by id for one run) and `scenario_deadlines` (`by_turn`,
  `unless`, or `after_flag` + `turns`; a key that isn't a loss condition is
  a timed beat). Add them with `tools/json_append_keys.py` so the file keeps
  its layout.
- **Wrong choices are options, not trap cards.** A loss that is a choice
  sits in a `choose` beside the right answer; the engine draws it red and
  ends the run at once.
- **Gate on "visitor on my space", not a fixed space.** Unconnected
  visitors drift toward the room's attractors each turn, objects included.
- **Every scenario has a route.** `tools/gauntlet_routes/<arcana>_<id>.txt`
  wins it by hand with `--seed 1` (57 of them). Replay them all after a
  data or engine change; the bot is a smoke test, not a player.
- **Wave-2 wins at a door.** STEP THROUGH joins the hand once only the door
  is left; doors include the setup's `thresholds[]`. Holding out to the
  last turn still wins where `shift_end_wins` isn't false.


### 2026-12-21 · the second pass · pads, Inertia, and walking the intended route

- **Prove the intended win by hand.** The bot never won THE LEAP with a
  LEAP. `GauntletPlaytest --script FILE` plays a run from commands
  (`go`, `play`, `buy`, `pick`, `end`, `until action`) and prints the
  state after each; `tools/gauntlet_routes/fool_the_leap.txt` wins on
  turn 7 with `--seed 1`. Keep one route per scenario whose win needs a
  sequence, and replay it after a data change.
- **Count the walk to the door.** Each step is 1 Time and LEAP is 3; THE
  LEAP's nearest door from the counter is five steps, so the player
  walks one turn and leaps the next. The GOAL line now names the nearest
  door's distance. Price new thresholds and LEAP-type cards with that walk.
- **Godot 4.6's `ui_accept` has no joypad binding.** A never pressed a
  focused button anywhere until the gauntlet handled it in
  `_unhandled_input`. Any new surface that expects pad play needs the
  same, or a project-wide joypad event on `ui_accept`.
- **A loss the player can't see is a bug.** 59 of 140 major-arcana runs
  ended at Inertia 12 while the stat was hidden. Show any stat that has
  a loss condition, at least once it's above zero.
- **Consumed means gone.** A visitor the room consumed re-arrived each
  Upkeep. Arrival, drift and consume loops all skip `consumed`.


### 2026-12-20 · the first real play-test · what the data asked for and the engine never did

- **Play it before you trust it.** `tools/GauntletPlaytest.tscn` plays every
  scenario through the engine's own entry points (bot, not a strong
  player); `tools/audit_gauntlet_rules.py` checks every setup against the
  engine. Run both after authoring. The audit exits 1 on anything
  `broken`, unhandled or ignored; its `named_*_advisory` lists are backlog.
- **A kind the engine doesn't know is silent.** 214 card / Gravity effects
  logged "(unhandled effect)" and did nothing, and 174 card gates fell
  through `_check_requirement` to `return true` (cards playable anywhere).
  Wave 2 had invented its own vocabulary (`drain_sanity`, `spend_time`,
  `at_or_adjacent_to_pos`, `flag_set` …). Use a kind the engine handles,
  or add the handler in the same change.
- **Named conditions need a card that sets them.** A named win or loss
  key (`require_tab_settled`, `sat_on_the_stool`) is checked only when a
  card in the scenario can `set_flag` / `set_meta` / `increment_meta` that
  key (`require_X` ↔ flag `X`, `require_not_X` ↔ flag `X` false,
  `require_X_at_least: n` ↔ counter `X` ≥ n). Without one the key stays
  advisory, because enforcing it would make the scenario unwinnable.
  Wave 2 scenarios win only at end of shift (`_force_end_of_shift_check`):
  connections + inertia + these named keys.
- **Every added space needs an edge.** `scenario_spaces_additions` with
  no `scenario_adjacency_additions` made islands: six scenarios started the
  player on one. The engine now ties an edgeless added space to the
  room's start space; give it its real edges.
- **Tutorial tips are data.** `"tutorial": {"steps": [...]}` on a setup
  drives `GauntletCoach.gd` (THE LEAP has ten). Each tip closes itself
  when its `done_when` holds; the conditions are listed in the script.


### 2026-09-19 · THE CARD — the arcana remembers its runs

- The reading under an ending had three lines built from the run;
  the fourth is built from every run before it: `gauntlet:<arcana>`
  in `SaveSystem` records (runs · wins · best_turns · last). "first
  run · the room will remember the next one" → "best 5 of 8 turns ·
  3 runs, 1 won" → "a new best". Tempo is the difficulty axis, so
  the record is the CLOCK, not a point total; a faster win is the
  only score the board keeps.
- Records are a generic store (`get_record` / `set_record`, one JSON
  beside the unlocks); anything that should outlive a run and is not
  an unlock goes there.

### 2026-07-02 · Wave-2 support-tier is complete · hands · hosts · picker · locale props · endings

Not authoring new scenarios · closing the support tier that makes
the 28 Wave-2 scenarios actually playable end-to-end. Nine sub-passes:

- 14 Wave-2 hand JSONs authored · Roy · Estelle · Beatrice · etc ·
  each with a distinct ultimate ability + starter cards + notes
  cross-referencing which scenarios use them. Placeholder cost of
  falling through to _placeholder.json is now zero.
- All 14 Wave-2 GauntletHosts wired to Ctrl+F10 / F11 / F12 for
  the three scenarios · Ctrl+F8 opens a UI picker (ScenarioPicker)
  so a new player who doesn't know the keybinds can discover the
  bookends by seeing them side by side.
- 46 scenario_spaces_additions entries retro-fitted to the 23
  scenarios that referenced spaces not in their location JSON.
  pos_xy [0,0] placeholders · visual polish comes later.
- All 14 Wave-2 locale build scripts got a `_wave2_props()`
  function surfacing the named props from the two new bookend
  scenarios. Additive to the canonical dressing; ~150-250 lines
  per script.
- CP → Gauntlet crossover · new effect kind
  `unlock_gauntlet_scenario` that records a scenario as unlocked
  in GauntletState from a CP stage-choice, surfacing in the
  scrapbook's arcana headers as "· +N via CP."
- Universal win-narrative fallback in TarotGauntletGame ·
  every threshold's flavor is now the ending-screen head when
  the arcana-specific hardcode falls through. No more empty win
  screens.
- Save-migration hardening · GAUNTLET_SAVE_VERSION const + version
  gate + additive-forward-compat comment on the CP side.
- Audio: BGM map covers all 24 gauntlet locations · vol5 tracks
  routed by tonal fit. CP got its first BGM ever (previously
  silent) · storm-window tier flips to the warehouse-drone track.
- Scrapbook UI + main-menu button · walks the setup + visitors
  JSONs at open, cross-references GauntletState.lore_tokens_
  revealed, groups by arcana with 'via CP' count.

Lessons:

- **Support tier work is invisible until it's missing.** Each of
  the nine sub-passes above closes a class of "wait, why is the
  X blank" moments the player would have hit. None of them are
  headliner features. All of them are necessary. Budget for
  support tier at ~40% of scenario-authoring effort.
- **Batch patchers where the change is uniform.** patch_hosts.py,
  patch_spaces.py, gen_hands.py, wire_picker.py · four scratchpad
  scripts that applied the same transformation to 14+ files each.
  Regex-sed on uniform structure is safe when there's a corpus of
  identical-shape files. Never for one-offs · always for 10+.
- **Every scenario needs a threshold.flavor field.** The universal
  win-narrative fallback keys off it. If a threshold has no flavor
  the ending screen falls all the way through to the synthesized
  'you crossed the threshold' line, which reads as engine-text,
  not writer-text. Rule: threshold.flavor is a required-in-practice
  field even though it's optional in the schema.

### 2026-07-01 · 28 new Wave-2 scenarios in one arc · every arcana at 3

The long weekend of gauntlet-scenario authoring. Went from Wave-2 at
1 scenario per arcana (14 arcana) to 3 per arcana. Twenty-eight new
scenario files, ~130 named visitors, ~$8,500 words of scene
description across the batch. Most durable lessons:

- **The bookend pattern is the pattern.** One easier scenario in
  earlier time-of-day + one harder scenario in later time-of-day +
  the canonical in the middle. Every one of the 14 arcana absorbed
  this shape cleanly. Trying to write a "medium harder" scenario
  next to a "medium canonical" made both worse; the easy/hard
  bookends give the canonical air.
- **Time-of-day IS the difficulty knob.** The single most reliable
  authoring lever · pick 6 AM for easy, 11 PM for hard. The rest
  of the scenario's shape (pressure, visitor count, loss conditions)
  follows the hour.
- **Named loss conditions teach.** The most successful scenarios in
  the batch have three or four SPECIFICALLY-NAMED loss conditions
  (e.g. `stumbled_on_louis`, `chair_righted_first_night`,
  `answered_theroux_age_question`). Vague `inertia_max` losses are
  fallbacks; named losses are the pedagogy.
- **The restraint condition is where the arcana lives.** Every
  arcana has a specific "thing not to do" that is the actual test.
  Devil: don't sit on the stool. Hanged Man first-night: don't right
  the chair. Star: don't apologize for closing. World: don't
  double-check. The restraint condition IS the win condition; the
  mechanical action is just the vehicle.
- **Named characters are cheap and load-bearing.** Adding a
  first-name-last-name-age triple to every visitor took ~10 seconds
  per visitor · Marcelle Bernard, sixty-four, alone in Metairie · and
  paid for itself in every scene. The parish feels like a parish
  because the characters have names. Placeholder-abstract characters
  ("the widow", "the neighbor") read as generic in the moment.
- **The scenario is the day, not the concept.** Every Wave-2
  scenario got anchored to a concrete date/time/weather condition
  (Wednesday morning after the Picayune notice ran · Sunday
  afternoon of the last day · Thursday night after the storm). The
  concrete date IS the setup. Abstract framings ("some Wednesday
  afternoon") land soft; specific framings ("2:38 AM · the count
  room · doors are locked · Denise going home first at 3:04") land.
- **The scenario_visitors inline pattern is the correct one.** The
  engine loader reads them from the setup file directly. Do not put
  scenario-scoped visitors in visitors.json · that got attempted mid-
  batch, wasted 20 minutes, corrected. Colocation is the discipline.
- **Steps under each visitor form a four-beat arc.** greet → listen
  → deliver → sit_with. The four beats map to the four phases of
  the gauntlet turn (approach, information exchange, transaction,
  closure). Writing all four beats per visitor forces the author to
  actually work through the connection · not just gesture at it.
- **Don't rush the last scenario.** The World arcana's third
  scenario (`the_year_ago_first_open`) was written last in the batch
  after 27 others. It could have been phoned in. It got the
  hardest-in-the-batch scenario shape instead · the 90-second window
  where Ezra does NOT double-check as the year's template. This is
  the scenario that closes the whole deck's cycle · it earned its
  weight. Rule: the last scenario in a batch gets the most care, not
  the least.

## Design note · THE SPREAD (cross-arcana runs) — 2026-07-19, BUILT same day

Implementation: `godot/scenes/menu/SpreadHost.gd` (tile in
GalleryOverlay's gallery-games row, violet border), `spread_carry`
+ summary extensions in TarotGauntletGame.gd, spread persistence
helpers in GauntletState.gd, `achievement:spread_full_reading` in
achievements.json. Deviations from the note below: none of
substance — held-card offering is filtered to CORE-deck ids
(arcana-unique cards don't exist in the next arcana's merged deck,
so they "stay with their rooms"), and a mid-scenario walk-out
returns to the spread screen with the card still face-down (the
gauntlet's own mid-run save resumes it).

The backlog's campaign-shape item, designed against the engine as
it actually is (grounded in TarotGauntletGame.gd state, verified
this date). Implementation is its own arc; scenarios stay
untouched — that constraint is the whole design.

**Entry.** A THE SPREAD button on the scenario picker. Drawing
deals three DISTINCT arcana (plain randi; a date-seeded daily
variant is the separate P3 item). For each card, the setup is
drawn from that arcana's four setups. Redrawing is free until the
first scenario starts; after that the spread is committed.

**Carryover — universal knobs only.** The engine's only
cross-arcana state is `_sanity` (5/5 default), `_inertia`, and
the hand. Per-arcana currencies (inspiration/insight/signal/...)
do NOT carry — they're scenario-local by design and carrying them
would need 22 special cases. Rules:
- Sanity: scenario N+1 starts at `clamp(final_sanity, 2,
  sanity_max)`. Damage carries; the floor of 2 keeps every third
  card winnable. Surplus does NOT carry above the setup's start —
  a spread is endurance, not a snowball.
- Inertia: carries at half, rounded down, capped 3. Rooms
  remember you were just in another room.
- Held card: on a WIN, the player picks ONE card from the final
  hand; it's injected into the opening hand of the next scenario.
  This is the strategic hook (a Gravity vs a cheap action is a
  real decision) and the only new UI moment inside a scenario.
- On a LOSS the spread ends. The reading records what completed
  (0–2 cards). No retry of the failed card inside the same
  spread — draw again.

**Host shape.** A thin SpreadHost screen (three arcana cards via
the existing `_arcana_card_tex` machinery, done/current/pending
markers, carryover values printed between cards) that calls
`start_scenario()` per card and listens to `game_ended(outcome,
summary)`. Carryover injects via the existing `start` overrides
path (sanity/inertia start values already read from setup
`start`; the host passes a delta dict). Spread state persists in
`GauntletState.state.spread` `{cards:[{arcana,setup,outcome}],
idx, carry:{sanity,inertia,held_card}}` so quitting mid-spread
resumes.

**Completion.** Three wins = a full reading: achievement
(`trigger.kind: spread_completed`), and the reading screen deals
the three cards face-up with their ending tokens as the caption —
the gauntlet's first artifact that is ABOUT a sequence, not a
scenario.

**Non-goals v1.** No reversed-card modifiers in spreads, no
cross-arcana narrative stitching, no five-card spreads. Each is a
separate later item; the v1 is the carryover loop.

## Templates

### Easy-bookend scenario template

```
{
  "id": "<scenario_id>",
  "arcana": "<roman>_<arcana>",
  "location": "<canonical_location>",
  "hand": "<hand_id>",
  "title": "<ALL CAPS>",
  "subtitle": "<Location · Time · Date/Context>",
  "difficulty": "easy",
  "epigraph_upright": "<one sentence about what upright means in this scene>",
  "epigraph_reversed": "<one sentence about what reversed means · often the failure mode>",
  "scene_description": "<opening paragraph · concrete date/time/weather/named-characters-present>",
  "direction_hint": "<second-person direction to player · plain>",
  "opening_log_lines": ["<time/context>", "<second sensory line>", "<HUD hint>"],
  "starting_state": {
    "player_pos": "<canonical space>",
    "time": 4-5, "time_per_turn": 4-5,
    "inertia": 0-1, "inertia_per_turn": 1,
    "sanity": 6-7, "sanity_max": 6-7,
    "tension_stat": "<lower-case tension>",
    "tension_label": "<UPPER-CASE tension name>",
    "tension_max": 6-8,
    "starting_hand": [<action_cards>]
  },
  "visitors_present_at_start": [<0-2 visitor_ids>],
  "visitor_schedule": [<2-3 scheduled arrivals>],
  "win_conditions": {
    "require_<mechanical>": true,
    "require_<relational>": true,
    "require_<restraint>_not_done": true,
    "require_visitors_connected_min": 2,
    "require_inertia_below": 5-6
  },
  "loss_conditions": {
    "inertia_max": 7-8,
    "<one_specific_loss>": true,
    "<second_specific_loss>": true
  },
  "inertia_thresholds": [<4-5 thresholds>],
  "claim_turns_to_consume": 2,
  "thresholds": [<1-2 gate spaces>],
  "max_turns": 8-10,
  "notes": "<one paragraph · win path + loss conditions + visitor list>",
  "scenario_visitors": [<3-4 inline visitor definitions>]
}
```

### Hardest-bookend scenario template

Same shape, but:
- `difficulty: hard`
- `time: 6-7, time_per_turn: 6-7`
- `inertia: 2-4` (starting)
- `sanity: 3-5, sanity_max: 6-7`
- `tension_max: 10-12`
- 3-4 named loss conditions
- 4-6 scenario_visitors
- `max_turns: 12-16`
- Two threshold gates (the standard exit + one revealed-by-flag
  secondary exit for the alternate-ending path)

## When to spin up a new gauntlet playbook file

The Wave-2 batch generated enough lessons about scenario-level
authoring specifically to fill this file. When the following domains
accumulate ≥ 5 distinct lessons each, spin them up:

- **Hand-authoring**: the JSON files for a specific hand character
  (dice profile, action-card variants, cameo appearances)
- **Location-scenario coupling**: which locales support which kinds
  of scenarios, when to build a new locale vs. reuse
- **Visitor-across-scenarios continuity**: named characters who
  appear in multiple scenarios (Marcelle Bernard, Lou Daigle, etc.)
  and how their arcs stay coherent
- **Ending-lore-token collection UX**: the finale-per-arcana card
  browser + the collected tokens display

Each of these is not yet 5 lessons deep. Watch them.

### 2026-07-27 · Deck playtest · the bottom strip overflowed the window

- **Size fixed-height UI from its content, never from what's left
  over.** The bottom strip (tableau row + hand row) was given 336px
  by fiat while its content needed ~372 — the hand cards rendered
  past the 720p window edge (user screenshot). Now the strip's
  height is derived from the card-tile math (108 art + 34 title +
  scrollbar clearance per row, see the `MID_BOTTOM`/`STRIP_TOP`/
  `CARD_ROW_H` consts by `_build_ui`) and the MAP pane gets the
  remainder. When a row of interactive controls and a decorative
  pane compete for pixels, the controls win.
- **The h-scrollbar needs budgeted height.** SCROLL_MODE_AUTO takes
  ~8px INSIDE the ScrollContainer when it appears — a min height
  equal to the tile height means the scrollbar overlays the card
  titles. CARD_ROW_H = tile + 8.
- **Accent the loop-driver.** Advance → is the one button that
  keeps the game moving; it now wears C_ACCENT so a new player's
  eye lands on it. One accented button per surface, no more.
- **Faith is a dog.** Visitor "faith" was getting the human bust.
  VnBustPortrait now has a `species: "dog"` painter (white coat,
  floppy ears, accent collar; blink/talk frames honored) and a
  global `_OVERRIDES` pin, so every render path — gauntlet roster,
  dossiers, any future VN bust — draws the dog. When a visitor is
  not a person, say so in the portrait layer, not just the prose.

### 2026-08-19 · FP wiring: the scene must carry the board's stations

- **Three locations ran every space on the top-down fallback**, and
  two of them were wired to the WRONG SCENE: roberts_house pointed
  at roberts_kitchen.tscn (a commercial kitchen — the Wheel's board
  walks the whole house) and ember_ash_office pointed at
  houston_office.tscn (John's Houston cubicle office — the
  Chariot's board is the Ember & Ash renovation, whose own locale
  carries the back stair, the cypress beam, the corner window).
  Check the scene mapping BEFORE concluding FP sources were never
  authored.
- **Vantages are computed, not hand-derived**: stand backed off
  from the station toward the room's mass center, yaw facing the
  station — same discipline as the VN marker re-aim tool. The
  +2.30 eye constant was tuned for the diner's scale; 4-element
  entries use floor_z as an eye trim (-0.75 → ~1.55m) for
  house-scale rooms.
- **A space with no geometry keeps the top-down fallback ON
  PURPOSE.** Ember's warehouse floor / alley / salvage piles, the
  circuit's D'Ambrosio's + armory + riverfront stations, and the
  church INTERIOR (the circuit builder is exterior-only) have no
  sets — authoring a vantage there would frame a void. Their
  next-draft builds are queued; until then the map view is the
  honest render.
- **The Wheel's hero stations had no geometry at all**: the loom
  ("the work in progress is at three inches" — and it is, one
  0.075m strip of cloth) and the wordless tapestry, whose one
  deliberate flaw thread is the point of the whole station, now
  exist in the spare room.

### 2026-07-11 · direction pass · insert cuts on the FP camera

- **The gauntlet's comic grammar is the insert cut, not the marker.**
  The FP camera IS the player, so directing means briefly borrowing
  it: `_insert_cut_to_space(space_id, hold)` hard-cuts to that
  space's existing vantage (FOV −12 so it reads as a look, not a
  teleport), holds ~1.7-2.4s, hard-cuts back to the player's
  vantage. Reuses the per-space vantage tables — zero new framing.
- **Cut on the beat's resolution, not its announcement.** The
  visitor-arrival cut fires when the arrival modal is ACKNOWLEDGED
  — read the card, look over at where they now stand, look back.
  Cutting at modal-open would be invisible behind the dim.
- **Unknown space = silent no-op.** Same fallback discipline as the
  VN director: locales without a `jukebox` space simply don't cut
  when a jukebox effect fires. Never let direction crash or jam the
  scenario.
- **One insert at a time.** `_insert_cut_active` gates re-entry;
  player movement during a hold wins (the retarget overwrites the
  insert, and the return timer just re-asserts the current space).

## TEMPLATE for new "Recent lessons" entry

```
### YYYY-MM-DD · <one-line title>

<one-paragraph situation>

- **<Bolded principle>.** <two-to-three-sentence explanation.>
- **<Bolded principle>.** <two-to-three-sentence explanation.>
- **<Bolded principle>.** <two-to-three-sentence explanation.>
```

### 2026-07-19 · Wave-3 fourth setups · the sibling-inherit method

- **Wave-2 arcana resolve through the GENERIC evaluator.** The
  engine's per-arcana win schemas cover Wave-1 only; strength/
  hermit/justice/sun/world etc. fall through to connections +
  require_inertia_below. Bespoke keys like require_cage_addressed
  are narrative contract, not code — author them for the fiction,
  but know the functional win is connect-N + inertia + threshold.
- **Inherit the medium sibling's scaffolding wholesale.** Thresholds,
  ambient pools, starting hand, claim_turns — copy the arcana's
  medium setup as the base object and override only the authored
  fields (title/subtitle/epigraphs/scene/hints/casts/schedule/
  conditions). The numbers are already tuned; the words are the work.
- **Novel arrival spaces MUST ship in scenario_spaces_additions**
  ({id, label, kind:"named", pos_xy:[0,0]}). Sibling setups' extra
  spaces (chambers, pier, county_line) are per-setup additions, not
  shared vocabulary — referencing one without declaring it strands
  the visitor. Cross-validate schedule spaces against location
  spaces + additions before committing; a script catches what
  eyeballs skim past (this wave: 10 misses caught).
- **Schedule visitors must exist in visitors.json OR inline.**
  erica_in_chambers looked canonical; it was another setup's inline
  cast. Same validation script, same lesson as CP's handlers.
- **Deck-clear achievements track the scenario list.** Adding a
  fourth setup means updating the arcana's all_scenarios trigger +
  desc in the same commit, or the achievement quietly grandfathers
  the new content out of "complete."
- Wave-3 remaining: 15 arcana (magician, priestess, empress,
  emperor, hierophant, wheel_of_fortune, hanged_man, death,
  temperance, devil, tower, star, moon, judgement + fool's own
  fourth if wanted). Same method, ~5 per sitting.

### 2026-09-07 · attract mode (arcade register, game grammar row 1)

- **The cabinet plays to itself.** After 45 s without input the
  board runs an attract loop (title / subtitle / INSERT COIN / turn
  banner, the locale's mood strata stepping every 9 s, THE TRIP at
  1.3). It reads no game state and consumes no input, so it can never
  change a run; any key or button wakes it and restores the mood and
  the trip. Keep it that way — attract is presentation, never play.
