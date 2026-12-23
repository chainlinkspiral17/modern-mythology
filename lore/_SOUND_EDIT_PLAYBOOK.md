# THE SOUND EDIT — playbook

How the visual novel SOUNDS when it plays itself: the timing of voice
lines, the pause between them, levels, sound effects, room tone, music
under dialogue. Started 2026-12-17 (THE SOUND PASS, draft 1).

The brief, in the user's words:

> "there will need to be a sound design pass in the future for cleaning
> up voice lines and timing, sound effects, music and ambient noise and
> music, and all the things that go with a visual novel. that's one of
> the roughest elements outside of the still primitive background work."

> "I want the visual novel to be played and look and sound
> professionally timed in auto-play, as smooth and well edited as a
> radio drama or audio book or drama."

So the bar is a RADIO DRAMA in auto-play: nobody touches a key and it
sounds edited. Related playbooks: `_MUSIC_DIRECTION_PLAYBOOK.md` (which
track, how hard), `_AUDIO_CAPTURE_PLAYBOOK.md` (how audio reaches the
game), `_AUDIO_PLAYBOOK.md` (authored SFX and beds).

## Core rules

1. **Measure the edit; do not guess it.** `godot/tools/VnAutoTrace.tscn`
   plays a chapter in auto-play and writes when each voice starts and
   stops; `godot/tools/auto_trace_report.py` prints the dead air between
   lines. Run it before and after any change to auto-play timing:

   ```bash
   cd godot && godot --headless --path . res://tools/VnAutoTrace.tscn -- --scene vol5_ch1_magician --lines 60 --speed 4 --out /tmp/t.tsv && python3 tools/auto_trace_report.py /tmp/t.tsv
   ```

   Run it `--headless`. A software renderer on a heavy set draws slower
   than Godot's longest frame step (133 ms), the game clock falls behind
   the audio clock, and every voice seems to stop early.

2. **The recordings are never changed.** They live on the Deck and the
   Drive and are the user's. Everything the edit needs is a TABLE beside
   them: `resources/audio/voice_levels.json` (gain per line, silence at a
   take's end), written by `godot/tools/sound_survey.py` where the files
   are, applied by `AudioMgr.play_voice`. One writer: the Deck. Do not
   write that file from a machine that holds only some of the recordings.

3. **The pause after a line is the edit's, not a constant.**
   `GameEngine._voice_tail()` — the constants are `GAP_*`:

   | what follows the line | pause |
   |---|---|
   | a reply from another speaker | 0.30 s |
   | the same speaker going on | 0.42 s |
   | narration ↔ speech | 0.48 s |
   | narration → narration | 0.60 s |
   | another place, a title card, the end | 1.10 s (plus the transition; see 7b) |
   | another view of the same place | 0.70 s |
   | a choice | 0.50 s |
   | the line is cut off ("— ") | 0.12 s at most |
   | the line trails off ("…") | + 0.35 s |

   AUTO ADVANCE (1 / 3 / 5 s) still overrides it when the player sets it.
   AUTO PACE (settings: TIGHT / AS EDITED / ROOMY) scales the whole table
   ×0.72 / ×1 / ×1.40 — the listener's hand on an edit made from numbers.
   Tune the constants at AS EDITED; never tune them to make TIGHT right.

4. **A long reading's pages follow the voice.** `page_split` spread one
   recording over several pages; each page turns when the voice reaches
   that page's share of the take (by characters spoken), 0.15 s early.
   In a scene voiced only in part, an unvoiced line after a voiced one
   may be its own line: the engine takes the page count whose pace is
   nearest a reader's 13.5 characters a second.

5. **The text never keeps the voice waiting.** When the voice has said
   the whole line and the typewriter is still typing, the typing is
   finished at once and the pause starts from the last word.

5b. **The text follows the voice** (2026-12-18, the Deck: "the text jumps
   ahead of the narration/speech very quickly and is jarring"). A voiced
   page types over the part of the take that speaks it, finishing a little
   ahead (GameEngine `_pace_page_to_voice`, `REVEAL_LEAD` 0.88); a `pre`
   sound holds its letters until the voice begins. The trace's `typed` row
   measures it: 0.38 of the spoken line before, 0.83 after.

6. **One dismissal per card, one continue per node.** Anything that can
   be dismissed two ways (a timer and a key, a timer and auto-play) must
   disarm the other way when one fires. A second continue skips a line
   and stops its voice.

7. **A spot effect is a cue in the line's text.** Voiced chapters take
   no new nodes, so an effect is a directive, after any `[view:]`:

   | cue | plays |
   |---|---|
   | `[sfx:vn_knock]` | as the line begins |
   | `[sfx:vn_knock 0.4]` | at that level (0 – 1; default 0.5, under the voice) |
   | `[sfx:vn_shop_bell @62%]` | when the voice is 62% through its take |
   | `[sfx:vn_shop_bell @1.5]` | 1.5 s into the line |
   | `[sfx:vn_door_close @100%]` | in the pause after the line's last word |
   | `[sfx:vn_knock pre]` | the sound first; the line's voice after 0.6 of its length (0.25 – 0.9 s) |

   The name is an `SFXBank` preset (`vn_story_audit` refuses any other).
   SPOT EFFECTS in the settings turns every cue off (the player's choice).
   Use `@NN%` for a sound the line reaches late ("Phil pays. He leaves.
   The bell chimes."): the share is the phrase's place in the reading by
   characters, over ALL the pages of the take. A late cue does not play
   if the reader has moved on. Cue only what the text says happens — "his
   phone has not vibrated" matched the first regex; read every line.
   The foley is synthesized (`slowstick_synth.py` `sfx_vn_*`, JS twins in
   `importer.html`, inventory in `tools/audio/AUDIT.md`) and NOT in git:
   `python3 godot/tools/audio/render_missing_sfx.py` renders what a
   machine lacks and never overwrites — a recorded sound saved under the
   same name wins.

7b. **A change of PLACE is a scene change; another view of the same
   place is not.** `_place_of()` decides. A new place: 1.10 s after the
   last word, the music comes up through the transition (the next line
   ducks it again), and in auto-play the new room is heard 0.5 s before
   anyone speaks. The same place (the lamp goes off, the next room):
   0.70 s and straight on.

7d. **The weather belongs to the scene, the room tone to the view.**
   `[air:rain]` (`rain_light`, `rain_heavy`, `storm`, `clear`) starts a
   layer over the room tone that stays through every cut of view; AudioMgr
   re-voices it by where the view is (`resources/audio/weather.json`:
   `outdoors` open, a `cabs` view close on the roof, anything else through
   a low-pass filter and lower). Rules for placing it:
   - The cue for a scene already in the rain goes on the scene's FIRST
     line of text (the title card if that is first): a scene that opens on
     the weather already up keeps it without a dip, any other scene starts
     dry. A scene with no text at all (a choice hub) leaves it alone.
   - A change the text states is a cue on that line ("the rain briefly
     thinned" → `rain_light`; "had thickened again" → `rain`).
   - Leave it out of rendered worlds (Kestrel Mountain, the Tideline
     Survey): the body is in the rain, the scene is not.
   - A new outdoor view or car interior is added to `weather.json`, or it
     will hear the rain as if through a wall (`locale_ambient_audit`
     checks the names are real views).
   - Thunder is a spot effect (`[sfx:vn_thunder]`, `vn_thunder_far`), cued
     where the text has it.
   The trace writes an `air` row at each change (`rain|in`, `storm|cab`).

7e. **A late sound gets its beat.** A cue in the last fifth of a voiced
   line (`@80%` or later) for a sound a second long or more keeps
   auto-play on the page until 45% of the sound has played, at most 1.6 s
   (`SFX_TAIL_*` in GameEngine): "…and drives away." and the car is heard
   go before the next line speaks. It only ever lengthens the pause the
   grammar gives. Short sounds (a cup, a lock, a car door) change nothing.
   An unvoiced line is held the same way, counted from when it came up.
   Auto-play only: a reader turning pages by hand is their own editor.

7c. **Nothing loads on a line.** A load on the line freezes the picture
   and holds the line's own voice back by as long. The trace's `hitch`
   rows (a frame over 80 ms of real time) find them. A scene's cast is
   asked for as the scene opens (`Portrait3D.warm_cast`), a model is
   read from disk once per scene and measured once per run.

9. **Measure the MIX, not the files.** A file's level says nothing about
   what leaves the game. Godot's movie writer records the game's own
   mixdown on the trace's clock (`tools/mix_report.py` has the commands):
   capture a passage, then again with `--bed` (the Voice bus muted), and
   read each voiced line's level, the level between lines, and the bed
   second by second. `--levels` on a headless trace writes each bus's
   peak once a second (which bus is the bed; what is on a bus that
   should be quiet). Targets, against voices at about -19 dBFS: a room
   tone 20 dB under, rain outdoors 14 dB under and indoors 23, a storm
   4 dB over the rain. Between two lines the meter shows the bed; at
   -50 dBFS and under, no bed is playing. Do this after ANY change to a
   bus, a duck, a fade or a level, and before saying a sound is "in".
   The BED GATE (`tools/audit/bed_alive_audit.py`, in the scoped suite)
   does the headless half of this on every change to the mix: the room
   tone and the weather must be heard, and not at a voice's level.

8. **The user generates; Claude lists.** New voice takes, generated
   sound effects and music are the user's to make. The survey report
   lists what is missing; hand over the list.

## What the survey reports (`godot/tools/sound_survey.py`)

- **Holes**: lines nobody reads aloud in a scene that otherwise has
  recordings. In auto-play the voice stops and the page waits a silent
  reader's pace.
- **Pace**: a take whose characters-a-second is outside 7 – 24 is the
  wrong line, cut short, or has dead air.
- **Levels**: each take's integrated loudness against the corpus median;
  the table brings every line within 1 dB.
- **Clipped** takes, **missing** files.
- **Scripted effects** (none as of draft 1), **music cues**, and the
  lines that DESCRIBE a sound (a door, a phone, a bell, an engine) — the
  seed of a cue sheet.
- **Room tones**: which views share one bed.

## Recent lessons

### 2026-12-18 — the cut lands under the card, not after it (pass 764)

- A curtain gate that holds "the first node" holds the first BG too: the
  plate lifted onto the last scene's room and the settle beat displayed it.
  Anything that changes what is ON SCREEN before the first line belongs
  under the curtain, not behind the gate with the lines.
- Lay the next room while the card is up, wait for `has_locale_loaded`,
  then let the card go; the node, when reached, is skipped by index
  (`_pre_bg_idx`), never re-applied (a second `_do_bg` resets the frame).
- Carry the first line's `[mood:]` in with the room, or the card lifts onto
  the room in the last scene's light and relights a beat later.
- Only under a HELD curtain: a mid-story jump keeps its own transition.
- VnAutoTrace starts at node 1 at the earliest (`--from` is clamped), so it
  never sees a scene's first bg; probe a chapter start with a script that
  calls `GameEngine.start(vol, scene, -1, 0)` under `--fixed-fps 60`.

### 2026-12-17 — draft 1: the trace found a bug nobody had reported

- The first chapter traced (vol 5 ch1) showed line 3's 15.8 s reading
  stopping 0.6 s in. Cause: a title card with a 3.4 s duration was
  turned by auto-play at 2.4 s, and then its own timer dismissed it
  AGAIN — a second continue. 63 cards were long enough to do it in
  auto-play; any timed card did it when the reader pressed a key on it.
  Nobody had reported it because the symptom is "a line went by fast".
  Instruments find what ears forgive.
- Before the edit: 0.72 s after every voiced line, 31 of 31. A reply in
  an argument waited as long as the last line before a scene change.
- Pages of a long reading turned at a silent reader's pace: by the last
  page the text was 6 – 18 s ahead of the voice (page 2 at 27% of the
  take; now 48%).
- "No. Fucking. Way." took 0.9 s to hand over: the typewriter's three
  full stops outlasted the 2.6 s take, and the engine then treated the
  line as unvoiced. Rule 5.
- `--headless` never emits `RenderingServer.frame_post_draw`; a dissolve
  waited on it for ever. `GameEngine._frame_drawn()` falls back to the
  next frame when there is no renderer. Any new await on a drawn frame
  goes through it.
- 329 takes measured here (vol 5 ch0 – ch3): loudness 9 dB end to end
  (−22.5 to −13.5 LUFS), the middle 80% within 3.3 dB; head silence
  under 0.14 s everywhere; eight takes with 0.25 – 1.8 s of silence at
  the tail. The takes are tight; the roughness was the engine's.
- A portrait's first entrance costs about half a second of frozen frame
  (the model loads on the line). Draft N+1: load the scene's cast when
  the scene opens.

### 2026-12-17 — draft 2: every entrance read the model from disk again

- The irregular pauses left after draft 1 (0.5 s over the grammar, on
  some lines only) were frozen frames: `Portrait3D.load_character` called
  `load()` on the hero's GLB at every entrance, and nothing held the last
  copy, so it was read and parsed again — 230 ms — plus 70 ms of neck /
  head / eye readings that are the same every time. A figure who "steps
  out" after six quiet lines and comes back paid it again. Now the
  scene's cast is requested on a thread as the scene opens, held for the
  scene, and the readings are remembered: 334 ms → 96 ms on a first
  entrance, 318 ms → nothing on a return.
- The trace needs a REAL-time column as well as a game-time one: the
  hitch never showed as a long frame in game time (Godot clamps the
  step), only as a pause nobody could explain.
- 93 spot effects cued from the text in one pass, by regex and then by
  reading every hit. One false positive in 94 ("has not vibrated"); one
  bell that is a doorbell, not a shop bell; one desk phone that is not a
  landline bell. The reading is the pass; the regex is the index.
- The foley cannot be judged from here (no ears): checked by level
  (peaks −4.5 to −9 dB, under the voice's −2) and by spectrogram (the
  bell's four strikes and partials, three knocks, two buzz pulses). The
  first listening is the user's.
- A cue timed by seconds is wrong for every take but one. `@NN%` rides
  the take's own length.

### 2026-12-18 — foley kit 2: rank the sounds by the text, then read every hit

- The user: "More sounds as needed." Kit 2 was chosen by COUNTING what the
  narration names (a regex per sound over vols 1, 2, 5, 6, 7), not by what
  is easy to make: locks and light switches (22 each) outrank everything a
  sound designer would reach for first.
- The count lies until the lines are read. "Typing" matched 43 lines; four
  are a keyboard — the rest are thumbs on a phone, which make no sound.
  "The door opened" beside a parked wagon is a car door. "She turns the
  key" at a shop door is a lock, not an ignition. "The kettle was about to
  whistle" is not a whistle.
- WHERE in the line: most sounds start as their phrase starts; a thing
  set down, a car door after "got in the truck", a message after "hits
  send" land as the phrase ENDS. Two or three cues on one line are fine
  ("She locks the front door. She turns off the kitchen light. She climbs
  the stairs.") — each rides its own share of the take.
- Two helpers cover nearly everything: struck resonances (`_vn_modal`) and
  band-limited noise strokes (`_vn_band_noise`). The engine is its own
  thing (a firing pulse train, `_vn_engine`) and is the kit's weakest
  sound; said so in the inventory.
- A cue's numbers are in the TEXT, and things read the text.
  `mood_clock_audit` took `[sfx:vn_lock 0.45]` for 00:45 and failed six
  morning chapters as "prose says night". Anything that reads prose for
  meaning strips `[kind:arg]` first; check the others when adding a
  directive with numbers in it.
- Levels by family, set by number: switches and bells 0.5, locks and car
  doors 0.45, doors and stairs 0.4, pen / glass / engine 0.35, a sent
  message and a kettle 0.3. All unheard: the first listening is the user's.

### 2026-12-18 — a twin view takes its parent's room tone with it

- `view_twin` copies the parent's bed. When the twin is another KIND of
  place — the grocery's parking lot made from the grocery's aisle — the lot
  hums like a sales floor. Check `locale_ambient.json` whenever a twin goes
  outdoors (or indoors).
- The fault was wider than the twin: a view's tone came from the table that
  picks its chapter MUSIC (`assign_chapter_beds.PLACES`), so twenty-five
  outdoor views hummed like the room behind them (porches on the kitchen
  bed, Cape Perpetua on a Louisiana apartment). An outdoor view is named in
  `assign_chapter_beds.HUMS` with one of the outdoor ROOM TONES
  (`author_vn_beds.ROOM_TONES`); `locale_ambient_audit` reports INDOORS when
  the map disagrees. A new porch, yard, lot or street gets a HUMS line.
- A tone is not a track: it stays out of `music_catalog.json` (no Music
  Player entry, no chapter list) and renders straight to the bank's bed
  level (`ROOM_TONE_PEAK`). Measure a new bed against the old ones with
  `ffmpeg -af volumedetect` — the first render sat 14 dB under them because
  the others had been through `normalize_bank`.
- The audit holds a view to ITS OWN volume's beds. Reaching for vol 5's
  cicadas on a vol 6 porch fails it; author the volume its own tone.
- `[sfx:name pre]` exists for "the knock, THEN the line". Use it where the
  sound IS the event the line reports and the line opens with it; a sound
  the line reaches late keeps `@NN%`.
- vols 3-4 name few sounds (seven hits for every regex together); vol 3
  ch19's typewriter is the exception and got its own preset.

### 2026-12-18 — draft 7: the rain volume had no rain

- Volume 7 says "the rain on the cedar roof was the rain" in most
  chapters, and the cabin's bed carried one noise track at 0.11 under a
  chord. The room tone could not hold it: the hum is per VIEW, and the
  rain is over the whole week, indoors and out. Weather needed its own
  layer and its own directive (`[air:]`), with the scene as its unit.
- Read the weather across scenes, not per line. Vol 6's storm day: three
  of its eight scenes never mention the rain, and the neighbours say it
  "has not stopped" at ten and "settled" by evening — those three are
  cued from the day, and the roadmap says so. Vol 7's end of rain is one
  clause in ch21 ("still gray but no longer raining"); the cue list was
  built from the scene order and the lines that change it.
- A directive on a title card works (the engine strips them since
  2026-09-11) and is the right place for weather: the rain is up before
  the first line. No interlude in the repo carried one before this.
- The text keeps two counts of the same rain ("since Tuesday afternoon"
  in ch1, ch2 and ch10; "since Wednesday ... five days" in ch17, ch19 and
  ch21). Left as written: a knot for the timeline, not an edit.
- Loop-bed trap: the synth holds any note that ENDS in the last bar to the
  loop point, so a 60 ms drop there becomes a four-second burst. Keep
  short notes out of the last bar; at 240 bpm the bar is one second.
- The noise instrument seeds from its pitch: every drop at one pitch is
  the same burst. Thirty pitches, scattered, hide it.

### 2026-12-18 — draft 8: wind and surf, and what a tone should not contain

- The synth had one noise voice with a fixed filter, so every "outdoor"
  bed before this was a hiss under a chord. Two instruments were missing:
  `wind` (a low-pass whose cutoff and level wander on three slow sines
  that never line up) and `surf` (a wave on a whole-second period: rise,
  break, hiss drawing back; four wave sizes in rotation). Both have JS
  twins; noise twins agree in level, not sample for sample.
- A room tone that plays under the WEATHER must not contain the weather.
  The cabin's outdoor tone is wind, creek and drip; its rain is the
  `[air:]` layer's. Otherwise the porch rains twice and "the rain
  thinned" cannot be heard.
- A periodic voice in a loop: make the period divide the loop (a 10 s
  swell in 40 s, an 8 s one in 32 s), or the seam is a wave cut in half.
- Peak-normalised tones are not equally loud: surf is peaky (mean -24 dB
  at the same peak where steady wind is -18). Set the view's `gain` in
  `locale_ambient.json` by the MEAN, measured.

### 2026-12-18 — kit 4: the picture decides whether a car is heard

- "He pulls into the driveway" is the driver's line, but the PICTURE is
  the yard: the audience is outside the car and hears it arrive. Cue a
  vehicle by the view, not by whose sentence it is: an outdoor view at
  0.35-0.4, an indoor view at 0.25 (heard through the wall), a cab view
  not at all (the cab bed is the engine). `weather.json`'s `outdoors` and
  `cabs` lists answer it per node.
- The regex for "pulls out" also finds a dagger, a Capri Sun, a five and a
  chair. 133 vehicle hits read, 56 cued; 71 pour hits read, 43 cued (not
  syrup, not a sink, not "had poured").
- A long one-shot late in a line (`@90%`) runs on over the next line. For
  a car going away that is right; do not shorten the sound to fit.
- A procedural pour is bubbles: short rising sines whose pitch climbs as
  the cup fills, over a band of noise. High-pass their sum (a decaying
  sine has a DC step; 170 of them make a rumble).

### 2026-12-18 — draft 10: a late sound was being talked over

- With kit 4, lines began to end on long sounds (a car pulling away at
  `@90%`, applause, a bell) and the reply arrived 0.3 s after the voice,
  on top of the loudest part. Rule 7e. Measured at speed 1 with a bell
  (1.6 s) at `@85%` of an exchange line: the reply came 0.73 s after the
  bell began (45% of it), where the grammar alone gave 0.55 s; a 3.8 s
  pull-away earns the full 1.6 s.
- Trace at `--speed 1` when the number matters. At speed 4 one frame is
  67 ms of game time and a `hitch` row's real milliseconds are four times
  that in the timeline: a 206 ms hitch looked like a 0.6 s error.
- There are 21 such lines today (bells, pull-aways, stairs, starters,
  pours, an engine cut). No recording for any of them is on this machine:
  the test line was a temporary cue on vol 5 ch1, reverted.

### 2026-12-18 — draft 11: the hum was silent; nobody had measured the mix

- THE FIND. `AudioMgr.enter_locale_ambient` set the hum's PLAYER to
  -80 dB "to start silent" and faded the BUS up; nothing raised the
  player again. Every room tone in the game played at -80 dB from the
  day the feature shipped (2026-07-13, commit 897709a1), while the music ducked to
  14% to make room for it, or to nothing where the hum and the music are
  the same bed, which is most rooms. Under the voices in a 3D room there
  was the ducked music alone, or no sound at all: the mixdown read
  -52 to -67 dBFS between lines against voices at -19.
- It was found by measuring, not by reading code: the first capture of
  the game's own mixdown (rule 9), made to check a phone filter. Ten
  drafts of this pass, and the September "world hum" work before them,
  had described and tuned tones nobody could have heard. The file
  levels reported in drafts 6 and 8 were true of the FILES.
- Unmuted, a tone at gain 1.0 measured -19 dBFS, as loud as the voices:
  its level had never been tuned because it had never been heard.
  `AMBIENT_TRIM` (0.10) puts a gain-1.0 tone 20 dB under the voice
  (measured -38.5 dBFS in the cathedral); the weather gains came down
  about 4.5 dB to sit 14 dB under outdoors (bus peaks -21 to -23 for
  rain, -19 for the storm).
- A view on the same tone as the last no longer restarts it; a change
  of tone dips for 0.12 s and comes up over 0.4 s (it was a hard
  switch, also never heard).
- `--levels` found a second thing on the first run: the SFX bus busy in
  the storm at 06:04. The sprinklers ran, jets and chug, in every
  Meadowlark view, under "The sprinklers, on their schedule, do not
  run." Stripped from the storm, the night and the Friday-morning views
  (the cycle is 6:12 to 6:28; ch17 has it finished before those lines).
- A signature inverts the duck for its 12-20 s: a bed measurement taken
  across one reads the signature, not the room. Measure further in.
- THE FAR END OF A CALL: a `via: "call"` line whose speaker is not in
  the room plays on a `VoicePhone` bus, 320 Hz - 3.3 kHz at 24 dB an
  octave, +4 dB, sent on into Voice. Measured on a test line: the share
  of the take's energy above 3.4 kHz went from -5.6 dB to -27.1 dB.
  69 voiced lines.

### 2026-12-23 — draft 13: the voice chain, measured on the new takes; KEEP had been crossing lines

The user: "do a sound engineer pass on the new audio tracks, cleaning them up
and making them cohesive." Twenty of the 2,155 new vol 6 takes, pulled from the
Drive and measured (ffmpeg ebur128 + band filters):
- Loudness ran -21.3 to -6.5 LUFS (a shout at -6.5; most -15 to -19), peaks to
  -0.3 dBFS. Head and tail silence were already short (under 0.12 s but one).
- The narrator carries ~20 dB more energy under 100 Hz than the cast (-25 vs -48
  dB) and more air at 5-10 kHz: a full-range voice against thinner ones.
- THE VOICE CHAIN on the Voice bus, before the limiter (AudioMgr): high-pass
  80 Hz 12 dB/oct, low shelf 150 Hz -2 dB, compressor 2:1 above -10 dB (attack
  2 ms — Godot's slowest — release 150 ms, makeup +4.5 dB). Measured through the
  game's own bus (`tools/VoiceChainProbe.gd`: each take played by AudioMgr and
  recorded where the bus ends): the average voice level holds within ±1 dB (the
  mix's calibration stands), the spread between ordinary lines went 3.6 -> 1.5
  dB, the shout came down 6 dB, the narrator lost 10 dB under 100 Hz and 3 dB of
  body (100-300 Hz), the cast 2-4 dB of rumble and nothing of their body.
- Measure a chain with the probe, not with ffmpeg's look-alike filters: the
  first numbers (threshold -12, makeup +2, shelf -3) took 3 dB off every voice in
  the game, and Godot's shelf cut deeper than ffmpeg's.
- THE LEVELS still do the main work: sound_survey.py on the machine with the
  takes, after every batch of KEEPs (KEEP drops a re-taken line's entry; the
  line plays raw until it is measured again).
- KEEP HAD BEEN CROSSING LINES. Many vol 6 scenes number their takes one off the
  line (a node was added above them after they were recorded). KEEP saved a new
  take as NNN = the line's index and moved every NNN.* aside first, and NNN.mp3
  was the next line's take, so the next line now spoke this one's new words.
  294 lines in 12 scenes were affected; there were none before the first KEEP.
  KEEP and RESTORE now touch only a line's own file and never a name another
  line uses. `voice_repair_shared.py` puts the lost takes back from
  voice_replaced/, matched by md5 against the Drive manifest from before the
  KEEPs. `voice_in_game.py` counts a shared take as BROKEN.
- An archive name must say whose take it is. The old KEEP filed the next line's
  take under this line's number, so RESTORE would have brought back the wrong
  words. Archives are now named by the line, and the repair renames the old ones.
- Run on the Machine the same day, the repair gave all 147 lines their own takes
  back. Each restored file's md5 matched that line's take before the KEEPs.
- The Steam Machine has no system ffmpeg, so sound_survey.py measured nothing
  there and wrote no levels, and said so in one easily missed line. It now uses
  the static build that get_ffmpeg.sh fetches into ~/.local/share/ffmpeg-static,
  as the voice importer already did. One finder for a tool the whole kit needs.
- 389 vol 6 takes made on the Deck were on the Drive but had never been pulled
  to the Machine, so those lines played silent. `drive-pull voice` fetched them;
  the pull never replaces a file the machine already has. The last 12 broken
  lines were Sam's in the Kwik Stop, kept as new .mp3 takes whose files exist
  nowhere. In a scene numbered off its lines, the same number in another format
  is ANOTHER line's take, so AudioMgr.play_voice now plays a key's exact file or
  nothing. The studio no longer counts that other file as the line's take, and
  the 12 keys are cleared, so they show as never voiced and need new takes.

## TEMPLATE

```
### YYYY-MM-DD — <one-line summary>

- <lesson>
- <lesson>
```
