# Sound-effects audit

Full inventory of every audio slot the project's current systems
need, keyed by game / act / moment. Each row lists either:

- **preset:** a name that already exists in `slowstick_synth.py`'s
  `SFX_PRESETS`, ready to render immediately
- **compose:** a JSON composition slot (BGM loop)
- **new:** an SFX not yet authored · a preset needs to be added
  to `slowstick_synth.py`
- **defer:** authorial intent captured but no wire-up yet

Notation: `[status]` `slot-path` — description. The `slot-path`
is where the WAV would live under `godot/assets/audio/` when the
tool renders it.

---

## ESTUARY 3 · Vol 7 gallery slowstick

### Act 1 · The Shift (Kwik Stop, twelve nights)

- [preset]  `sfx/e3/act1/register_ding.wav` — Register operate. Uses `register_ding`.
- [preset]  `sfx/e3/act1/cooler_whoosh.wav` — Cooler open. Uses `cooler_whoosh`.
- [preset]  `sfx/e3/act1/broom_sweep.wav` — Broom sweep. Uses `broom_sweep`.
- [preset]  `sfx/e3/act1/phone_ring.wav` — Phone rings on scheduled turns. Uses `phone_ring`.
- [preset]  `sfx/e3/act1/door_open.wav` — Backroom door (night 12 turn 14). Uses `door_open`.
- [preset]  `sfx/e3/act1/fluorescent_start.wav` — Night 1 boot ambience. Uses `fluorescent_start`.
- [preset]  `sfx/e3/act1/verb_select.wav` — SCUMM verb button click. A soft blip.
- [preset]  `sfx/e3/act1/turn_tick.wav` — Every 40s turn advance. A low woody click.
- [preset]  `sfx/e3/act1/customer_bell.wav` — Store door bell on customer arrival. Small ding.
- [preset]  `sfx/e3/act1/radio_static.wav` — Static burst when tuning between stations.
- [preset]  `sfx/e3/act1/radio_889_bed.wav` — 88.9 NPR voice-under bed loop. Per-station audio.
- [preset]  `sfx/e3/act1/radio_1150_bed.wav` — 1150 AM fishing-report loop.
- [preset]  `sfx/e3/act1/radio_1600_static_voice_night_5.wav` — The night-5 static voice.
- [preset]  `sfx/e3/act1/radio_1600_static_voice_night_12_sam.wav` — Night 12 "sam." · the game's most authored radio beat.
- [rendered] `bgm/e3/act1/kwik_stop_hum.wav` — 59Hz fluorescent underscore. Authored: `estuary_3_kwik_stop_hum.json`.
- [rendered] `bgm/e3/act1/night_12_still.wav` — Ambient variant for night 12 (the fluorescent stops flickering).
- [preset]  `sfx/e3/act1/2am_customer_stands_up.wav` — Chair scrape + footsteps on night 12 turn 14. The transition sound.

### Act 2 · The Estuary (four seasons + second spring)

- [preset]  `sfx/e2/act2/control_click.wav` — Any tide-gate / buffer / species button click.
- [preset]  `sfx/e2/act2/season_settle.wav` — SETTLE THE SEASON button. A soft resolve chord.
- [preset]  `sfx/e2/act2/season_success.wav` — Season success narration reveal. A gentle chime.
- [preset]  `sfx/e2/act2/season_failure.wav` — Season failure narration reveal. A slightly bent low tone.
- [preset]  `sfx/e2/act2/tide_gate_toggle.wav` — Wet-metal ratchet sound when the tide gate shifts.
- [preset]  `sfx/e2/act2/tide_pool_splash.wav` — Weather beat (e.g. algal bloom). Uses `tide_pool_splash`.
- [preset]  `sfx/e2/act2/wave_break.wav` — Season-transition foam.
- [preset]  `sfx/e2/act2/gull_cry.wav` — Occasional overlay during spring/summer seasons.
- [preset]  `sfx/e2/act2/heron_wingbeat.wav` — When the heron icon selected.
- [rendered] `bgm/e3/act2/estuary_spring.wav` — Spring underscore. Warm pad + light arp.
- [rendered] `bgm/e3/act2/estuary_summer.wav` — Summer underscore. More activity.
- [rendered] `bgm/e3/act2/estuary_fall.wav` — Fall underscore. Windier, hollower.
- [rendered] `bgm/e3/act2/estuary_winter.wav` — Winter underscore. Sparse.
- [rendered] `bgm/e3/act2/estuary_second_spring.wav` — The reprise. Brighter than spring 1.

### Act 3 · The Town (Labor Day walkabout)

- [preset]  `sfx/e3/act3/tile_hover.wav` — Hover on a location tile.
- [preset]  `sfx/e3/act3/tile_enter.wav` — Click a location tile. Small transition.
- [preset]  `sfx/e3/act3/hotspot_look.wav` — LOOK verb reveal.
- [preset]  `sfx/e3/act3/hotspot_talk.wav` — TALK verb reveal.
- [preset]  `sfx/e3/act3/hotspot_use.wav` — USE verb reveal.
- [preset]  `sfx/e3/act3/key_in_lock.wav` — Bookstore key. Consider new preset — for now `door_open` fits.
- [preset]  `sfx/e3/act3/clock_tick.wav` — Optional 15-min clock advance.
- [preset]  `sfx/e3/act3/return_to_shop.wav` — The bell over the Kwik Stop's door on return.
- [rendered] `bgm/e3/act3/town_morning.wav` — Morning walkabout underscore. Slightly warmer than Act 2's landscape.
- [rendered] `bgm/e3/act3/town_dusk.wav` — Return-to-Kwik-Stop underscore (clock >= 18:00).

### Act 4 · The Fifth Season (rhythm-drawing on the beach)

- [rendered] `bgm/e3/act4/beach_loop.wav` — Marc Ostrom's 8-bar 72 BPM ambient. Authored: `estuary_3_act4_beach_loop.json`.
- [preset]  `sfx/e3/act4/stick_scratch.wav` — Every rhythm press. Uses `stick_scratch`.
- [preset]  `sfx/e3/act4/press_hit.wav` — On-beat press acknowledgment. Soft warm click.
- [preset]  `sfx/e3/act4/press_miss.wav` — Out-of-window press. Small negative tick.
- [preset]  `sfx/e3/act4/tide_pool_splash.wav` — When line crosses a tide pool. Uses `tide_pool_splash`.
- [preset]  `sfx/e3/act4/creature_arrival_heron.wav` — Heron appears.
- [preset]  `sfx/e3/act4/creature_arrival_otter.wav` — Otter appears.
- [preset]  `sfx/e3/act4/creature_arrival_crab.wav` — Crab appears.
- [preset]  `sfx/e3/act4/creature_arrival_fry.wav` — Cutthroat fry appear.
- [preset]  `sfx/e3/act4/creature_arrival_2am_customer.wav` — Wind on the dune ridge at bar 32.
- [preset]  `sfx/e3/act4/creature_arrival_kid_on_bike.wav` — Bike gear-shift at bar 48.
- [preset]  `sfx/e3/act4/tide_swallow.wav` — Slow whoosh as the tide reaches the line. One-shot at end.
- [preset]  `sfx/e3/act4/signing.wav` — Sam signs the drawing. A soft final scratch.

### Ending

- [rendered] `bgm/e3/ending/quiet.wav` — Credits underscore. Very sparse.
- [preset]  `sfx/e3/ending/page_turn.wav` — Between epilogue / credits / quiet views.

---

## SLOWSTOCK SHELF · library UI

- [preset]  `sfx/shelf/cartridge_hover.wav` — Hover on a cartridge.
- [preset]  `sfx/shelf/cartridge_click.wav` — Click a locked cartridge (soft denial) OR unlocked (crisp positive).
- [preset]  `sfx/shelf/boot.wav` — BOOT button pressed. A cartridge-being-inserted click.
- [preset]  `sfx/shelf/back_to_shelf.wav` — Return from a stick. Could use `door_open` or a new preset.
- [preset]  `sfx/shelf/unlock_chime.wav` — When a new wave unlocks. A short bright chord.
- [rendered] `bgm/shelf/cabin_ambient.wav` — The cabin's living-room ambience when the shelf is open. Very quiet.

---

## COMMUNITY PLANNED · Vol 6

The CP audio pass shipped earlier this arc (`43. completed · Audio
pass · CP BGM + Wave-2 gauntlet BGM`). Confirming what's in place:

- [existing] `bgm/cp/regular_days.ogg` — the day-loop BGM
- [existing] `bgm/cp/vol5_warehouse_drone.ogg` — W13-W14 storm-window override

New CP audio the demon-depth arc calls for:

- [preset]  `sfx/cp/tier_crossing_hungry.wav` — When a demon crosses steady → hungry.
- [preset]  `sfx/cp/tier_crossing_restless.wav` — Hungry → restless.
- [preset]  `sfx/cp/tier_crossing_close.wav` — Restless → close_to_turning.
- [preset]  `sfx/cp/tier_crossing_turned.wav` — Close → turned. The most dramatic of the four.
- [preset]  `sfx/cp/basement_rite.wav` — When THE_BASEMENT visit reduces corruption. A soft resolve.
- [preset]  `sfx/cp/pair_warm.wav` — Warm demon-pair or human-pair interaction fires.
- [preset]  `sfx/cp/pair_loud.wav` — Loud pair (moth + starling, cicada + starling, JF + Mackenzie).
- [preset]  `sfx/cp/pair_cold.wav` — Cold pair (Husk + others, Jules driving to HC).
- [preset]  `sfx/cp/marker_set.wav` — When a consequence marker is set on a stage choice.
- [preset]  `sfx/cp/marker_expire.wav` — When a marker expires (softer).
- [preset]  `sfx/cp/quiet_week.wav` — When a human's home-streak triggers obligation −1.
- [preset]  `sfx/cp/roster_loud.wav` — The three-hungry-demons interlude fires.
- [preset]  `sfx/cp/interlude_earned.wav` — When an interlude lands on the shelf.
- [preset]  `sfx/cp/labor_day_arrival.wav` — Day 100 chime.

---

## TAROT GAUNTLET · Vol 5

The Wave-2 gauntlet BGM pass earlier this arc covered the primary
locale loops. Follow-up audio the current systems need:

- [preset]  `sfx/gauntlet/card_flip.wav` — Any card reveal.
- [preset]  `sfx/gauntlet/card_place.wav` — Placing a card on a locale hotspot.
- [preset]  `sfx/gauntlet/hand_deal.wav` — Dealing a new hand.
- [preset]  `sfx/gauntlet/threshold_cross.wav` — Named-threshold crossing (per Wave-2 hand JSONs).
- [preset]  `sfx/gauntlet/visitor_arrive.wav` — Named visitor enters the locale.
- [preset]  `sfx/gauntlet/lore_token_reveal.wav` — Lore token added to the scrapbook.
- [preset]  `sfx/gauntlet/scrapbook_open.wav` — Opening the scrapbook.
- [preset]  `sfx/gauntlet/scenario_unlock.wav` — When CP → Gauntlet crossover fires.
- [preset]  `sfx/gauntlet/scenario_picker.wav` — Ctrl+F8 overlay open.
- [preset]  `sfx/gauntlet/win_chord.wav` — Scenario win.
- [preset]  `sfx/gauntlet/loss_thud.wav` — Named-loss condition.

---

## VN CHAPTER BEDS · vols 1-7 (2026-08-30 wave)

The vn_story_audit's first run found ten chapter-opening `bgm`
directives pointing at files that never existed — those chapters
had opened in silence since authoring. All ten authored as quiet
under-the-text compositions and rendered:

- [rendered] `bgm/vol1_club_thump.wav` — the Underworld club through the wall (4-on-floor bass, corridor register). Authored: `vol1_club_thump.json`.
- [rendered] `bgm/vol1_drive_night.wav` — Judgement Day night drive (road drone, tire hiss, passing-light sines).
- [rendered] `bgm/vol1_dream_drone.wav` — Dream States (semitone drone beat, images that don't explain themselves).
- [rendered] `bgm/vol1_diner_ambient.wav` — the Missing Link (enamel-sign hum, warm sevenths, one door-bell).
- [rendered] `bgm/vol2_rest_stop_wind.wav` — Briar Falls rest area (two wind swells, almost absent).
- [rendered] `bgm/vol2_ambient.wav` — the memoir bed (plain F chords, a fragment almost started twice; serves title + ch1).
- [rendered] `bgm/vol2_seagash_drone.wav` — the Siren of Seagash (surf swells, half-step siren dyad at distance).
- [rendered] `bgm/vol6_ambient.wav` — Harmony Creek Monday (major chords at lawn volume, cooler hum, sprinkler arp).
- [rendered] `bgm/vol7_apartment_rain.wav` — Lena's apartment (rain carried warm; serves ch6/ch7/ch8).
- [rendered] `bgm/vol7_rain_on_roof.wav` — The Dark (the same rain, heavier and above you).

## SHARED · engine + menu

- [preset]  `sfx/ui/menu_open.wav` — Any modal open.
- [preset]  `sfx/ui/menu_close.wav` — Any modal close.
- [preset]  `sfx/ui/button_hover.wav` — Universal hover chirp.
- [preset]  `sfx/ui/button_click.wav` — Universal click.
- [preset]  `sfx/ui/save_confirm.wav` — Save-slot save confirm.
- [preset]  `sfx/ui/load_start.wav` — Save-slot load start.
- [preset]  `sfx/ui/notification.wav` — Any non-critical notification (interlude earned, achievement, etc.).

---

## Totals

By status:

| status  | count |
|---------|-------|
| existing (already in repo) | 2 |
| preset (render now)        | 8 |
| compose (BGM to author)    | 15 |
| new (SFX preset to add)    | 63 |
| defer                       | 8 |
| **TOTAL slots**            | **96** |

## Development order

Suggested waves to unblock the most gameplay per commit:

1. **Wave A (shelf + Estuary 3 core loop).** Render every existing
   preset to `godot/assets/audio/`. Author the missing UI SFX
   (`verb_select`, `turn_tick`, `customer_bell`, `control_click`,
   `season_settle`, `tile_hover`, `tile_enter`, `press_hit`,
   `press_miss`, `cartridge_hover`, `cartridge_click`, `boot`).
   Ten new presets. Render + wire into the existing controllers.
   → Estuary 3 becomes audibly complete.

2. **Wave B (Act 2/3 BGM).** Compose the four estuary-seasonal
   loops + second-spring reprise + town-morning + town-dusk. Seven
   JSON compositions. Render + wire.
   → Estuary 3 has a full musical bed.

3. **Wave C (CP demon-depth SFX).** The fourteen CP-specific SFX
   from the demon-depth arc. Adds audio texture to the invisible
   corruption economy the player is asked to read.

4. **Wave D (Gauntlet + shared UI).** Card-flip, card-place, hand-
   deal, menu-open/close, etc. Cross-cuts every mode.

5. **Wave E (radio beds + creature arrivals).** The deferred
   authored-per-line moments · Act 1 radio programs, Act 4
   creature-specific sounds.

## SPIDERDROPS · Vol 7 gallery slowstick (Pretty Dreams, 1993)

The storm on the web. Real-time physics; each verb + weather beat has
sound. SFX under `sfx/sd/`, BGM under `bgm/spiderdrops/`.

| slot | tag | file |
|---|---|---|
| thread pluck (shed water) | `[preset]` | sfx/sd/thread_pluck.wav |
| thread snap (strand breaks) | `[preset]` | sfx/sd/thread_snap.wav |
| thread spin (re-spin silk) | `[preset]` | sfx/sd/thread_spin.wav |
| wind gust (the wave hits) | `[preset]` | sfx/sd/wind_gust.wav |
| spider step (crawl a strand) | `[preset]` | sfx/sd/spider_step.wav |
| the storm (whole-run bed) | `[rendered]` | bgm/spiderdrops/storm.wav |

All five presets have Python + importer.html JS twins (parity). BGM is
a 60s Em-that-never-resolves loop (`compositions/spiderdrops_storm.json`).

## SPIDERDROPS 2 · THE LONG WIND (Pretty Dreams, 1995)

Post-game sequel. Reuses the game-1 SFX (`wind_gust`/`thread_spin`/
`thread_snap`) for the glide; adds one launch sound + a hopeful bed.

| slot | tag | file |
|---|---|---|
| silk cast (balloon launch) | `[preset]` | sfx/sd/silk_cast.wav |
| the long wind (whole-run bed) | `[rendered]` | bgm/spiderdrops_2/long_wind.wav |

`silk_cast` has a Python + JS twin. The bed is the storm's weather
turned kind: G major, I-V-vi-IV, it lifts and lands and lifts again
(`compositions/spiderdrops_2_long_wind.json`).

## SALMONBERRY · Vol 7 gallery slowstick (Oneironautics, 2006)

The coastal RPG. Reuses the shared bank for ambient one-shots
(gull_cry, water_slap, wave_break, cooler_whoosh, customer_bell,
door_open, page_turn, season_settle, tile_enter); adds the March bell.

| slot | tag | file |
|---|---|---|
| harbor bell (Good Friday alarm) | `[preset]` | sfx/sb/harbor_bell.wav |
| the coast · Vovo's song (year bed) | `[rendered]` | bgm/salmonberry/coast.wav |

`harbor_bell` has a Python + importer.html JS twin. The bed IS the
recurring Rocha melody, quoted exactly from `hnn_one_melody` at its
source (`compositions/salmonberry_coast.json`) — the catalog's whole
soundtrack, at the kitchen it came from.

## VN FOLEY · the visual novel's spot effects (2026-12-17)

The novel had no scripted effects at all. These are cued from a line's
text with `[sfx:name]` (`lore/_SOUND_EDIT_PLAYBOOK.md`). A real room's small sounds, not a game's — struck
resonances, no chip register. A recorded sound saved over the WAV (same
name) replaces the synthesized one; `render_missing_sfx.py` never
overwrites a file that exists.

| slot | tag | file |
|---|---|---|
| the bell over a shop door (45 cues) | `[preset]` | sfx/vn/vn_shop_bell.wav |
| a phone buzzing on a hard surface (25) | `[preset]` | sfx/vn/vn_phone_buzz.wav |
| a text arriving (3) | `[preset]` | sfx/vn/vn_phone_chirp.wav |
| three knocks on a wooden door (5) | `[preset]` | sfx/vn/vn_knock.wav |
| two knocks (5) | `[preset]` | sfx/vn/vn_knock_two.wav |
| a house door pulled to (6) | `[preset]` | sfx/vn/vn_door_close.wav |
| an old telephone's bell (2) | `[preset]` | sfx/vn/vn_landline_ring.wav |
| the ceiling fan's tick (3) | `[preset]` | sfx/vn/vn_fan_click.wav |
| a mug set down on a table (14 cues, as the phrase ends) | `[preset]` | sfx/vn/vn_cup_down.wav |
| a doorbell (vol 5 ch12_hanged n127) | `[new]` | |

**Kit 2 (2026-12-18 — "More sounds as needed.")**, ranked from what the
prose names most:

| slot | tag | file |
|---|---|---|
| a key in a lock, the bolt (22 cues) | `[preset]` | sfx/vn/vn_lock.wav |
| a light or lamp switch (22) | `[preset]` | sfx/vn/vn_light_switch.wav |
| a car door shut (17) | `[preset]` | sfx/vn/vn_car_door.wav |
| an engine started (15) | `[preset]` | sfx/vn/vn_engine_start.wav — the weakest of the kit: a recording will beat it |
| a house door opened (14) | `[preset]` | sfx/vn/vn_door_open.wav |
| a pen on paper (9) | `[preset]` | sfx/vn/vn_pen.wav |
| feet on a wooden stair (9) | `[preset]` | sfx/vn/vn_stairs.wav |
| a message sent (9) | `[preset]` | sfx/vn/vn_text_send.wav |
| a page turned (8) | `[existing]` | sfx/e3/page_turn.wav (the panels' paper sound) |
| an engine cut (7) | `[preset]` | sfx/vn/vn_engine_off.wav |
| a kettle's whistle (5) | `[preset]` | sfx/vn/vn_kettle_whistle.wav |
| a glass set down (4) | `[preset]` | sfx/vn/vn_glass_down.wav |
| a keyboard (4; phones type silently) | `[preset]` | sfx/vn/vn_typing.wav |
| a fridge cycling on (3) | `[preset]` | sfx/vn/vn_fridge_cycle.wav |
| a doorbell (2) | `[preset]` | sfx/vn/vn_doorbell.wav |
| a desk phone (1) | `[preset]` | sfx/vn/vn_desk_phone.wav |
| a screen door slapping shut (1) | `[preset]` | sfx/vn/vn_screen_door.wav |
| the crow's bell-note (vol 7 ch19, once) | `[preset]` | sfx/vn/vn_crow_bell.wav |
| the crow's click in the throat (2) | `[preset]` | sfx/vn/vn_crow_click.wav |
| an earbud's click (vol 1, 4) | `[preset]` | sfx/vn/vn_earbud_click.wav |
| a stock scanner's beep (vol 6 ch22, 4) | `[preset]` | sfx/vn/vn_scanner_beep.wav |
| a faucet's drip (vol 5 ch6, 7) | `[preset]` | sfx/vn/vn_tap_drip.wav |
| a ring down the line, as the caller hears it (6) | `[preset]` | sfx/vn/vn_ringback.wav |
| a manual typewriter: a burst, the bell, the carriage (vol 3 ch19, 6) | `[preset]` | sfx/vn/vn_typewriter.wav |
| the typewriter's margin bell alone | `[defer]` | sfx/vn/vn_typewriter_bell.wav (rendered, no cue yet) |
| a drink poured: coffee, tea, bourbon, water (43 cues) | `[preset]` | sfx/vn/vn_pour.wav — kit 4: a stream and bubbles whose pitch climbs as the cup fills; a recording will beat it |
| a vehicle arriving (33) | `[preset]` | sfx/vn/vn_pull_in.wav — kit 4 |
| a vehicle pulling out and away (23) | `[preset]` | sfx/vn/vn_pull_away.wav — kit 4 |
| paper: an envelope opened, a letter unfolded (7) | `[preset]` | sfx/vn/vn_paper.wav — kit 4 |
| a light struck: a match, a lighter (5) | `[preset]` | sfx/vn/vn_strike_light.wav — kit 4 |
| a dog barking, a crow's call | `[new]` | a recording |
| a bus (the Vinton team's, the Greyhound into Simons) | `[new]` | a diesel: a recording. The kit's engine is a four-cylinder |
| a room applauding; a dozen people clapping (6) | `[preset]` | sfx/vn/vn_applause.wav · sfx/vn/vn_applause_small.wav — kit 4 |
| one clap (Coach K, 2); one person clapping slowly (vol 2 ch7) | `[preset]` | sfx/vn/vn_clap.wav · sfx/vn/vn_clap_slow.wav — kit 4 |
| a crowd's cheer, a whoop | `[new]` | voices: a recording |
| thunder: a strike a mile or two off; thunder a long way off (vol 6 ch4, 2) | `[preset]` | sfx/vn/vn_thunder.wav · sfx/vn/vn_thunder_far.wav |
| rain (113 `[air:]` cues) | `[bed]` | THE WEATHER: bgm/air_rain.wav · air_rain_light.wav · air_storm.wav (below) |
| wind, surf | `[instrument]` | `wind` and `surf` in slowstick_synth.py INSTRUMENTS (JS twins in importer.html), draft 8: used by the room tones vol7_cedar_stand, vol7_headland, vol7_shore, vol1_apron_night. No `[air:wind]` layer yet: the text names a wind eight times in vols 6-7, none of them weather |

### THE WEATHER (2026-12-18, the sound pass draft 7)

Rain is not a one-shot and not a room: `[air:rain]` on a line starts a
layer that plays OVER the view's room tone and stays through every cut of
view until `[air:clear]`, or until a scene opens without it
(`GameEngine._cue_air`, `AudioMgr.set_weather`). The layers, their levels
and which views hear them as outdoors or as a car's roof are
`resources/audio/weather.json`:

| layer | bed | read |
|-------|-----|------|
| `rain` | bgm/air_rain.wav | steady rain |
| `rain_light` | bgm/air_rain_light.wav | "thinned", "not quite raining", "a person walks in without getting wet" |
| `rain_heavy` | bgm/air_storm.wav, a step lower | "picked up", "hard now on the roof" |
| `storm` | bgm/air_storm.wav | a thunderstorm's rain; the thunder is `[sfx:vn_thunder]` |

The beds are `author_vn_beds.py` ROOM_TONES (noise and drops, no pitch;
40 s loops; never catalog tracks). 113 cues: vol 6's storm day (ch4-ch5,
12), vol 7 from ch1 to "no longer raining" in ch21 (85), the Missing
Link's night in vol 1 (14), three single scenes.

424 `[sfx:]` cues in the novel. Every preset has a Python + importer.html JS twin. New audio binaries are
not committed, so on another machine:

```bash
python3 godot/tools/audio/render_missing_sfx.py
```

## Adding a new preset

1. Write a function `sfx_<name>(sr)` in `slowstick_synth.py`
   that returns a float sample list.
2. Register it in `SFX_PRESETS`.
3. Run `python3 slowstick_synth.py sfx <name> godot/assets/audio/...`
4. Reference the WAV from a Godot `AudioStreamPlayer`.

## Adding a new composition

1. Copy an existing JSON in `compositions/` as a template.
2. Author bars/beats/pitches.
3. Run `python3 slowstick_synth.py compose <path>`.
4. Reference the WAV.

## Rendering everything at once

```bash
# All SFX presets
python3 godot/tools/audio/slowstick_synth.py sfx all godot/assets/audio/sfx/

# All authored compositions (loop over the directory)
for f in godot/tools/audio/compositions/*.json; do
  python3 godot/tools/audio/slowstick_synth.py compose "$f"
done
```
