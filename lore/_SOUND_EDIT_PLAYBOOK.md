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
   | another place, a title card, the end | 1.25 s (plus the transition) |
   | a choice | 0.50 s |
   | the line is cut off ("— ") | 0.12 s at most |
   | the line trails off ("…") | + 0.35 s |

   AUTO ADVANCE (1 / 3 / 5 s) still overrides it when the player sets it.

4. **A long reading's pages follow the voice.** `page_split` spread one
   recording over several pages; each page turns when the voice reaches
   that page's share of the take (by characters spoken), 0.15 s early.
   In a scene voiced only in part, an unvoiced line after a voiced one
   may be its own line: the engine takes the page count whose pace is
   nearest a reader's 13.5 characters a second.

5. **The text never keeps the voice waiting.** When the voice has said
   the whole line and the typewriter is still typing, the typing is
   finished at once and the pause starts from the last word.

6. **One dismissal per card, one continue per node.** Anything that can
   be dismissed two ways (a timer and a key, a timer and auto-play) must
   disarm the other way when one fires. A second continue skips a line
   and stops its voice.

7. **A sound effect is a node or a sting, never a baked-in recording.**
   `{"t":"sfx","src":…}` exists in the engine; beats carry stings
   (`VnDirector.BEATS`). Voiced chapters take no new nodes, so a spot
   effect there needs an inline directive (not built yet — draft N+1).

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

## TEMPLATE

```
### YYYY-MM-DD — <one-line summary>

- <lesson>
- <lesson>
```
